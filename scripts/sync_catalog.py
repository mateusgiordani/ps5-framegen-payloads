#!/usr/bin/env python3
"""Mantem o payloads.json sincronizado com os releases estaveis dos projetos originais.

Para cada payload configurado em .github/catalog-sync.json, consulta a API do
GitHub, escolhe o release estavel mais recente, exige um único asset compatível e
atualiza url, filename, version, last_update, checksum e details_url.

Uso:
    python scripts/sync_catalog.py             # atualiza payloads.json
    python scripts/sync_catalog.py --check     # falha se houver mudancas
    python scripts/sync_catalog.py --dry-run   # mostra as mudancas sem gravar
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "payloads.json"
CONFIG_PATH = ROOT / ".github" / "catalog-sync.json"
API = "https://api.github.com"
TIMEOUT = 60
DOWNLOAD_TIMEOUT = 600


def log(message: str) -> None:
    print(message, flush=True)


def api_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ps5-framegen-payloads-catalog-sync",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response)


def head_ok(url: str) -> bool:
    request = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "ps5-framegen-payloads-catalog-sync"},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError:
        return False


def sha256_of_asset(asset: dict[str, Any]) -> str:
    """Usa o digest do GitHub quando disponivel; senao baixa o asset."""
    digest = asset.get("digest") or ""
    if digest.startswith("sha256:") and re.fullmatch(r"[0-9a-f]{64}", digest[7:]):
        return digest[7:]

    log(f"  digest ausente para {asset['name']}; baixando para calcular o SHA-256")
    hasher = hashlib.sha256()
    total = 0
    request = urllib.request.Request(
        asset["browser_download_url"],
        headers={"User-Agent": "ps5-framegen-payloads-catalog-sync"},
    )
    with urllib.request.urlopen(request, timeout=DOWNLOAD_TIMEOUT) as response:
        while chunk := response.read(1024 * 1024):
            hasher.update(chunk)
            total += len(chunk)

    expected = asset.get("size")
    if isinstance(expected, int) and expected > 0 and total != expected:
        raise RuntimeError(
            f"tamanho inesperado para {asset['name']}: {total} bytes (esperado {expected})"
        )
    return hasher.hexdigest()


def asset_date(release: dict[str, Any], asset: dict[str, Any]) -> str:
    raw = (
        asset.get("updated_at")
        or asset.get("created_at")
        or release.get("published_at")
        or release.get("created_at")
        or ""
    )
    if not raw:
        return dt.datetime.now(dt.timezone.utc).date().isoformat()
    return dt.datetime.fromisoformat(raw.replace("Z", "+00:00")).date().isoformat()


def details_url(repo: str, tag: str) -> str:
    tag_url = (
        f"https://raw.githubusercontent.com/{repo}/"
        f"{urllib.parse.quote(tag, safe='')}/README.md"
    )
    if head_ok(tag_url):
        return tag_url
    log(f"  README ausente na tag {tag}; usando o README do branch padrao")
    return f"https://raw.githubusercontent.com/{repo}/HEAD/README.md"


def pick_release(
    repo: str, asset_pattern: str, include_prerelease: bool
) -> tuple[dict[str, Any], dict[str, Any]]:
    releases = api_get(f"{API}/repos/{repo}/releases?per_page=100")
    releases.sort(
        key=lambda release: release.get("published_at")
        or release.get("created_at")
        or "",
        reverse=True,
    )
    pattern = re.compile(asset_pattern)

    for release in releases:
        if release.get("draft"):
            continue
        if release.get("prerelease") and not include_prerelease:
            continue
        assets = release.get("assets", [])
        matches = [a for a in assets if pattern.fullmatch(a.get("name", ""))]
        if len(matches) != 1:
            names = [a.get("name") for a in assets]
            raise RuntimeError(
                f"{repo} {release.get('tag_name')}: esperava um arquivo para "
                f"{asset_pattern!r}, encontrei {len(matches)} em {names}"
            )
        return release, matches[0]

    raise RuntimeError(f"{repo}: nenhum release elegível")


def sync(catalog: dict[str, Any], config: dict[str, Any], check: bool) -> int:
    entries = {item.get("id"): item for item in catalog.get("payloads", [])}
    changed: list[str] = []

    for payload_id, source in config.get("payloads", {}).items():
        item = entries.get(payload_id)
        if item is None:
            log(f"AVISO: {payload_id} esta na configuracao mas nao no catalogo; ignorando")
            continue

        repo = source["repo"]
        log(f"{payload_id} ({repo})")
        release, asset = pick_release(
            repo,
            source["asset"],
            bool(source.get("include_prerelease", False)),
        )

        version = release["tag_name"]
        checksum = sha256_of_asset(asset)
        if (
            checksum == item.get("checksum")
            and version == item.get("version")
            and asset["name"] == item.get("filename")
            and asset["browser_download_url"] == item.get("url")
        ):
            log(f"  sem mudancas: {version}")
            continue

        new_values = {
            "filename": asset["name"],
            "url": asset["browser_download_url"],
            "version": version,
            "last_update": asset_date(release, asset),
            "checksum": checksum,
        }
        new_details = details_url(repo, version)
        if item.get("details_url") != new_details:
            new_values["details_url"] = new_details

        old_version = item.get("version", "?")
        item.update(new_values)
        changed.append(payload_id)
        log(f"  atualizado: {old_version} -> {version}")
        log(f"  url: {new_values['url']}")
        log(f"  sha256: {checksum}")

    if not changed:
        log("Catalogo ja esta atualizado.")
        return 0

    log(f"Payloads atualizados: {', '.join(changed)}")
    if check:
        return 1
    return 0


def render_notes(catalog: dict[str, Any]) -> str:
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"Catalogo atualizado automaticamente em {now}.",
        "",
    ]
    for item in catalog.get("payloads", []):
        lines.append(f"- **{item.get('name', item.get('id', '?'))}**: `{item.get('version', '?')}`")
    lines += [
        "",
        "Os binarios e os SHA-256 vem dos releases estaveis dos projetos originais.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="nao grava nada e retorna 1 se o catalogo precisar de atualizacao",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="mostra as mudancas sem gravar o arquivo",
    )
    parser.add_argument(
        "--notes-out",
        type=Path,
        help="grava as notas de release do catalogo nesse caminho",
    )
    args = parser.parse_args()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    try:
        status = sync(catalog, config, args.check)
    except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError) as error:
        log(f"ERRO: {error}")
        return 2

    if args.notes_out:
        args.notes_out.write_text(render_notes(catalog), encoding="utf-8", newline="\n")

    if status == 0 and not args.check and not args.dry_run:
        rendered = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
        if rendered != CATALOG_PATH.read_text(encoding="utf-8"):
            with CATALOG_PATH.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(rendered)
            log(f"Gravado {CATALOG_PATH.relative_to(ROOT)}")

    return status


if __name__ == "__main__":
    sys.exit(main())
