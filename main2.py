# Teste e conituo aprendizado
#  (PgZero roguelike) 
# Autor:kleyton lopes
# Licença: para domínio público

WIDTH = 640
HEIGHT = 520
TITLE = "Teste Basilius PgZero Roguelike"

TILE = 32
ROWS = HEIGHT // TILE
COLS = WIDTH // TILE

# --------------- Game state ---------------
game_state = "menu"  # "menu" | "playing" | "game_over"
music_enabled = True
sfx_enabled = True

# --------------- Mapa ---------------
# '#' = Parede, '.' = chão
RAW_MAP = [
     "####################",
    "#......#...........#",
    "#.####.#.#####.##..#",
    "#.#....#.....#..#..#",
    "#.#.####.###.#.##..#",
    "#.#.#......#.#.....#",
    "#...#.####.#.####..#",
    "###.#.#....#....#..#",
    "#...#.#....####.#..#",
    "#.#.########....#..#",
    "#.#.#....#...#..#..#",
    "#......#.....#.##..#",
    "#.#....#...#.#.....#",
    "#.############..####",
    "#..................#",
    "####################",
]

def is_wall_tile(tx, ty):
    if ty < 0 or ty >= len(RAW_MAP):
        return True
    if tx < 0 or tx >= len(RAW_MAP[0]):
        return True
    return RAW_MAP[ty][tx] == "#"



def is_blocked_pixel(x, y, radius=10):
    # Verifique quatro pontos de amostra ao redor do círculo
    points = [
        (x - radius, y),
        (x + radius, y),
        (x, y - radius),
        (x, y + radius),
    ]
    for px, py in points:
        tx = int(px // TILE)
        ty = int(py // TILE)
        if is_wall_tile(tx, ty):
            return True
    return False

def draw_map():
    for ty in range(ROWS):
        for tx in range(COLS):
            img = "tile_wall" if is_wall_tile(tx, ty) else "tile_floor"
            screen.blit(img, (tx*TILE, ty*TILE))

# --------------- Animação systema ---------------
class SpriteAnimation:
    def __init__(self, frames, fps):
        self.frames = frames
        self.fps = fps
        self.timer = 0.0
        self.index = 0

    def reset(self):
        self.timer = 0.0
        self.index = 0

    def update(self, dt):
        self.timer += dt
        step = 1.0 / max(1, self.fps)
        while self.timer >= step:
            self.timer -= step
            self.index = (self.index + 1) % len(self.frames)

    @property
    def image(self):
        return self.frames[self.index]

class Character:
    def __init__(self, x, y, animations, speed=80):
        # animação: ditar estado -> Animação de Sprite
        self.x = float(x)
        self.y = float(y)
        self.speed = float(speed)
        self.animations = animations
        self.state = "idle"
        self.radius = 10
        self._ensure_state_exists()
        self.animations[self.state].reset()

    def _ensure_state_exists(self):
        if self.state not in self.animations:
            raise ValueError("Missing animation state: " + self.state)

    def set_state(self, new_state):
        if new_state != self.state:
            self.state = new_state
            self._ensure_state_exists()
            self.animations[self.state].reset()

    def update(self, dt):
        self.animations[self.state].update(dt)

    def draw(self):
        image = self.animations[self.state].image
        screen.blit(image, (self.x - 16, self.y - 16))

class Hero(Character):
    def __init__(self, x, y):
        animations = {
            "idle": SpriteAnimation([f"hero_idle_{i}" for i in range(4)], fps=6),
            "walk": SpriteAnimation([f"hero_walk_{i}" for i in range(4)], fps=10),
        }
        super().__init__(x, y, animations, speed=95)
        self.move_target = (self.x, self.y)
        self.moving = False

    def try_move(self, dx, dy):
        if self.moving:
            return
        # grade passo a passo por TILE/2 para ficar mais suave
        step = TILE // 2
        target_x = self.x + dx * step
        target_y = self.y + dy * step
        if not is_blocked_pixel(target_x, target_y, self.radius):
            self.move_target = (target_x, target_y)
            self.moving = True
            if sfx_enabled:
                sounds.step.play()

    def update(self, dt):
        if self.moving:
            self.set_state("walk")
            # mover-se em direção ao alvo
            vx = self.move_target[0] - self.x
            vy = self.move_target[1] - self.y
            dist = (vx*vx + vy*vy) ** 0.5
            if dist < 1:
                self.x, self.y = self.move_target
                self.moving = False
                self.set_state("idle")
            else:
                ux = vx / dist
                uy = vy / dist
                nx = self.x + ux * self.speed * dt
                ny = self.y + uy * self.speed * dt
                if not is_blocked_pixel(nx, ny, self.radius):
                    self.x, self.y = nx, ny
                else:
                    # colisão no meio do caminho; pare
                    self.moving = False
                    self.set_state("idle")
        else:
            self.set_state("idle")
        super().update(dt)

class PatrolEnemy(Character):
    def __init__(self, x, y, species, territory, vx, vy):
        # espécies selecionam conjunto de sprites
        if species == "slime":
            anims = {
                "idle": SpriteAnimation([f"slime_idle_{i}" for i in range(4)], fps=6),
                "walk": SpriteAnimation([f"slime_walk_{i}" for i in range(4)], fps=10),
            }
            speed = 60
        elif species == "bat":
            anims = {
                "idle": SpriteAnimation([f"bat_idle_{i}" for i in range(4)], fps=6),
                "walk": SpriteAnimation([f"bat_walk_{i}" for i in range(4)], fps=12),
            }
            speed = 80
        else:
            raise ValueError("Unknown species")
        super().__init__(x, y, anims, speed=speed)
        self.territory = territory  # (esquerda, superior, direita, inferior)
        self.vx = float(vx)
        self.vy = float(vy)
        self.idle_timer = 0.0

    def update(self, dt):
        # faça uma breve pausa nas bordas para mostrar a animação ociosa
        if self.idle_timer > 0:
            self.idle_timer -= dt
            self.set_state("idle")
        else:
            self.set_state("walk")
            nx = self.x + self.vx * dt
            ny = self.y + self.vy * dt
            l, t, r, b = self.territory
            bounced = False
            if nx < l or nx > r:
                self.vx *= -1
                bounced = True
            else:
                self.x = nx
            if ny < t or ny > b:
                self.vy *= -1
                bounced = True
            else:
                self.y = ny
            if bounced:
                self.idle_timer = 0.4  # marcha lenta curta nas curvas
        super().update(dt)

# --------------- Level setup ---------------
def hero_start_pos():
    # encontre o ladrilho do primeiro andar próximo ao canto superior esquerdo
    for ty in range(ROWS):
        for tx in range(COLS):
            if not is_wall_tile(tx, ty):
                return (tx*TILE + TILE//2, ty*TILE + TILE//2)
    return (TILE, TILE)

def build_enemies():
    enemies = []
    # retângulos de território (em pixels)
    enemies.append(PatrolEnemy(320, 160, "slime", (TILE*5, TILE*3, TILE*10, TILE*6), 50, 0))
    enemies.append(PatrolEnemy(480, 320, "bat",   (TILE*12, TILE*8, TILE*18, TILE*13), 0, 60))
    enemies.append(PatrolEnemy(160, 360, "slime", (TILE*2, TILE*10, TILE*6, TILE*14), 50, 0))
    return enemies

hero = None
enemies = []
lives = 1  # morte com um toque (vibe roguelike)

def start_game():
    global hero, enemies, lives, game_state
    hx, hy = hero_start_pos()
    hero = Hero(hx, hy)
    enemies = build_enemies()
    lives = 1
    game_state = "playing"
    if music_enabled:
        music.play("bgm")

def stop_music():
    music.stop()

# --------------- Menu UI ---------------
from pgzero.rect import Rect  # PgZero embutido
menu_buttons = {
    "start": Rect((WIDTH//2 - 120, 180), (240, 50)),
    "audio": Rect((WIDTH//2 - 120, 250), (240, 50)),
    "exit":  Rect((WIDTH//2 - 120, 320), (240, 50)),
}

def draw_menu():
    screen.clear()
    screen.draw.text("LABIRINTO JOGO", center=(WIDTH//2, 90), fontsize=64)
    # butões
    def btn(label, key, extra=""):
        rect = menu_buttons[key]
        screen.draw.filled_rect(rect, (30, 30, 30))
        screen.draw.text(label + extra, center=rect.center, fontsize=36)
    btn("Start Game", "start")
    extra = " (ON)" if (music_enabled and sfx_enabled) else " (OFF)"
    btn("Musica & SFX", "audio", extra)
    btn("Exit", "exit")
    screen.draw.text("Use as setas do teclado para se mover. Evite os inimigos!", center=(WIDTH//2, HEIGHT-40), fontsize=28)

def on_mouse_down(pos):
    global music_enabled, sfx_enabled
    if game_state != "menu":
        return
    if menu_buttons["start"].collidepoint(pos):
        if sfx_enabled:
            sounds.select.play()
        start_game()
    elif menu_buttons["audio"].collidepoint(pos):
        if sfx_enabled:
            sounds.select.play()
        # alternar ambos
        if music_enabled:
            stop_music()
        music_enabled = not music_enabled
        sfx_enabled = music_enabled  # mantenha simples: uma alternância para ambos
    elif menu_buttons["exit"].collidepoint(pos):
        if sfx_enabled:
            sounds.select.play()
        raise SystemExit

# --------------- Entrada ---------------
def on_key_down(key):
    if game_state != "playing":
        return
    if key.name in ("UP", "W"):
        hero.try_move(0, -1)
    elif key.name in ("DOWN", "S"):
        hero.try_move(0, 1)
    elif key.name in ("LEFT", "A"):
        hero.try_move(-1, 0)
    elif key.name in ("RIGHT", "D"):
        hero.try_move(1, 0)

# --------------- Main loop ---------------
def update(dt):
    global game_state
    if game_state == "playing":
        hero.update(dt)
        for e in enemies:
            e.update(dt)
        # colisão com inimigos
        for e in enemies:
            dx = e.x - hero.x
            dy = e.y - hero.y
            if dx*dx + dy*dy < (e.radius + hero.radius)**2:
                if sfx_enabled:
                    sounds.hit.play()
                end_game()

        # --- condição de vitória (chegar ao centro do mapa) ---
        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        if abs(hero.x - center_x) < 20 and abs(hero.y - center_y) < 20:
            victory_game()

def end_game():
    global game_state
    game_state = "game_over"
    stop_music()

def victory_game():
    global game_state
    game_state = "victory"
    stop_music()
    if sfx_enabled:
        sounds.select.play()

def draw():
    if game_state == "menu":
        draw_menu()
    elif game_state == "playing":
        screen.clear()
        draw_map()
        hero.draw()
        for e in enemies:
            e.draw()
        screen.draw.text("Evite as patrulhas, chege no centro!", topleft=(10, 10), fontsize=28)
    elif game_state == "game_over":
        screen.clear()
        draw_map()
        hero.draw()
        for e in enemies:
            e.draw()
        screen.draw.text("FIM DO JOGO", center=(WIDTH//2, HEIGHT//2 - 30), fontsize=72)
        screen.draw.text("Click para voltar ao Menu", center=(WIDTH//2, HEIGHT//2 + 30), fontsize=36)
    elif game_state == "victory":
        screen.clear()
        draw_map()
        hero.draw()
        for e in enemies:
            e.draw()
        screen.draw.text("VOCE VENCEU!", center=(WIDTH//2, HEIGHT//2 - 30), fontsize=72, color="yellow")
        screen.draw.text("Click para voltar ao Menu", center=(WIDTH//2, HEIGHT//2 + 30), fontsize=36)

def on_mouse_up(pos):
    global game_state
    if game_state in ("game_over", "victory"):
        game_state = "menu"
