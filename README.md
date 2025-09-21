
# Labirinto jogo (PgZero)

Um mini-roguelike feito **somente** com PgZero.

## Controles
- **Setas/WASD** para mover.
- Clique nos botões do menu para **Start**, **Musica & SFX ON/OFF** e **Exit**.
- Na tela de *Fim do jogo*, clique para voltar ao menu.

## Estrutura
```
pgzero_roguelike/
  main2.py
  images/
    hero_idle_0..3.png, hero_walk_0..3.png
    slime_idle_0..3.png, slime_walk_0..3.png
    bat_idle_0..3.png, bat_walk_0..3.png
    tile_floor.png, tile_wall.png
  sounds/
    bgm.wav, step.wav, hit.wav, select.wav
```

## Observações
- Nenhuma biblioteca além do **PgZero** foi usada no código do jogo (somente módulo padrão do Python e PgZero).
- Os sprites são simples e **animados** para tanto parados (*idle*) quanto andando (*walk*).
- Inimigos patrulham os terrítorios de acordo como se pede**territórios** e causam derrota ao encostar no herói.
- O botão **Exit** fecha o jogo (levanta `SystemExit`).

Bom jogo!
