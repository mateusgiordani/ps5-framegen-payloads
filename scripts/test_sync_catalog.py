import json
import unittest
from unittest.mock import patch

import sync_catalog as sync


class Releases(unittest.TestCase):
    def pick(self, *names):
        source = json.loads(sync.CONFIG_PATH.read_text(encoding="utf8"))["payloads"]["ps5-mvfg"]
        standard = "ps5-fg-ng-1.0.0.elf"
        releases = [
            {"published_at": "2026-01-01", "assets": [{"name": standard}]},
            {"published_at": "2026-01-03", "prerelease": True},
            {"published_at": "2026-01-04", "draft": True},
            {"published_at": "2026-01-02", "assets": [{"name": n} for n in names]},
        ]
        with patch.object(sync, "api_get", return_value=releases):
            return sync.pick_release(source["repo"], source["asset"], False)

    def test_helixfx_standalone_only(self):
        source = json.loads(sync.CONFIG_PATH.read_text(encoding="utf8"))["payloads"]["ps5-helixfx"]
        assets = [{"name": "helixfx-external-auto.elf"}, {"name": "SHA256SUMS.txt"}]
        release = {"assets": assets}
        with patch.object(sync, "api_get", return_value=[release]):
            with self.assertRaises(RuntimeError):
                sync.pick_release(source["repo"], source["asset"], source["include_prerelease"])
            assets.append({"name": "helixfx-external.elf"})
            _, asset = sync.pick_release(source["repo"], source["asset"], source["include_prerelease"])
            self.assertEqual(asset["name"], "helixfx-external.elf")

    def test_standard(self):
        name = "ps5-fg-ng-1.1.0.elf"
        _, asset = self.pick("ps5-fg-ng-1.1.0-lsfg4.elf", name + ".sha256", name)
        self.assertEqual(asset["name"], name)

    def test_no_silent_fallback(self):
        with self.assertRaises(RuntimeError):
            self.pick("renamed.elf")

    def test_ambiguous(self):
        with self.assertRaises(RuntimeError):
            self.pick("ps5-fg-ng-1.1.0.elf", "ps5-fg-ng-1.1.1.elf")
