# TD_2_5D

Tower Defense **2D de visão superior** em pixel art medieval, single-player local, desenvolvido em Blueprints na Unreal Engine 4.27.2. O projeto existente mantém seu nome. O jogador administra as defesas pelo mouse, com cursor visível e câmera ortográfica fixa. Os inimigos avançam no plano XY.

## Como se joga

1. O jogador começa com moedas e uma base com vida.
2. Os inimigos surgem em ondas e percorrem uma rota curva até a base.
3. O jogador clica em pedestais e usa moedas para construir torres.
4. As torres detectam alvos próximos e atacam automaticamente. Inimigos derrotados rendem moedas para expandir e, posteriormente, melhorar as defesas.
5. Inimigos que chegam ao destino causam dano à base. O jogador vence ao concluir a última onda com a base viva e perde quando a vida da base chega a zero.

## Direção visual

Paper2D sustenta o cenário em TileMaps e sprites, com Flipbooks para inimigos, torres e efeitos. Tiny Swords, da Pixel Frog, orienta o terreno, a água, os penhascos, as construções, a vegetação e os personagens. A primeira arena será `L_TD_Arena01`. A versão de primitivas 3D fica preservada durante a transição. [Tiny Swords](https://pixelfrog-assets.itch.io/tiny-swords)

## Primeira versão jogável

Uma arena com uma rota, um tipo de inimigo, um tipo de torre, pedestais, projéteis, moedas, duas ondas iniciais e uma base. O HUD mostra saldo, vida da base, onda e resultado. Essa versão é a base para menus, melhorias, novos conteúdos, efeitos e áudio. Consulte `ROADMAP.md` para a sequência e os critérios.
