# Crown & Quiver (`TD_2_5D`)

Jogo **Tower Defense 2D top-down** em pixel art medieval, single-player local, desenvolvido na **Unreal Engine 4.27.2** utilizando **100% Blueprints** (sem código C++ ou pasta `Source/`).

---

## Sobre o Jogo

Em **Crown & Quiver**, o jogador defende seu castelo posicionando torres táticas ao longo do campo de batalha para deter ondas progressivas de inimigos antes que alcancem a fortaleza.

### Principais Recursos
- **Fluxo completo de telas:** tela de abertura animada (`L_TD_Splash`) com transição automática para o Menu Principal (`L_TD_MainMenu`), seleção de arenas, menu de pausa e telas de Vitória/Derrota.
- **Inventário visual de torres e posicionamento livre:**
  - **Torre de Arqueiro (`100` moedas):** ataque rápido de precisão em alvo único com longo alcance (`650 UU`).
  - **Torre de Gelo (`120` moedas):** dispara projéteis gélidos que reduzem a velocidade dos inimigos (`580 UU`).
  - **Catapulta (`140` moedas):** dano explosivo radial em área (`AoE`), ideal contra grupos compactos (`600 UU`).
  - Ao selecionar uma torre no inventário, o jogador visualiza o fantasma da torre e o **círculo translúcido de área de alcance** em tempo real (ciano/verde em áreas válidas; vermelho sobre a estrada, próximo ao castelo, sobre outra torre ou sem moedas suficientes).
- **Inimigos e ondas orientados por dados (`DataTable`):**
  - 4 arquétipos distintos (**Normal**, **Corredor**, **Tanque com armadura** e **Chefe**), configurados por fase em `DT_Ondas_Arena01..03`.
- **Controles de partida:** botão de aceleração de tempo (`1x` / `2x`), pausa (`Esc` / botão no HUD), clique esquerdo para posicionar e clique direito para cancelar a torre na mão.

---

## Arenas Disponíveis

| Arena | Mapa | DataTable de Ondas |
| :--- | :--- | :--- |
| **Arena 01** | `Content/TowerDefense/Maps/L_TD_Arena01.umap` | `DT_Ondas_Arena01` |
| **Arena 02** | `Content/TowerDefense/Maps/L_TD_Arena02.umap` | `DT_Ondas_Arena02` |
| **Arena 03** | `Content/TowerDefense/Maps/L_TD_Arena03.umap` | `DT_Ondas_Arena03` |

---

## Estrutura do Projeto

```text
TD_2_5D/
├── TD_2_5D.uproject              # Descritor do projeto Unreal Engine 4.27 (Paper2D)
├── Config/                       # Configurações da engine, mapas padrão, cook e inputs
│   ├── DefaultEngine.ini
│   ├── DefaultGame.ini
│   ├── DefaultInput.ini
│   └── DefaultEditor.ini
├── Content/                      # Assets nativos da Unreal Engine (.uasset / .umap)
│   ├── Art/                      # Sprites, tilesets e flipbooks (estilo Tiny Swords)
│   ├── Materials/                # Materiais base
│   └── TowerDefense/
│       ├── Audio/                # Trilha sonora e efeitos sonoros (SoundCues)
│       ├── Blueprints/           # Lógica 100% Blueprint (torres, projéteis, inimigos, GameMode, PlayerController)
│       ├── Data/                 # Struct S_Onda e DataTables de ondas por arena
│       ├── Maps/                 # L_TD_Splash, L_TD_MainMenu e L_TD_Arena01..03
│       └── UI/                   # Widgets UMG (WBP_HUD, WBP_MainMenu, WBP_PauseMenu, WBP_EndGame) e texturas
└── SourceAssets/
    └── Data/                     # Arquivos CSV fonte das ondas (DT_Ondas_Arena01..03.csv)
```

---

## Como Abrir e Executar na Unreal Engine

### Pré-requisitos
- **Unreal Engine 4.27.2** instalada via Epic Games Launcher.
- Plugin **Paper2D** (já habilitado em `TD_2_5D.uproject` e incluído nativamente na UE 4.27).

### Passos
1. Clone este repositório:
   ```bash
   git clone https://github.com/JJON07/CrownAndQuiver.git
   ```
2. Abra o arquivo `TD_2_5D.uproject` dando duplo clique ou através da opção **Browse** no Unreal Project Browser (UE 4.27.2).
3. Aguarde a compilação inicial dos shaders/cache local (`DerivedDataCache` e `Intermediate` são gerados automaticamente).
4. Para testar o fluxo completo do jogo desde a abertura:
   - Abra `Content/TowerDefense/Maps/L_TD_Splash` (ou `L_TD_MainMenu`) e clique em **Play**, ou use **Standalone Game** (que inicia automaticamente em `L_TD_Splash`).
5. Para testar uma arena diretamente, abra `L_TD_Arena01`, `L_TD_Arena02` ou `L_TD_Arena03` e clique em **Play**.

---

## Créditos de Arte
- Sprites de cenário, construções e unidades baseados no pacote **Tiny Swords** (Pixel Frog).
