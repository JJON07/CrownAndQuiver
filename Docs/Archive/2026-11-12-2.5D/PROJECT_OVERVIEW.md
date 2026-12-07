# TD_2_5D

Tower Defense 2.5D single-player local, desenvolvido em Blueprints na Unreal Engine 4.27.2. O jogador administra a defesa de uma arena com câmera aérea fixa e mouse. O terreno, a pista e os pedestais são tridimensionais. Sprites e Flipbooks de pixel art integram os personagens e outros elementos visuais à cena.

## Como se joga

1. O jogador começa com moedas e uma base com vida.
2. Os inimigos surgem em ondas e percorrem uma pista curva até a base.
3. O jogador clica em pedestais para construir torres de acordo com o saldo disponível.
4. As torres detectam alvos próximos e disparam automaticamente. Inimigos derrotados concedem moedas para novas construções e, em etapas posteriores, melhorias.
5. Inimigos que chegam ao fim da rota causam dano à base. A partida termina em vitória ao concluir a última onda com a base viva, ou em derrota quando a vida da base chega a zero.

## Primeira versão jogável

Uma arena do próprio jogo, com uma rota, um tipo de inimigo, um tipo de torre, pedestais, projéteis, moedas, duas ondas iniciais e uma base. O HUD mostra saldo, vida da base, onda e resultado. A partida é jogada com o mouse, com cursor visível e sem personagem controlável.

Após a validação desse ciclo, o jogo pode receber novas torres e inimigos, seleção de construção, melhorias, menus, arte, efeitos e áudio. As etapas e os testes estão em `ROADMAP.md`.
