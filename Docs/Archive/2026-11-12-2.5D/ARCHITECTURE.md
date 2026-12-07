# Arquitetura técnica

## Ambiente e organização

O projeto `TD_2_5D.uproject` tem `EngineAssociation` igual a `4.27`. O arquivo `Engine/Build/Build.version` da instalação em `D:\Unreal\UE_4.27` confirma a versão **4.27.2**. O modo de jogo é single-player local e a lógica é implementada em Blueprints.

A organização planejada usa `Content/TowerDefense/` como raiz dos assets, com `Maps/`, `Blueprints/`, `UI/` e `Art/`. Adicione `Data/` e `Audio/` quando houver conteúdo correspondente. Os nomes abaixo identificam elementos planejados. A pasta `Content` estava vazia na inspeção inicial.

## Responsabilidades

| Elemento | Dados e responsabilidades |
|---|---|
| `BP_TD_GameMode` (`GameModeBase`) | Saldo, fase da partida, onda e resultado. Valida compras, concede recompensas, coordena spawns e decide vitória ou derrota. |
| `BP_TD_PlayerController` | Controla o cursor, identifica o pedestal pelo canal de trace de construção e encaminha a solicitação. Cria o HUD e encaminha interações da interface. |
| `CameraActor` | Câmera aérea fixa colocada no mapa, com ativação nativa para o Player 0. Posição, rotação e FOV são ajustados no ator. |
| `BP_EnemySpawner` | Spline editável da rota inicial. Cria o inimigo no início da pista e entrega a referência da rota no spawn. |
| `BP_Enemy_Base` | Distância percorrida, velocidade, recompensa e dano de chegada. Usa colisor 3D e Flipbook visual. Comunica um único desfecho ao GameMode. |
| `BPC_Health` | Vida máxima e atual. Aplica dano e sinaliza mudanças e a transição para zero. Reutilizado pelo inimigo e pela base. |
| `BP_BuildPedestal` | Caixa de interação, ponto de montagem e referência à torre instalada. A referência determina a ocupação. |
| `BP_Tower_Base` | Esfera de detecção, alcance, alvo atual, intervalo e dano do disparo. Valida o alvo e cria o projétil. |
| `BP_Projectile_Base` | Recebe alvo e dano no spawn. Controla o voo e aplica dano uma vez em um impacto válido. |
| `BP_BaseCore` | Base visível com `BPC_Health`. A perda de toda a vida informa a derrota ao GameMode. |
| `WBP_HUD` | Lê os valores iniciais e reage a Event Dispatchers de saldo, vida, onda e resultado. |

Resolva as referências da base e do spawner na inicialização do mapa. Cada ator recebe as referências de que precisa. Mantenha o saldo e a onda no GameMode e a vida da base no componente da base. O HUD exibe esses dados. A detecção fica na torre enquanto houver uma única classe que precise dessa lógica.

## Fluxos e casos de falha

### Construção

O GameMode recebe o pedestal e a classe de torre solicitada. Valida referências, fase em que a construção é permitida, pedestal livre e saldo suficiente. Tenta criar a torre no ponto de montagem. Confirma o spawn por uma referência válida e, só então, marca a ocupação, desconta o custo e notifica a interface. Se uma validação ou o spawn falhar, a solicitação termina com saldo e ocupação preservados. Solicitações repetidas devem passar pela mesma validação.

### Rota, morte e chegada

O inimigo soma velocidade × tempo do quadro à distância, limita o valor ao comprimento da Spline e consulta a posição em coordenadas de mundo. A chegada decorre da comparação com o comprimento da rota. Use um estado de resolução no inimigo e marque-o como resolvido antes de emitir o desfecho ou chamar lógica externa. A chegada causa dano à base uma vez. A morte por dano concede a recompensa uma vez. Ambos os desfechos removem o inimigo ativo da onda por um único fluxo.

### Detecção e projétil

A esfera da torre usa consultas de colisão e overlap com o colisor 3D do inimigo. Configure as duas respostas e habilite `Generate Overlap Events` nos dois componentes. O teste de aquisição deve incluir inimigos já presentes quando a torre é construída. Antes do disparo, confira a validade do alvo e o alcance.

O projétil valida a referência e o estado do alvo durante o voo e no impacto. Se o alvo foi destruído ou já resolveu seu desfecho, encerre o projétil. Ao confirmar o impacto no alvo, registre o consumo antes de aplicar dano, para que notificações de colisão repetidas sejam ignoradas. O impacto é a origem do dano no fluxo com projéteis.

### Ondas e interface

O GameMode usa temporizadores para programar spawns e mantém duas contagens: inimigos que ainda precisam surgir e inimigos ativos. Um spawn confirmado atualiza as duas contagens. Um desfecho de inimigo reduz a quantidade ativa. Ao resolver uma chegada, aplique o dano à base antes de verificar se a última onda foi concluída. A onda termina quando ambas as contagens chegam a zero. Falha de spawn deve ser tratada como erro de configuração. A vitória exige a última onda concluída com a base viva. Ao concluir a partida, interrompa os novos spawns, bloqueie compras e preserve o resultado até o reinício.

### Arte e colisão

Paper2D é usado para sprites e animação Flipbook. Movimento e colisões ficam em componentes 3D independentes. Use cápsula ou esfera nos inimigos, esfera nas torres e caixa nos pedestais. O canal de trace de construção começa com resposta `Ignore`, e a caixa do pedestal responde com `Block`. Prefira `Masked` para transparência binária e `Unlit` quando o sprite precisar preservar as cores da arte. Ajuste `Translucency Sort Priority` no componente visual que usa um material translúcido apenas quando houver um problema concreto de ordem de desenho.
