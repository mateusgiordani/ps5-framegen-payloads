# PS5 Frame Generation

Catálogo de releases de geração de quadros para uso no PS5 Payload Manager. Os binários são baixados diretamente dos projetos originais.

## URL do catálogo

`https://github.com/mateusgiordani/ps5-framegen-payloads/releases/latest/download/payloads.json`

## Atualização automática

O workflow [Sync catalog](.github/workflows/sync-catalog.yml) roda a cada hora e também pode ser disparado manualmente em **Actions → Sync catalog → Run workflow**. Ele consulta o release estável mais recente de cada projeto, atualiza versão, data, link e SHA-256 em `payloads.json` e publica o release `catalog`, que a URL acima sempre resolve como `latest`. Nenhuma configuração nova é necessária no Payload Manager.

| Projeto | Release acompanhado |
| --- | --- |
| LPZ Framegen | [último release estável](https://github.com/Lilpez/LPZ-Framegen/releases/latest) |
| PS5 FGNG (ex-MVFG) | [último release estável](https://github.com/Swordpdf/ps5-fgng/releases/latest) |
| ViceFX | [último release estável](https://github.com/windystrife/ps5-vicefx/releases/latest) |
| HelixFX | [último release estável](https://github.com/mateusgiordani/ps5-helixfx/releases/latest), somente `helixfx-external.elf` |

### HelixFX no Payload Manager

Adicione a URL acima como repositório personalizado e instale **HelixFX**. Com o jogo fechado, kstuff e elfldr (9021) ativos, execute o payload instalado e abra o jogo. Repita a execução antes de cada nova abertura. A variante residente `-auto` fica fora do catálogo.

O download inclui apenas o ELF. Para upscaling neural, [prepare seus próprios pacotes](https://github.com/mateusgiordani/ps5-helixfx/blob/main/docs/BYOF-GUIDE.md) em `/data/helixsr/`. MOTION e FSR3 dispensam DLL. No jogo, abra o menu com **L1 + R1 + touchpad**.

### Outras variantes

O identificador `ps5-mvfg` foi mantido para o FGNG padrão (MOTION e FSR3). A variante LSFG4 é separada. Se o release estável mais recente não tiver exatamente um arquivo compatível, a sincronização falha e preserva o catálogo publicado.

As páginas de release listam os requisitos e a compatibilidade de cada projeto.

Se o Payload Manager ainda mostrar a versão anterior, use **Settings → Repository Cache → Clear Cache** (ou remova e adicione a fonte de novo). Payloads instalados, favoritos e autoload são preservados.

## Contrato do catálogo

O [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager) é a dependência técnica deste catálogo. Consulte a [especificação atual de repositórios personalizados](https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md) e a [revisão usada como referência](https://github.com/itsPLK/ps5-payload-manager/blob/f4f014e8a6b7cd33cdf552e38c4e236ebde27a3d/CUSTOM_REPOSITORIES.md). Ao editar uma entrada manualmente, preserve seu ID e atualize juntos o link com a tag do projeto, a versão, a data e o SHA-256 do arquivo. O workflow usa os IDs de `.github/catalog-sync.json` para manter esses campos sincronizados.

O ViceFX usa o ícone do próprio projeto (via `icons.json`); os demais payloads usam os ícones padrão do Payload Manager.
