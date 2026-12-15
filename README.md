# PS5 Frame Generation

Catálogo de releases de geração de quadros para uso no PS5 Payload Manager. Os binários são baixados diretamente dos projetos originais.

## URL do catálogo

`https://github.com/mateusgiordani/ps5-framegen-payloads/releases/latest/download/payloads.json`

| Projeto | Release | Variante |
| --- | --- | --- |
| LPZ Framegen | [v1.3.6](https://github.com/Lilpez/LPZ-Framegen/releases/tag/v1.3.6) | PS5 base, PPSA38500 |
| PS5 MVFG | [v0.9](https://github.com/Swordpdf/ps5-mvfg/releases/tag/v0.9) | PS5 e PS5 Pro, execução de sessão única |
| ViceFX | [fsr4-f7c-20261213](https://github.com/windystrife/ps5-vicefx/releases/tag/fsr4-f7c-20261213) | PS5 base, PPSA38500, FSR4 com geração de quadros x3/x4 |

As páginas de release listam os requisitos e a compatibilidade de cada projeto.

## Contrato do catálogo

O [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager) é a dependência técnica deste catálogo. Consulte a [especificação atual de repositórios personalizados](https://github.com/itsPLK/ps5-payload-manager/blob/main/CUSTOM_REPOSITORIES.md) e a [revisão usada como referência](https://github.com/itsPLK/ps5-payload-manager/blob/f4f014e8a6b7cd33cdf552e38c4e236ebde27a3d/CUSTOM_REPOSITORIES.md). Ao atualizar uma entrada, preserve seu ID e atualize juntos o link com a tag do projeto, a versão, a data e o SHA-256 do arquivo.

O ViceFX usa o ícone do próprio projeto (via `icons.json`); os demais payloads usam os ícones padrão do Payload Manager.
