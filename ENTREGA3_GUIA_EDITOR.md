# Entrega 3 — guia de integração no Editor (UE 4.27.2)

## Estado real da preparação

Os WAVs existentes de `_TempAudio` foram reaproveitados, sem nova síntese. Foram importados 14 SoundWaves mono PCM 16-bit/44100 Hz; BGM_BattleTheme tem 24 segundos, 8 compassos de 4/4 a 80 BPM e looping habilitado. Os controles SCl_Music, SCl_SFX e SM_Master estão salvos. O manifesto de síntese e métricas está em Docs/ENTREGA3_AUDIO_MANIFEST.json.

**A preparação não está 100% concluída:** os dez SoundCues são cascas vazias, silenciosas, com SoundClass atribuída. A API Python 4.27 bloqueou InitialSoundWaves, FirstNode, ChildNodes e SoundWave por serem propriedades protegidas. Não há Random/Modulator ligados nesses assets. Widgets e Blueprints novos também são cascas; os passos abaixo são integração manual, não implementação já realizada.

Foram salvos SPR_Arrow_Blue, FB_BuildDust (8 quadros) e FB_ArrowHit (10 quadros), ambos a 16 FPS. O efeito de impacto é uma adaptação de Dust_02.png, não uma animação específica de flecha. FB_Archer_Blue_Shoot já existia e foi preservado. Sprites usam MaskedUnlitSpriteMaterial e não possuem colisão automática; texturas novas usam Nearest/NoMipmaps, e UI usa TC_EDITOR_ICON. Há 36 texturas de UI (Buttons, Ribbons, Banners, Icons e Bars). Os ícones Icon_01 a Icon_12 precisam de inspeção visual: os nomes não comprovam moeda, coração, pause, play, fast-forward ou áudio; não foram inventados arquivos para esses símbolos.

O GameMode real é **BP_TD_GameMode**. GM_TowerDefense não existe e não foi criado. O mapa e os gráficos de gameplay existentes não foram salvos/modificados por esta preparação. Houve falhas em caminhos de importação com factory explícita e em inspeção de nível via commandlet; a verificação final sem carregamento de nível terminou com código 0. Logs: Saved/Logs/Entrega3_*.log.

## Balanceamento proposto

| Parâmetro | Valor |
|---|---:|
| Ouro inicial | 250 |
| Custo por torre | 100 |
| Vida guerreiro / recompensa | 100 / 25 |
| Vida lanceiro / recompensa | 180 / 40 |
| Dano flecha | 35 |
| Intervalo entre disparos | 1,1 s |
| Alcance em XY | 650 |
| Vida castelo / dano de invasão | 100 / 20 |

Esses valores ainda não foram aplicados nos Blueprints.

## Auditoria: nomes existentes e alcance da leitura

Docs/Entrega3_Audit contém exportações textuais produzidas pelo ObjectExporterT3D oficial; Docs/ENTREGA3_AUDIT.json contém variáveis, valores obtidos dos CDOs e nomes de eventos. Docs/ENTREGA3_API_AUDIT.json contém propriedades herdadas expostas. Exportação não equivale a validação de execução dos gráficos.

| Blueprint | Variáveis próprias confirmadas: tipo = padrão | Eventos próprios encontrados |
|---|---|---|
| BP_Enemy_Base | RotaSpline: SplineComponent reference = None; DistanciaPercorrida: float = 0; Velocidade: float = 220; bChegou: bool = false | Nenhum Custom Event próprio identificado na exportação |
| BP_EnemySpawner | IntervaloSpawn: float = 2,5; TotalInimigos: int = 12; InimigosSpawnados: int = 0 | SpawnarInimigo |
| BP_BuildPedestal | bOcupado: bool = false | ConstruirTorre |
| BP_ArcherTower | Nenhuma variável própria encontrada | Nenhum encontrado |
| BP_TD_GameMode | Nenhuma variável própria encontrada | Nenhum encontrado |
| BP_TD_PlayerController | Nenhuma variável própria encontrada | Entrada gerada InpActEvt_LeftMouseButton_K2Node_InputKeyEvent_0 (não é evento de domínio criado manualmente) |

A enumeração de templates SCS/componentes não foi concluída pelo commandlet. Listas vazias na auditoria não demonstram ausência de componentes. A leitura anterior do projeto confirma CollisionComp no pedestal e RotaSpline no spawner; confira o painel Components antes de adicionar qualquer componente. Não duplique componentes existentes. Referências usadas no gráfico estão nos arquivos T3D completos.

**Convenção deste guia:** todos os nomes na seção anterior foram detectados. Os nomes novos abaixo são propostas que devem ser criadas explicitamente; não são apresentados como existentes. A arquitetura prevê BPC_Health para compartilhar saúde com a base, mas esse componente não foi criado nesta etapa. Para seguir essa arquitetura, crie BPC_Health e BP_BaseCore manualmente antes da integração de vida, ou aprove uma alteração arquitetural explícita.

## 1. Completar os SoundCues

Abra cada asset em /Game/TowerDefense/Audio. Arraste os SoundWaves do Content Browser para o gráfico para criar Wave Players. Use clique direito → Random e Modulator. Ligue as saídas dos Wave Players às entradas do Random; Random → Modulator → Output. Para uma única variante, Wave Player → Modulator → Output.

| Cue | Wave(s) |
|---|---|
| SC_BGM_Battle | BGM_BattleTheme; Wave Player → Output; marcar Looping no Wave Player; sem Modulator |
| SC_ArrowShoot | SFX_ArrowShoot_01, _02 e _03 |
| SC_ArrowHit | SFX_ArrowHit_01 e _02 |
| SC_EnemyDeath | SFX_EnemyDeath_01 e _02 |
| SC_BuildTower | SFX_BuildTower |
| SC_BuildError | SFX_BuildError |
| SC_CastleDamage | SFX_CastleDamage |
| SC_ButtonClick | SFX_ButtonClick |
| SC_Victory | SFX_Victory |
| SC_Defeat | SFX_Defeat |

No Random, pesos iguais e Randomize Without Replacement habilitado. No Modulator, Pitch Min = 0,97, Pitch Max = 1,03, Volume Min = 0,92, Volume Max = 1,0. Para Victory/Defeat prefira pitch fixo = 1 para preservar os acordes. Cue de música usa SCl_Music; os demais SCl_SFX. Salve e ouça cada cue, incluindo dois ciclos da música. Os WAVs originais foram removidos da pasta temporária conforme solicitado; os SoundWaves preservam os dados importados, mas Reimport dependerá de exportar/recriar uma fonte WAV.

No BeginPlay do BP_TD_PlayerController, acrescente Push Sound Mix Modifier (SM_Master) uma vez. Spawn Sound 2D (SC_BGM_Battle) → guarde o Return Value em variável nova AudioMusica (AudioComponent reference). Evite criar segunda instância ao abrir/fechar menus. O volume dos sliders usa Set Sound Mix Class Override, Sound Mix Modifier = SM_Master, Sound Class = SCl_Music ou SCl_SFX, Pitch = 1, Fade In Time = 0,1, Apply to Children = true. UI durante pause: habilite Is UI Sound nos sons de UI apropriados; valide reprodução pausada.

## 2. Saúde e resolução única

Crie BPC_Health (ActorComponent): novas variáveis VidaMaxima e VidaAtual (float); funções InicializarVida e AplicarDano; dispatchers AoVidaAlterada e AoMorrer. AplicarDano recebe Valor float positivo, faz Clamp(VidaAtual - Valor, 0, VidaMaxima), emite alteração e só emite morte na transição de valor positivo para zero. Adicione-o a BP_Enemy_Base e ao novo BP_BaseCore; posicione BP_BaseCore no castelo sem substituir sua arte.

Em BP_Enemy_Base, preserve RotaSpline, DistanciaPercorrida e Velocidade e sua ligação atual de movimento. Acrescente bResolvido (bool false), Recompensa (int 25) e DanoInvasao (float 20). Inicialize BPC_Health conforme o tipo de inimigo. A troca para o lanceiro deve aplicar vida 180 e recompensa 40, além de FB_Lancer_Red_Run.

Antes da chegada atual: Branch NOT bResolvido → Set bResolvido true → Set bChegou true → avisar BP_TD_GameMode → aplicar dano ao BPC_Health da base → reduzir inimigos ativos uma vez → Destroy Actor. Na morte por dano: Branch NOT bResolvido → Set bResolvido true → pagar recompensa, tocar SC_EnemyDeath e reduzir ativos → Destroy Actor. Não conceda recompensa por chegada. Marque o estado antes de chamar lógica externa. O impacto e a seleção de alvos devem rejeitar inimigos com bResolvido true.

## 3. Economia e construção

Em BP_TD_GameMode crie Ouro (int 250), CustoTorre (int 100), bPartidaEncerrada (bool false), InimigosAtivos (int 0), BaseRef (BP_BaseCore reference) e dispatchers AoOuroAlterado, AoEstadoAlterado. Resolva BaseRef no BeginPlay e verifique Is Valid.

Em BP_BuildPedestal reutilize o evento **ConstruirTorre** e **bOcupado**. Acrescente TorreConstruida (BP_ArcherTower reference) e confira o ponto de montagem no Components. Encaminhe o pedido para a nova função TentarConstruir do BP_TD_GameMode, passando Self como pedestal.

TentarConstruir: Is Valid(Pedestal) → Branch NOT bPartidaEncerrada → Branch NOT Pedestal.bOcupado e NOT IsValid(TorreConstruida) → Branch Ouro >= CustoTorre. Falha de saldo toca SC_BuildError. Sucesso: Spawn Actor from Class BP_ArcherTower no ponto de montagem → Is Valid(Return Value) → Set TorreConstruida → Set bOcupado true → Set Ouro = Ouro - CustoTorre → AoOuroAlterado → Play Sound 2D SC_BuildTower → Spawn BP_EffectFlipbook com FB_BuildDust. Nenhuma cobrança ou ocupação antes do spawn confirmado; não use Delay no trecho da transação.

No BP_TD_PlayerController, preserve Left Mouse Button, Get Hit Result Under Cursor by Channel (BuildInteract), Cast to BP_BuildPedestal e a chamada existente ConstruirTorre. Ajuste somente o encaminhamento interno, evitando dois pedidos por clique. Menus devem consumir os cliques da UI.

## 4. Torre e flecha

No BP_ArcherTower, confira Components e adicione apenas os ausentes: PaperSpriteComponent (nome novo VisualTorre) com SPR_Tower_Blue, PaperFlipbookComponent (nome novo VisualArqueiro) com FB_Archer_Blue_Idle e SphereCollision (nome novo AlcanceDeteccao) com raio 650. Visuais no plano XY, rotação no painel X=90/Y=0/Z=180 e escala 2; colisão dos visuais desativada. A esfera ignora BuildInteract; Overlap apenas com colisores de inimigos e Generate Overlap Events habilitado nos dois lados.

Variáveis novas: AlvoAtual (BP_Enemy_Base reference), Dano (float 35), Cadencia (float 1,1), Alcance (float 650). BeginPlay → Set Timer by Event com Time=Cadencia e Looping=true → evento novo TentarDisparar. Faça busca inicial dos inimigos já dentro do alcance; não dependa somente de BeginOverlap. Em cada disparo valide Is Valid, NOT bResolvido e distância em XY <= Alcance; selecione novo alvo quando inválido.

TentarDisparar válido → Set Flipbook FB_Archer_Blue_Shoot no VisualArqueiro → Set Looping false → Play from Start → Spawn Actor BP_ArrowProjectile. No evento OnFinishedPlaying do VisualArqueiro: retornar FB_Archer_Blue_Idle, Set Looping true e Play. O spawn da flecha ocorre uma vez por timer; não duplique no OnFinishedPlaying. Play Sound 2D SC_ArrowShoot acompanha o disparo confirmado.

Em BP_ArrowProjectile adicione PaperSpriteComponent VisualFlecha (novo) com SPR_Arrow_Blue, visual sem colisão e orientação XY. Novas variáveis Expose on Spawn: Alvo (BP_Enemy_Base reference) e Dano (float 35); acrescente VelocidadeProjetil (float 1000) e bImpactou (bool false). Tick → validar Alvo e NOT Alvo.bResolvido, senão Destroy Actor. Calcular vetor XY até o alvo e Passo = VelocidadeProjetil * Delta Seconds; se distância <= Passo, chamar evento novo Impactar; senão avançar no vetor normalizado, preservando Z de apresentação. Isso evita atravessar o alvo em quadros longos.

Impactar: Branch NOT bImpactou → Set bImpactou true → validar Alvo → BPC_Health.AplicarDano(Dano) → SC_ArrowHit e efeito FB_ArrowHit → Destroy Actor. Não aplique dano também em overlap. Oriente a flecha pelo vetor XY, conferindo o eixo original do sprite no Editor.

BP_EffectFlipbook: adicione PaperFlipbookComponent VisualEfeito (novo), colisão desativada; variável FlipbookEfeito (PaperFlipbook reference, Expose on Spawn). BeginPlay → Set Flipbook → Set Looping false → Play from Start. OnFinishedPlaying → Destroy Actor. Use Z acima do terreno, sem alterar o colisor dos pedestais.

## 5. Spawner, ondas e resultado

Preserve **SpawnarInimigo**, **IntervaloSpawn**, **TotalInimigos**, **InimigosSpawnados** e o componente **RotaSpline**. A auditoria encontrou os padrões 2,5 s, 12 e 0. No SpawnarInimigo, confirme o Return Value antes de incrementar InimigosSpawnados e BP_TD_GameMode.InimigosAtivos; passe RotaSpline no pin Expose on Spawn do inimigo. Falhas de spawn devem parar/avisar o agendamento, sem contar um inimigo inexistente.

A vitória exige InimigosSpawnados == TotalInimigos, InimigosAtivos == 0 e vida da base > 0. Aplique o dano da última chegada antes dessa avaliação. Vida da base zero encerra com derrota. Ao resolver: Set bPartidaEncerrada true antes de emitir resultado, Clear and Invalidate Timer by Handle no spawner/torres, bloquear construção e mostrar WBP_EndGame. Toque SC_Victory ou SC_Defeat uma vez; Stop em AudioMusica antes da fanfarra.

## 6. Montagem dos quatro Widgets

As quatro cascas derivam de UserWidget e não contêm layout nem eventos. Os nomes de controles abaixo são novos e devem ser criados no Designer; marque Is Variable quando acessados no Graph. Configure anchors e teste 16:9.

1. **WBP_HUD**: Canvas Panel → Horizontal Box superior → TextBlock TxtOuro, ProgressBar BarraCastelo, TextBlock TxtOnda; Button BtnPause no canto direito. Crie referência GMRef para BP_TD_GameMode. Event Construct → Get Game Mode → Cast to BP_TD_GameMode → Set GMRef → Bind Event to AoOuroAlterado/AoEstadoAlterado → atualização inicial. TxtOuro recebe ToText(Ouro); BarraCastelo recebe Clamp(VidaAtual/VidaMaxima,0,1). BtnPause.OnClicked → Play Sound 2D SC_ButtonClick → criar WBP_PauseMenu → Add to Viewport → Set Game Paused true → Set Input Mode UI Only. No PlayerController, crie WBP_HUD uma vez após BeginPlay e guarde a referência.
2. **WBP_MainMenu**: Canvas → Vertical Box → título → Buttons BtnJogar e BtnSair; Slider SliderMusica e SliderSFX. BtnJogar → Open Level (L_TD_Arena01); BtnSair → Quit Game. Sliders OnValueChanged → Set Sound Mix Class Override como descrito no áudio. O projeto abre a arena atualmente; para um menu inicial, apresente este widget antes de iniciar o timer do spawner, ou crie um mapa de menu separadamente. Não dispare a onda antes de Jogar.
3. **WBP_EndGame**: Overlay escuro → Vertical Box → TextBlock TxtResultado → Buttons BtnReiniciar e BtnMenu. Expose on Spawn: bVitoria (bool novo). Construct → Branch bVitoria → texto Vitória/Derrota. BtnReiniciar → Set Game Paused false → Open Level L_TD_Arena01. BtnMenu precisa parar os timers e abrir a apresentação inicial; até existir mapa de menu, recarregue a arena em estado de menu, sem iniciar spawns automaticamente.
4. **WBP_PauseMenu**: Overlay → Vertical Box → BtnContinuar, BtnReiniciar, BtnSair e os sliders de volume. BtnContinuar → Set Game Paused false → Remove from Parent → Set Input Mode Game And UI → Show Mouse Cursor true. BtnReiniciar desfaz pause antes de Open Level. Eventos dos botões reproduzem SC_ButtonClick; eventos dos sliders não devem repetir o som continuamente.

Button → Style: Normal usa *_Regular, Pressed usa *_Pressed, Hovered pode reutilizar Regular com tint leve. Texturas de ribbons/banners contêm folhas: configure UV/recortes ou sprites para a região desejada, sem esticar a folha inteira como um botão. BarraCastelo pode começar com o brush da ProgressBar e as texturas BigBar_Base/Fill. Identifique visualmente os doze ícones antes de rotulá-los; use texto legível para símbolos ausentes.

## Validação manual necessária

Compile/Save após cada Blueprint. Teste compra com 250, saldo insuficiente, pedestal ocupado e falha de spawn; dano único, alvo destruído em voo e chegada exclusiva da morte; guerreiro morre em 3 flechas, lanceiro em 6; quinta invasão derrota o castelo. Valide vitória na última morte e derrota na última chegada, pausa/retomada sem duplicar timers e sliders controlando grupos independentes. Escute cada cue, duas emendas do loop musical e efeitos simultâneos. Estas verificações de gameplay/escuta ainda não foram executadas.

## Inventário de assets salvos/reutilizados

A lista abaixo foi gerada pelos relatórios de importação e pela recarga dos assets. SoundCues listados são cascas, não áudio funcional.
- /Game/Art/TinySwords/Effects/FB_ArrowHit
- /Game/Art/TinySwords/Effects/FB_BuildDust
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_00
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_01
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_02
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_03
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_04
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_05
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_06
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_07
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_08
- /Game/Art/TinySwords/Effects/Sprites/SPR_ArrowHit_09
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_00
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_01
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_02
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_03
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_04
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_05
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_06
- /Game/Art/TinySwords/Effects/Sprites/SPR_BuildDust_07
- /Game/Art/TinySwords/Effects/T_ArrowHit
- /Game/Art/TinySwords/Effects/T_BuildDust
- /Game/Art/TinySwords/Units/Blue/Archer/FB_Archer_Blue_Shoot
- /Game/Art/TinySwords/Units/Blue/Archer/SPR_Arrow_Blue
- /Game/Art/TinySwords/Units/Blue/Archer/T_Arrow_Blue
- /Game/TowerDefense/Audio/BGM_BattleTheme
- /Game/TowerDefense/Audio/SC_ArrowHit
- /Game/TowerDefense/Audio/SC_ArrowShoot
- /Game/TowerDefense/Audio/SC_BGM_Battle
- /Game/TowerDefense/Audio/SC_BuildError
- /Game/TowerDefense/Audio/SC_BuildTower
- /Game/TowerDefense/Audio/SC_ButtonClick
- /Game/TowerDefense/Audio/SC_CastleDamage
- /Game/TowerDefense/Audio/SC_Defeat
- /Game/TowerDefense/Audio/SC_EnemyDeath
- /Game/TowerDefense/Audio/SC_Victory
- /Game/TowerDefense/Audio/SCl_Music
- /Game/TowerDefense/Audio/SCl_SFX
- /Game/TowerDefense/Audio/SFX_ArrowHit_01
- /Game/TowerDefense/Audio/SFX_ArrowHit_02
- /Game/TowerDefense/Audio/SFX_ArrowShoot_01
- /Game/TowerDefense/Audio/SFX_ArrowShoot_02
- /Game/TowerDefense/Audio/SFX_ArrowShoot_03
- /Game/TowerDefense/Audio/SFX_BuildError
- /Game/TowerDefense/Audio/SFX_BuildTower
- /Game/TowerDefense/Audio/SFX_ButtonClick
- /Game/TowerDefense/Audio/SFX_CastleDamage
- /Game/TowerDefense/Audio/SFX_Defeat
- /Game/TowerDefense/Audio/SFX_EnemyDeath_01
- /Game/TowerDefense/Audio/SFX_EnemyDeath_02
- /Game/TowerDefense/Audio/SFX_Victory
- /Game/TowerDefense/Audio/SM_Master
- /Game/TowerDefense/Blueprints/BP_ArrowProjectile
- /Game/TowerDefense/Blueprints/BP_EffectFlipbook
- /Game/TowerDefense/UI/Textures/T_UI_Banner_Slots
- /Game/TowerDefense/UI/Textures/T_UI_Banner
- /Game/TowerDefense/UI/Textures/T_UI_BigBar_Base
- /Game/TowerDefense/UI/Textures/T_UI_BigBar_Fill
- /Game/TowerDefense/UI/Textures/T_UI_BigBlueButton_Pressed
- /Game/TowerDefense/UI/Textures/T_UI_BigBlueButton_Regular
- /Game/TowerDefense/UI/Textures/T_UI_BigRedButton_Pressed
- /Game/TowerDefense/UI/Textures/T_UI_BigRedButton_Regular
- /Game/TowerDefense/UI/Textures/T_UI_BigRibbons
- /Game/TowerDefense/UI/Textures/T_UI_Icon_01
- /Game/TowerDefense/UI/Textures/T_UI_Icon_02
- /Game/TowerDefense/UI/Textures/T_UI_Icon_03
- /Game/TowerDefense/UI/Textures/T_UI_Icon_04
- /Game/TowerDefense/UI/Textures/T_UI_Icon_05
- /Game/TowerDefense/UI/Textures/T_UI_Icon_06
- /Game/TowerDefense/UI/Textures/T_UI_Icon_07
- /Game/TowerDefense/UI/Textures/T_UI_Icon_08
- /Game/TowerDefense/UI/Textures/T_UI_Icon_09
- /Game/TowerDefense/UI/Textures/T_UI_Icon_10
- /Game/TowerDefense/UI/Textures/T_UI_Icon_11
- /Game/TowerDefense/UI/Textures/T_UI_Icon_12
- /Game/TowerDefense/UI/Textures/T_UI_SmallBar_Base
- /Game/TowerDefense/UI/Textures/T_UI_SmallBar_Fill
- /Game/TowerDefense/UI/Textures/T_UI_SmallBlueRoundButton_Pressed
- /Game/TowerDefense/UI/Textures/T_UI_SmallBlueRoundButton_Regular
- /Game/TowerDefense/UI/Textures/T_UI_SmallBlueSquareButton_Pressed
- /Game/TowerDefense/UI/Textures/T_UI_SmallBlueSquareButton_Regular
- /Game/TowerDefense/UI/Textures/T_UI_SmallRedRoundButton_Pressed
- /Game/TowerDefense/UI/Textures/T_UI_SmallRedRoundButton_Regular
- /Game/TowerDefense/UI/Textures/T_UI_SmallRedSquareButton_Pressed
- /Game/TowerDefense/UI/Textures/T_UI_SmallRedSquareButton_Regular
- /Game/TowerDefense/UI/Textures/T_UI_SmallRibbons
- /Game/TowerDefense/UI/Textures/T_UI_TinyRoundBlueButton
- /Game/TowerDefense/UI/Textures/T_UI_TinyRoundRedButton
- /Game/TowerDefense/UI/Textures/T_UI_TinySquareBlueButton
- /Game/TowerDefense/UI/Textures/T_UI_TinySquareRedButton
- /Game/TowerDefense/UI/WBP_EndGame
- /Game/TowerDefense/UI/WBP_EndGame
- /Game/TowerDefense/UI/WBP_HUD
- /Game/TowerDefense/UI/WBP_HUD
- /Game/TowerDefense/UI/WBP_MainMenu
- /Game/TowerDefense/UI/WBP_MainMenu
- /Game/TowerDefense/UI/WBP_PauseMenu
- /Game/TowerDefense/UI/WBP_PauseMenu
