import pygame, random, sys
pygame.init()
W, H = 1200, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Hold & Strike")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 60)
small = pygame.font.SysFont(None, 28)
FLOOR = H - 80
PW, PH = 40, 100                       # player size

SLASH_DMG, SLASH_RANGE, SLASH_FRAMES = 10, 90, 15     # close attack
SHOT_DMG, SHOT_SPEED, SHOT_COOLDOWN = 15, 8, 40       # far attack (slow line)
JUMP_V, GRAVITY = 11, 0.4                             # jump apex = ~151 px = 1.5 x PH

KEYS1 = dict(left=pygame.K_a, right=pygame.K_d, jump=pygame.K_w,
             slash=pygame.K_f, thrust=pygame.K_g, block=pygame.K_h)
KEYS2 = dict(left=pygame.K_LEFT, right=pygame.K_RIGHT, jump=pygame.K_UP,
             slash=pygame.K_COMMA, thrust=pygame.K_PERIOD, block=pygame.K_SLASH)

class Fighter:
    def __init__(self, x, color, keys, name):
        self.x0, self.color, self.keys, self.name = x, color, keys, name
        self.reset()
    def reset(self):
        self.x, self.dir = self.x0, 1
        self.hp, self.move, self.timer = 100, None, 0
        self.y, self.vy = 0, 0         # y = height above the ground

p1 = Fighter(300, (60, 120, 255), KEYS1, "P1")
p2 = Fighter(900, (255, 80, 80), KEYS2, "P2")
shots = []                             # each shot: [x, direction, target, height]
mode = None                            # None = menu, 1 = 1v1, 2 = vs bot

def enemy(me): return p2 if me is p1 else p1

def damage(target, dmg):
    if target.move != "block":         # shield up = no damage
        target.hp -= dmg

# ---- functions the model will call: slash(p1), thrust(p1), block(p1), jump(p1) ----
def slash(me):
    if me.timer == 0: me.move, me.timer = "slash", SLASH_FRAMES
def thrust(me):
    if me.timer == 0:
        me.move, me.timer = "thrust", SHOT_COOLDOWN
        shots.append([me.x, me.dir, enemy(me), me.y + 60])   # 60 = shot height above the shooter's feet
def block(me):
    if me.timer == 0: me.move, me.timer = "block", 30
def jump(me):
    if me.y == 0: me.vy = JUMP_V

def bot_ai(me):
    t = enemy(me)
    if abs(me.x - t.x) > 80:
        me.x += -3 if me.x > t.x else 3
    if me.timer == 0 and random.random() < 0.02:
        random.choice([slash, thrust, block, jump])(me)

def start(m):
    global mode
    mode = m
    p2.name = "P2" if m == 1 else "BOT"
    for f in (p1, p2): f.reset()
    shots.clear()

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE: mode = None
            if mode is None:
                if e.key == pygame.K_1: start(1)
                if e.key == pygame.K_2: start(2)
                continue
            if e.key == pygame.K_r: start(mode)
            for f in ([p1, p2] if mode == 1 else [p1]):
                k = f.keys
                if e.key == k["slash"]:  slash(f)
                if e.key == k["thrust"]: thrust(f)
                if e.key == k["block"]:  block(f)
                if e.key == k["jump"]:   jump(f)

    # ---- menu ----
    if mode is None:
        screen.fill((0, 0, 0))
        screen.blit(font.render("HOLD & STRIKE", True, (255, 255, 255)), (420, 220))
        screen.blit(font.render("1 = 1 vs 1      2 = 1 vs Bot", True, (255, 255, 255)), (330, 320))
        pygame.display.flip(); clock.tick(60)
        continue

    # ---- movement ----
    keys = pygame.key.get_pressed()
    for f in ([p1, p2] if mode == 1 else [p1]):
        f.x += (keys[f.keys["right"]] - keys[f.keys["left"]]) * 5
        f.x = max(PW, min(W - PW, f.x))

    alive = p1.hp > 0 and p2.hp > 0
    if alive and mode == 2: bot_ai(p2)

    # face each other
    p1.dir = 1 if p2.x > p1.x else -1
    p2.dir = -p1.dir

    # gravity
    for f in (p1, p2):
        if f.y > 0 or f.vy > 0:
            f.y += f.vy
            f.vy -= GRAVITY
            if f.y <= 0: f.y, f.vy = 0, 0

    # timers + slash hit
    for f in (p1, p2):
        if f.timer:
            f.timer -= 1
            if f.timer == 0:
                t = enemy(f)
                if f.move == "slash" and alive and abs(f.x - t.x) <= SLASH_RANGE and abs(f.y - t.y) < PH:
                    damage(t, SLASH_DMG)
                f.move = None

    # shots: hit only if the line really touches the player's body
    for s in shots[:]:
        s[0] += s[1] * SHOT_SPEED
        t = s[2]
        if alive and abs(s[0] - t.x) <= PW // 2 and t.y <= s[3] <= t.y + PH:
            damage(t, SHOT_DMG); shots.remove(s)
        elif s[0] < 0 or s[0] > W:
            shots.remove(s)

    # ---- draw ----
    screen.fill((0, 0, 0))
    pygame.draw.rect(screen, (0, 200, 0), (0, FLOOR, W, 80))
    for f in (p1, p2):
        top = FLOOR - PH - f.y
        pygame.draw.rect(screen, f.color, (f.x - PW // 2, top, PW, PH))
        fx = f.x + f.dir * PW // 2           # facing arrow on the front side
        pygame.draw.polygon(screen, (255, 255, 255),
                            [(fx, top + 15), (fx + f.dir * 15, top + 25), (fx, top + 35)])
        screen.blit(small.render(f.name, True, (255, 255, 255)), (f.x - 15, top - 25))
        if f.move == "slash":
            pygame.draw.rect(screen, (255, 255, 255), (min(f.x, f.x + f.dir * SLASH_RANGE), top + 55, SLASH_RANGE, 8))
        elif f.move == "block":
            pygame.draw.rect(screen, (200, 200, 200), (f.x + f.dir * 30 - 4, top, 8, PH))
    for s in shots:
        y = FLOOR - s[3]
        pygame.draw.line(screen, (255, 255, 0), (s[0], y), (s[0] - s[1] * 40, y), 4)

    pygame.draw.rect(screen, p1.color, (50, 30, 3 * max(p1.hp, 0), 25))
    pygame.draw.rect(screen, p2.color, (W - 350, 30, 3 * max(p2.hp, 0), 25))
    if not alive:
        winner = p2.name if p1.hp <= 0 else p1.name
        screen.blit(font.render(winner + " WINS  (R = restart, ESC = menu)", True, (255, 255, 255)), (250, 300))

    pygame.display.flip()
    clock.tick(60)