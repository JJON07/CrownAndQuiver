# Decisões técnicas

## Direção anterior

A primeira direção era Tower Defense 2.5D, com cenário de geometria 3D e personagens em sprites. A arena de primitivas comprovou câmera, cursor e interação com os pedestais em PIE. A mudança para 2D Top-Down adota a linguagem de pixel art medieval do Tiny Swords para dar coerência visual ao terreno, aos edifícios e aos personagens. O projeto e os assets da fase anterior servem de base para a transição e permanecem preservados.

## Decisões atuais

| Decisão | Motivo e aplicação |
|---|---|
| UE 4.27.2 e Blueprints | Preservar o projeto `TD_2_5D` e sua versão. Usar Python oficial para automação no Editor quando apropriado. |
| Single-player local com GameModeBase | Centralizar o fluxo da partida, as ondas, o saldo e o resultado. Reavaliar GameState próprio se surgir uma necessidade concreta. |
| Paper2D e Tiny Swords | Usar TileMaps para composição visual do terreno, caminho, água e penhascos. Usar sprites para objetos individuais e Flipbooks para animações. O Tiny Swords da Pixel Frog é a referência artística principal. |
| Plano XY e câmera ortográfica | X e Y definem as posições do gameplay. Z separa a apresentação. Reaproveitar a câmera fixa para Player 0 e enquadrar por `Ortho Width`. |
| Orientação de sprites, Flipbooks e TileMaps | Faces em XY voltadas para +Z. Usar a rotação `-90, 0, 90` do Flipbook do tutorial como referência. Conferir a orientação de cada visual sem girar os colisores por conveniência. |
| Ordenação por Z e `Separation Per Layer` | Coordenar alturas externas e a separação interna transformada do TileMap. Inspecionar o valor por asset e usar separações pequenas ou TileMaps independentes conforme a necessidade. |
| Masked + Unlit e exposição fixa | Preservar a arte e reduzir problemas de transparência. Usar Masked com alfa binário, avaliar Nearest e mipmaps e fixar a exposição por overrides adequados à configuração de luminância. |
| Spline e colisores independentes | Movimento por distância em XY, sem NavMesh. O desfecho de morte ou chegada ocorre uma vez. O trace `BuildInteract` seleciona as caixas dos pedestais. |
| Compra confirmada após spawn | Verificar disponibilidade, saldo e fase antes de criar a torre. Debitar moedas e ocupar somente após a criação confirmada. |
| Dano no impacto do projétil | Consumir o impacto antes de aplicar dano. Encerrar o projétil quando o alvo for inválido, destruído ou resolvido. |
| Saúde reutilizável e detecção na torre | Inimigo e base compartilham `BPC_Health`. Extrair detecção para componente quando houver outro consumidor. |
| Dados locais no início | Começar com valores padrão de inimigos e torres e um array editável de estruturas para ondas. Considerar DataTables com novas variações ou reutilização. |
| Evolução na primeira arena | Validar cada etapa em `L_TD_Arena01` e evoluir a primeira versão jogável sobre a mesma base. Preservar a arena anterior durante a adaptação. |
| Edição de assets no Editor | Usar a Unreal Editor para `.uasset` e `.umap`. Verificar dependências e fazer backup antes de mudanças estruturais. |

[Top Down 2D Game Setup na UE 4.27](https://dev.epicgames.com/documentation/en-us/unreal-engine/top-down-2d-game-setup?application_version=4.27) · [PaperTileMap na UE 4.27](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PaperTileMap?application_version=4.27) · [Tiny Swords](https://pixelfrog-assets.itch.io/tiny-swords)
