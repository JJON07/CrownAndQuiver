# Roteiro de desenvolvimento

A etapa 1 foi concluída e validada na Unreal Engine 4.27.2. Em Play in Editor, o PlayerController recebeu os cliques, identificou cada pedestal pelo canal `BuildInteract` e ignorou o piso. Os critérios abaixo serão verificados no mapa que continuará sendo a primeira arena do jogo.

| Prioridade | Entrega | Critérios de validação |
|---|---|---|
| **Entrega 1 — Montagem do Cenário (`L_TD_Arena01`)** | Arena fechada com piso e bordas ou paredes; marcação visual do trajeto; pedestais `BP_BuildPedestal`; ponto objetivo final (Base/Cristal); ambientação híbrida 3D/2.5D. Cenário 3D sem Starter Content. | Arena legível pela câmera; trajeto e objetivo final reconhecíveis; pedestais clicáveis; colisões da arena independentes de sprites. |
| **Entrega 2 — Movimentação e Animações** | Rota via `SplineComponent` no `BP_EnemySpawner`. `BP_Enemy_Base` avança por `Distância atual + Velocidade * Delta Seconds`, detecta a chegada uma única vez e anima via `PaperFlipbookComponent`. Sem NavMesh. Paper2D é visual, com movimento e colisão 3D independentes. | Inimigo percorre a spline e anima no trajeto; chegada processada uma vez mesmo se ultrapassar o comprimento num quadro; colisão 3D não depende do sprite. |
| 3. Vida, construção e torre | Componente de vida, saldo inicial, custo, pedestal e torre com detecção. | Uma compra válida cria uma torre e cobra uma vez. Saldo insuficiente, pedestal ocupado, fase bloqueada e falha de spawn preservam o saldo e a ocupação. A torre adquire inimigos já dentro da esfera e troca de alvo quando necessário. |
| 4. Projétil e recompensa | Disparo, impacto e pagamento pela morte. | Um impacto válido aplica dano uma vez, inclusive com eventos de colisão repetidos. Um alvo destruído durante o voo encerra o projétil com segurança. Cada morte paga uma recompensa. |
| 5. Base, ondas e HUD | Vida da base, duas ondas, vitória, derrota e interface da partida. | A chegada aplica dano uma vez e é exclusiva da morte. A próxima onda começa após o último inimigo resolvido. Teste vitória, derrota no fim da última onda, bloqueio de construção após o resultado e restauração do estado ao reiniciar. O HUD acompanha as mudanças. |
| 6. Conteúdo e apresentação | Variações, melhorias, seleção de construção, menus, arte, efeitos e áudio. | Valide cada adição no ciclo existente. Confira a leitura dos sprites e da pista, e se cliques nos controles da UI são consumidos antes da interação com a arena. |

## Ponto de partida verificado

- `TD_2_5D.uproject` existe e está associado à linha 4.27. A instalação em `D:\Unreal\UE_4.27` é 4.27.2.
- `Content` estava vazia. O mapa padrão em `Config/DefaultEngine.ini` apontava para o template da Engine.
- A leitura detalhada dos componentes nos Blueprints deve ser feita no Editor antes de implementar as próximas etapas.
