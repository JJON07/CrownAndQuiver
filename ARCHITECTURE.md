# Arquitetura técnica

## Ambiente e estado atual

`TD_2_5D.uproject` usa a associação `4.27`. O `Build.version` em `D:\Unreal\UE_4.27` confirma 4.27.2. O projeto é single-player local, com `GameModeBase`, Blueprints e automação opcional pelo Python oficial do Editor.

O inventário em disco confirma `L_TD_Arena01`, `L_TD_Arena01_Backup`, `BP_TD_GameMode`, `BP_TD_PlayerController`, `BP_BuildPedestal` e `BP_EnemySpawner`. A existência do spawner é confirmada pelo arquivo. Sua configuração e seus vínculos precisam ser conferidos no Editor. A validação manual em PIE da etapa de câmera, exposição, cursor e clique nos cinco pedestais foi confirmada pelo usuário. A arena de primitivas deve ser preservada até validar a versão 2D. A pasta `_Assets_Originais` contém o pacote Tiny Swords; consulte `Docs/TINY_SWORDS_CATALOG.md` para o inventário. `RawAssets` permanece vazia e o conteúdo Tiny Swords ainda não foi importado em `Content`.

## Coordenadas, câmera e orientação

X é o eixo horizontal do mapa e Y é o eixo vertical do mapa. A lógica de movimento e alcance usa XY. Z define altura e ordem visual. Reaproveite o `CameraActor` com ativação para Player 0, configure projeção ortográfica acima de +Z, voltada para -Z, e ajuste `Ortho Width` ao enquadramento. Valide a orientação dos eixos na tela, o foco do viewport e o clique em cada pedestal em PIE.

Sprites, Flipbooks e TileMaps partem da orientação típica XZ do Paper2D. Gire o visual para XY, com a face para +Z. A rotação `-90, 0, 90` do Flipbook no tutorial é uma referência. Valide separadamente cada Sprite, Flipbook e TileMap e os visuais de inimigos e torres. Confira face, espelhamento, pivô e a orientação na tela. Mantenha os colisores independentes da rotação visual. [Top Down 2D Game Setup na UE 4.27](https://dev.epicgames.com/documentation/en-us/unreal-engine/top-down-2d-game-setup?application_version=4.27)

## Camadas, materiais e exposição

| Elemento | Z inicial |
|---|---:|
| Terreno | 0 |
| Caminho | 1 |
| Decoração | 2 |
| Pedestais | 3 |
| Inimigos e torres | 5 |
| Projéteis e efeitos | 10 |

Os valores são pontos de partida e dependem da escala e dos pivôs. Inspecione `Separation Per Layer` em cada TileMap. O construtor da instalação local 4.27.2 usa 4.0, o que gera offsets locais de 0, 4 e 8 em três camadas. Após orientar o TileMap, confira o sinal e o valor efetivo em Z no mundo. Comece com 0.2 ou 0.5 se a separação for suficiente. Use TileMaps independentes quando os grupos precisarem de alturas distintas. Confira em PIE se água, caminho e penhascos aparecem na ordem esperada e se as camadas deixam pedestais e atores visíveis, sem Z-fighting. [PaperTileMap na UE 4.27](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PaperTileMap?application_version=4.27)

Use TileMaps para terreno, caminhos, água e penhascos. Use sprites independentes para construções, árvores, rochas e torres quando precisarem de posição própria, e Flipbooks para inimigos, torres e efeitos animados. Comece com Masked + Unlit quando a arte tiver transparência binária. Preserve o alfa e use Translucent apenas quando a arte precisar de transparência parcial. Avalie Nearest, mipmaps e proporção de pixels por unidade em PIE na resolução de jogo. Confira borrões, cintilação em movimento e bordas dos tiles.

Mantenha a exposição fixa. Se necessário, use um Post Process Volume com alcance em todo o mapa. Ative os overrides e iguale `Min Brightness` e `Max Brightness`, ou `Min EV100` e `Max EV100` se o projeto usar a faixa de luminância estendida. Ajuste o valor comum à arte e confirme o brilho em PIE, incluindo mudanças de área clara para escura. [Auto Exposure na UE 4.27](https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-exposure-eye-adaptation?application_version=4.27)

## Responsabilidades e fluxo de partida

| Elemento | Responsabilidade |
|---|---|
| `BP_TD_GameMode` | Possui saldo, onda e fase da partida. Valida compras, concede recompensas, programa spawns e resolve vitória ou derrota. |
| `BP_TD_PlayerController` | Cursor, input e trace de clique pelo canal `BuildInteract`. Encaminha a solicitação de construção e cria a interface. |
| `BP_EnemySpawner` | Mantém o `SplineComponent` da rota no plano XY. Cria o inimigo no início e entrega a referência da rota. |
| `BP_Enemy_Base` | Vida via `BPC_Health`, velocidade, dano à base, recompensa, distância, colisor independente e Flipbook. Resolve morte ou chegada uma única vez. |
| `BPC_Health` | Vida máxima e atual, aplicação de dano e eventos de mudança e morte. Compartilhado por inimigos e base. |
| `BP_BuildPedestal` | Caixa clicável em Query Only, ponto de construção e referência à torre. A referência determina a ocupação. |
| `BP_Tower_Base` | Alcance, alvo, dano, intervalo de ataque e estado de animação. Uma esfera independente pode fornecer candidatos por overlap. Valide alcance em XY e inimigos que já estão no raio ao criar a torre. |
| `BP_Projectile_Base` | Recebe alvo e dano, se move em XY e registra o impacto antes de aplicar dano uma única vez. Encerra o voo quando o alvo foi destruído ou resolvido. |
| `BP_BaseCore` | Base visível com `BPC_Health`. Vida zero sinaliza derrota. |
| Widgets | `WBP_HUD`, `WBP_TowerSelection`, `WBP_MainMenu` e `WBP_GameOver` exibem dados e encaminham ações. Use Event Dispatchers para atualizações quando apropriado. |

- **Rota.** Some velocidade × Delta Seconds à distância percorrida e limite ao comprimento da Spline. Consulte sua posição em coordenadas de mundo e mova o inimigo em XY mantendo Z de apresentação. Ao chegar ao comprimento, marque a resolução antes de emitir o evento. Morte por dano concede recompensa. Chegada causa dano à base. Os dois desfechos são mutuamente exclusivos e retiram o inimigo ativo uma vez. A rota predefinida dispensa NavMesh.
- **Compra.** Valide fase, pedestal livre e saldo. Crie a torre no ponto de construção e confirme a referência antes de debitar moedas ou ocupar o pedestal. Em caso de falha, preserve saldo e ocupação. Bloqueie compras repetidas e saldo negativo.
- **Colisões.** Use componentes simples e independentes da arte, como caixa nos pedestais e esfera ou cápsula nos inimigos. O cenário e a arte ignoram `BuildInteract` e a caixa do pedestal bloqueia esse canal. Para detecção por overlap, configure as respostas dos dois componentes e verifique `Generate Overlap Events`. Mantenha a detecção na torre enquanto houver um único consumidor. Considere `BPC_TargetDetection` quando houver lógica reutilizável.
- **Ondas.** O GameMode mantém contagens de inimigos pendentes e ativos, controla o intervalo e a dificuldade e trata falhas de spawn sem contabilizar inimigos inexistentes. A onda termina quando ambas as contagens zeram. Aplique o dano de chegada à base antes de avaliar vitória. Vitória exige a última onda resolvida com a base viva. Encerre temporizadores e bloqueie compras ao definir o resultado.

## Organização de conteúdo

Preserve os caminhos dos assets atuais. Para novos assets, use `Content/TowerDefense/` e crie pastas conforme o conteúdo surgir. Sugestão inicial: `Maps/`, `Blueprints/` com `Components/`, `Enemies/`, `Towers/` e `Projectiles/`, `Environment/` com `TileSets/`, `TileMaps/` e `Buildings/`, além de `Sprites/`, `Flipbooks/`, `Materials/`, `UI/` e `Audio/` quando necessários. Os fontes baixados ficam em `D:\Unreal\ProjetoGames\TD_2_5D\_Assets_Originais`, fora de `Content`. Confirme a edição do pacote e a licença antes de usar os arquivos. [Tiny Swords](https://pixelfrog-assets.itch.io/tiny-swords)
