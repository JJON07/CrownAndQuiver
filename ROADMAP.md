# Roteiro de desenvolvimento

O jogo segue como Tower Defense 2D Top-Down em Unreal Engine 4.27.2. A primeira versão jogável será a base definitiva do projeto. A Etapa 1 está **Concluída**: o usuário validou manualmente em Play in Editor a câmera ortográfica enquadrando a arena, a exposição fixa, o cursor visível e a identificação individual dos cinco pedestais.

| Etapa | Trabalho | Critério de validação |
|---|---|---|
| 1. Projeto, câmera e mouse — **Concluída** | Adaptar a câmera existente para ortográfica, padronizar XY e Z, preservar cursor e trace de clique, conferir a orientação de visuais disponíveis. | **Validação manual do usuário em PIE aprovada:** câmera ortográfica enquadra a arena, exposição fixa, cursor visível e os cinco pedestais são identificados individualmente. |
| 2. Assets e cenário 2D | Verificar os fontes do Tiny Swords, importar amostras, criar Sprites, TileSets e TileMaps, montar cenário, caminho visual e camadas. | Terreno, água, caminho e objetivo final legíveis. Verificar escala, nitidez, exposição, `Separation Per Layer`, oclusão e colisões. Preservar a arena de primitivas até validar a adaptação. |
| 3. Inimigos e movimentação | Inspecionar o spawner existente e configurar a rota por Spline. Criar inimigo, Flipbooks, vida, dano e morte. | Inimigo percorre a rota em XY, mantém a camada, anima e resolve morte ou chegada uma vez, inclusive ao ultrapassar o fim em um quadro. |
| 4. Construção e primeira torre | Adaptar pedestais, implementar saldo, compra, posicionamento e detecção. | Uma compra válida cobra e ocupa uma vez. Sem saldo, em fase bloqueada, com pedestal ocupado ou falha no spawn, nada é cobrado. A torre detecta um inimigo já dentro do alcance. |
| 5. Combate | Projéteis, dano, recompensas e animações de ataque. | Impacto válido aplica dano uma vez. Alvo perdido encerra o voo. A derrota do inimigo concede uma recompensa. |
| 6. Gerenciamento de partida | Integrar spawner, ondas, vida da base, vitória e derrota. | A onda termina com pendentes e ativos zerados. Chegada causa dano uma vez. Vitória, derrota e reinício produzem os estados esperados. |
| 7. Interface e acabamento | HUD, menus, efeitos, áudio, balanceamento e novos conteúdos. | Interface acompanha o estado e consome seus cliques. O ciclo completo funciona e mantém a leitura do cenário. |

A pasta `_Assets_Originais` contém os arquivos do pacote Tiny Swords, conforme inspeção anterior. A Etapa 2 começa pela catalogação dos arquivos-fonte. Consulte `ARCHITECTURE.md` para os critérios de orientação, ordenação e exposição.

## Progresso da Etapa 2

**Polimento visual da Entrega 1 concluído.** O mapa `L_TD_Arena01` foi salvo e reaberto com 48 decorações em `Decorations_2D`: 20 árvores, 16 matinhos e 12 pedras. A distribuição ocupa as duas ilhas e respeita as margens do caminho elevado e as áreas livres ao redor do castelo e dos cinco pedestais. Os atores usam Paper2D com material Masked Unlit e colisão desativada. O backup anterior a essa distribuição está em `L_TD_Arena01_AntesDecoracoes2D`.

`L_TD_Arena01` foi reconstruído em Paper2D e reaberto pela UE 4.27.2 após o salvamento. O backup `L_TD_Arena01_25D_Backup` foi criado e aberto antes da remoção do cenário 3D. `TM_Arena01` tem 48 × 28 células de 64 × 64 pixels, escala uniforme 2 e separação de camada 0,5. O cenário tem duas camadas, Ilha Base e Caminho Elevado, com água em um TileMap separado e o castelo azul no destino da rota visual.

A câmera preserva o enquadramento ortográfico e os cinco pedestais continuam em Query Only com `BuildInteract = Block`. Não havia instância de spawner ou Spline no mapa anterior. O caminho elevado segue o traçado visual da estrada antiga, do ponto de entrada XY `(-2110, 0)` à base XY `(1610, -835)`. A validação visual e a conferência de cliques em PIE no novo mapa estão pendentes.

## Progresso da Etapa 1

Na inspeção foram encontrados cinco pedestais, `Pedestal_01` a `Pedestal_05`, com caixa Query Only e `BuildInteract = Block`. Os outros componentes primitivos inspecionados ignoram o canal. O usuário validou manualmente em PIE a câmera ortográfica enquadrando a arena, exposição fixa, cursor visível e identificação individual dos cinco pedestais.

Foram criadas e reabertas as cópias `L_TD_Arena01_PreTopDown` e `L_TD_Arena01_PreTopDown_01`. A câmera ortográfica e a exposição Histogram com mínimo e máximo em 1.0 foram salvas e conferidas após recarregar o mapa. O usuário validou manualmente em PIE enquadramento, exposição, cursor e seleção individual dos cinco pedestais. **Etapa 1 concluída.**

## Preparação da Entrega 2

Foram criados os Blueprints Actor vazios `BP_ArcherTower` e `BP_Enemy_Base`. Os sprites e Flipbooks selecionados foram localizados. A camada Caminho Elevado possui 158 células preenchidas na grade 48 × 28. O mapa contém uma instância de BP_EnemySpawner com RotaSpline configurada com 11 pontos e comprimento de aproximadamente 5114,22 unidades; os dados persistiram após reabrir o nível. A validação visual da rota em PIE, os componentes visuais, a movimentação e os Event Graphs ainda estão pendentes. Uma cópia em disco do mapa foi criada como `L_TD_Arena01_AntesEntrega2` e verificada por hash, sem validação de abertura como nível independente.


## Entrega 3 — preparação automatizada

Importação dos 14 SoundWaves, 2 SoundClasses, SoundMix, 36 texturas de UI, sprite de flecha, 2 Flipbooks de efeitos, 2 Blueprints Actor e 4 WidgetBlueprints concluída e verificada por recarga. O Flipbook de tiro existente foi preservado. Auditoria textual dos seis Blueprints salva em Docs/Entrega3_Audit e Docs/ENTREGA3_AUDIT.json. **Preparação parcial:** os 10 SoundCues são cascas sem nós de reprodução. Os quatro layouts UMG foram montados e verificados por recarga headless, e BP_ArrowProjectile foi salvo com Initial Life Span = 2,5 s. Os componentes de combate, os Event Graphs, os binds e os cliques estão no GUIA_FINAL_NOS.md. Não declarar a Entrega 3 funcional antes da integração e validação em PIE. Consulte ENTREGA3_GUIA_EDITOR.md.


## Expansão — Múltiplas Ondas (CSV/DataTable) e Fases 02 e 03 (100% Blueprint)

- **Restrição acadêmica mantida:** projeto 100% em Blueprint (sem C++ e sem pasta `Source/`). Automação de Editor feita via `PythonScriptPlugin` (`UE4Editor-Cmd.exe`).
- **Concluído na Onda 1:** UI (`WBP_HUD`, `WBP_PauseMenu`, `WBP_EndGame`, `WBP_MainMenu`), mapa `L_TD_MainMenu` e condição de vitória (`VerificarVitoria` e `AcionarVitoria` em `BP_TD_GameMode` conectados a `BP_Enemy_Base` e `BP_EnemySpawner`).
- **Dados de Ondas (CSV → DataTable):** criados os arquivos `DT_Ondas_Arena01.csv` (3 ondas), `DT_Ondas_Arena02.csv` (4 ondas) e `DT_Ondas_Arena03.csv` (5 ondas) em `Content/TowerDefense/Data/` (com cópia-fonte em `SourceAssets/Data/`), utilizando a Struct `S_Onda` (`TotalInimigos`, `IntervaloSpawn`, `TempoAntesDaOnda`, `VelocidadeInimigo`).
- **Novas Fases (`L_TD_Arena02` e `L_TD_Arena03`):** duplicação de `L_TD_Arena01`, reaproveitando todos os Blueprints, HUD, pausa e combate, variando cenário, `RotaSpline` e `TabelaOndas` na instância do `BP_EnemySpawner`, com atualização de `MapsToCook` em `Config/DefaultGame.ini`.
- **Navegação Dinâmica e Botão de Próxima Fase (`WBP_EndGame` e `WBP_PauseMenu`):** adicionado o botão dedicado `Btn_ProximaFase` (`"PRÓXIMA FASE"`) em `WBP_EndGame`, exibido automaticamente ao vencer `L_TD_Arena01` (avança para `L_TD_Arena02`) e `L_TD_Arena02` (avança para `L_TD_Arena03`), e ocultado (`Collapsed`) em caso de derrota ou ao concluir `L_TD_Arena03`. O botão `Btn_ReiniciarFim` (`"JOGAR NOVAMENTE"`) e o `Btn_ReiniciarPause` recarregam sempre a fase atual via `Get Current Level Name`.
- **Expansão Estratégica de Pedestais (10 por fase):** adicionados 5 novos pedestais (`Pedestal_06` a `Pedestal_10`, totalizando 10 pedestais por mapa em `L_TD_Arena01`, `L_TD_Arena02` e `L_TD_Arena03`) alinhados à malha do TileMap ao longo das curvas e pontos de estrangulamento da rota.
- **Rebalanceamento de Economia:** ouro inicial ajustado para `200` moedas em `BP_TD_GameMode` (permitindo construir 2 torres iniciais, custo `100` cada) e recompensa por inimigo derrotado reduzida para `8` moedas em `BP_Enemy_Base`, exigindo escolha estratégica de quais dos 10 pedestais ocupar a cada onda.
- **Barras de Vida nos Inimigos e no Castelo (Tiny Swords Bars):**
  - As texturas de barra do pacote Tiny Swords (`BigBar_Base`, `BigBar_Fill`, `SmallBar_Base`, `SmallBar_Fill`) foram montadas sem lacunas de tileset em `SourceAssets/UI/Bars/` e importadas com filtro `Nearest` em `/Game/TowerDefense/UI/Textures/`.
  - **Inimigos (`WBP_EnemyHealthBar` + `BP_Enemy_Base`):** criado o widget `WBP_EnemyHealthBar` (`64×19`, `SmallBar_Base` + `SmallBar_Fill`) e anexado o componente `BarraVidaWidget` (`WidgetComponent` em modo `Screen`, posição `(0, -98, 20)` acima da cabeça do inimigo, `NoCollision`) no `BP_Enemy_Base`, atualizando automaticamente o percentual (`VidaAtual / 100.0`) no evento `Event AnyDamage`.
  - **Castelo (`WBP_CastleHealthBar` + `BP_CastleHealthBar`):** criado o widget `WBP_CastleHealthBar` (`144×51`, `BigBar_Base` + `BigBar_Fill`, sincronizado com `VidaCastelo / 100.0` do `BP_TD_GameMode`) e o ator `BP_CastleHealthBar` (`BarraVida_Castelo`), posicionado e anexado diretamente acima do topo do castelo (`SPR_Castle_Blue`, em `(1610.0, -1045.0, 25.0)`) nos mapas `L_TD_Arena01`, `L_TD_Arena02` e `L_TD_Arena03`.

### Personalização das Arenas 02 e 03

- **Arena02:** ilha Color4 com tint outonal, caminho Color2 em S largo e água com tint suave. Rota de 6 pontos, 10 pedestais e 48 decorações.
- **Arena03:** ilha Color5, caminho Color1 em serpentina de quatro pernas verticais e água com tint frio. Rota de 10 pontos, 10 pedestais e 59 decorações, incluindo a torre preta.
- **Persistência aprovada em uma segunda execução headless:** os TileMaps locais, as camadas, os atores, as rotas e as colisões dos pedestais foram conferidos após reabrir os dois mapas. Os dois Map Checks retornaram zero erros e avisos. `L_TD_Arena01`, `TM_Arena01` e os Blueprints conservaram os hashes originais. Relatório em `Tools/arenas_verify.json`. A conferência visual e em PIE segue pendente.
