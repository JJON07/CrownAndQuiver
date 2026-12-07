# Decisões técnicas

| Decisão | Motivo e aplicação |
|---|---|
| Unreal Engine 4.27.2 e Blueprints | Requisitos do projeto. Use recursos compatíveis com essa versão e mantenha a lógica do jogo em Blueprints. |
| Single-player com GameModeBase | Centraliza as regras de uma partida local. Um GameState próprio pode ser reavaliado se surgir uma necessidade concreta de compartilhar estado. |
| Câmera do mapa e PlayerController | O mapa define o enquadramento e o CameraActor usa a ativação nativa para o Player 0. O controlador resolve a interação com o mouse, e o canal dedicado evita que elementos da arena interceptem o clique destinado ao pedestal. |
| Etapa 1 validada no Editor | Em PIE, o PlayerController recebeu cliques, identificou os dois pedestais pelo canal `BuildInteract` e ignorou o piso. O cursor e a câmera fixa também foram validados. |
| Rota por Spline e distância | A pista é definida no mapa e o inimigo avança pela distância percorrida. A chegada e a morte são desfechos mutuamente exclusivos e processados uma vez, para evitar dano e recompensa duplicados. |
| Paper2D para apresentação | Flipbooks preservam o fluxo de animação em pixel art. Componentes 3D independentes controlam colisão, detecção e movimento. O cenário usa geometria 3D. |
| Compra confirmada após spawn | Verificar disponibilidade, saldo e fase antes de criar a torre. Ocupar o pedestal e descontar moedas somente após a criação confirmada. |
| Dano no impacto do projétil | O próprio projétil consome o impacto antes de aplicar dano. Alvo inválido, destruído ou já resolvido encerra o voo com segurança. |
| Saúde reutilizável e detecção na torre | Inimigo e base já compartilham o ciclo de vida. A extração da detecção para um componente passa a fazer sentido quando houver outro consumidor dessa lógica. |
| Dados locais no início | Começar com valores padrão nos Blueprints de inimigo e torre e um array editável de estruturas Blueprint para ondas. Considerar DataTables com a expansão das variações ou a reutilização de sequências. |
| Evolução na primeira arena | A primeira versão jogável é a base do jogo. Cada etapa é validada no editor antes de avançar. |
| Edição de assets pela Unreal Editor | Criação e alteração de `.uasset` e `.umap` ocorrem pelo editor. Documentos de contexto ficam na raiz, junto ao `.uproject`. |

Ao alterar uma decisão, registre a justificativa e reflita a mudança na arquitetura ou no roteiro que ela afetar.
