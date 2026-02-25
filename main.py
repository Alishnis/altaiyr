import math
import random
import sys

import pygame


WIDTH, HEIGHT = 960, 640
FPS = 60
TITLE = "Star Defender"

WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
BLUE = (80, 140, 255)
RED = (225, 80, 80)
GREEN = (80, 220, 140)
YELLOW = (255, 215, 100)
PURPLE = (165, 120, 255)


class Player:
    def __init__(self):
        self.width = 48
        self.height = 34
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 90
        self.speed = 6
        self.color = BLUE

        self.max_hp = 5
        self.hp = self.max_hp
        self.shoot_cooldown = 220
        self.last_shot = 0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed

        self.x = max(0, min(WIDTH - self.width, self.x))
        self.y = max(0, min(HEIGHT - self.height, self.y))

    def can_shoot(self, now):
        return now - self.last_shot >= self.shoot_cooldown

    def shoot(self, now):
        self.last_shot = now
        bullet_x = self.x + self.width // 2 - 3
        bullet_y = self.y - 14
        return Bullet(bullet_x, bullet_y, -9, is_player=True)

    def draw(self, screen):
        body = self.rect
        pygame.draw.rect(screen, self.color, body, border_radius=8)

        cockpit = pygame.Rect(self.x + self.width // 2 - 8, self.y + 6, 16, 10)
        pygame.draw.rect(screen, WHITE, cockpit, border_radius=4)

        wing_left = [(self.x, self.y + self.height), (self.x + 12, self.y + self.height), (self.x + 6, self.y + self.height + 10)]
        wing_right = [
            (self.x + self.width, self.y + self.height),
            (self.x + self.width - 12, self.y + self.height),
            (self.x + self.width - 6, self.y + self.height + 10),
        ]
        pygame.draw.polygon(screen, self.color, wing_left)
        pygame.draw.polygon(screen, self.color, wing_right)


class Enemy:
    def __init__(self, level):
        self.width = random.randint(32, 48)
        self.height = random.randint(24, 34)
        self.x = random.randint(0, WIDTH - self.width)
        self.y = random.randint(-220, -40)
        self.speed = random.uniform(1.6, 2.7) + level * 0.25

        self.max_hp = 1 + level // 3
        self.hp = self.max_hp
        self.score_value = 8 + self.max_hp * 6

        hue_shift = min(level * 8, 120)
        self.color = (RED[0], max(RED[1] - hue_shift, 40), max(RED[2] - hue_shift, 40))

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def update(self):
        self.y += self.speed

    def shoot_chance(self, level):
        return random.random() < (0.001 + level * 0.00025)

    def draw(self, screen):
        body = self.rect
        pygame.draw.rect(screen, self.color, body, border_radius=6)

        eye = pygame.Rect(body.centerx - 5, body.y + 6, 10, 8)
        pygame.draw.rect(screen, YELLOW, eye, border_radius=3)

        hp_ratio = self.hp / self.max_hp
        hp_w = max(8, int(self.width * hp_ratio))
        pygame.draw.rect(screen, BLACK, (self.x, self.y - 7, self.width, 4), border_radius=2)
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 7, hp_w, 4), border_radius=2)


class Bullet:
    def __init__(self, x, y, vy, is_player):
        self.x = x
        self.y = y
        self.width = 6
        self.height = 16
        self.vy = vy
        self.is_player = is_player
        self.color = GREEN if is_player else PURPLE

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def update(self):
        self.y += self.vy

    def offscreen(self):
        return self.y < -30 or self.y > HEIGHT + 30

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=3)


class PowerUp:
    TYPES = ["heal", "rapid_fire"]

    def __init__(self):
        self.kind = random.choice(self.TYPES)
        self.size = 22
        self.x = random.randint(20, WIDTH - 20 - self.size)
        self.y = random.randint(-220, -40)
        self.speed = 2.2

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.size, self.size)

    def update(self):
        self.y += self.speed

    def draw(self, screen):
        color = GREEN if self.kind == "heal" else YELLOW
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        icon = "+" if self.kind == "heal" else "R"
        font = pygame.font.SysFont("arial", 18, bold=True)
        txt = font.render(icon, True, BLACK)
        screen.blit(txt, txt.get_rect(center=self.rect.center))


class StarField:
    def __init__(self, count=90):
        self.stars = []
        for _ in range(count):
            self.stars.append(
                {
                    "x": random.randint(0, WIDTH),
                    "y": random.randint(0, HEIGHT),
                    "speed": random.uniform(0.6, 2.2),
                    "size": random.randint(1, 3),
                }
            )

    def update(self):
        for star in self.stars:
            star["y"] += star["speed"]
            if star["y"] > HEIGHT:
                star["y"] = -2
                star["x"] = random.randint(0, WIDTH)

    def draw(self, screen):
        for star in self.stars:
            gray = 150 + star["size"] * 25
            pygame.draw.circle(screen, (gray, gray, gray), (int(star["x"]), int(star["y"])), star["size"])


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font_small = pygame.font.SysFont("arial", 24)
        self.font_main = pygame.font.SysFont("arial", 42, bold=True)
        self.font_big = pygame.font.SysFont("arial", 56, bold=True)

        self.starfield = StarField()
        self.state = "menu"

        self.reset()

    def reset(self):
        self.player = Player()
        self.enemies = []
        self.player_bullets = []
        self.enemy_bullets = []
        self.powerups = []

        self.score = 0
        self.level = 1
        self.kills = 0
        self.level_kills_target = 14

        self.rapid_fire_end = 0
        self.spawn_timer = 0
        self.powerup_timer = 0

    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            now = pygame.time.get_ticks()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if self.state == "menu":
                        if event.key == pygame.K_RETURN:
                            self.state = "playing"
                            self.reset()
                    elif self.state in {"game_over", "win"}:
                        if event.key == pygame.K_RETURN:
                            self.state = "menu"
                    elif self.state == "playing":
                        if event.key == pygame.K_p:
                            self.state = "paused"
                    elif self.state == "paused":
                        if event.key == pygame.K_p:
                            self.state = "playing"

            keys = pygame.key.get_pressed()

            self.starfield.update()

            if self.state == "playing":
                self.update_game(keys, now, dt)

            self.draw(now)

    def update_game(self, keys, now, dt):
        self.player.move(keys)

        if now < self.rapid_fire_end:
            self.player.shoot_cooldown = 110
        else:
            self.player.shoot_cooldown = 220

        if keys[pygame.K_SPACE] and self.player.can_shoot(now):
            self.player_bullets.append(self.player.shoot(now))

        self.spawn_timer += dt
        spawn_interval = max(280, 700 - self.level * 50)
        if self.spawn_timer >= spawn_interval:
            self.spawn_timer = 0
            self.enemies.append(Enemy(self.level))

        self.powerup_timer += dt
        if self.powerup_timer >= 10500:
            self.powerup_timer = 0
            self.powerups.append(PowerUp())

        for enemy in self.enemies:
            enemy.update()
            if enemy.shoot_chance(self.level):
                ex = enemy.x + enemy.width // 2 - 3
                ey = enemy.y + enemy.height + 6
                self.enemy_bullets.append(Bullet(ex, ey, 5 + self.level * 0.25, is_player=False))

        for bullet in self.player_bullets:
            bullet.update()
        for bullet in self.enemy_bullets:
            bullet.update()
        for p in self.powerups:
            p.update()

        self.check_collisions(now)

        self.enemies = [e for e in self.enemies if e.y < HEIGHT + 30 and e.hp > 0]
        self.player_bullets = [b for b in self.player_bullets if not b.offscreen()]
        self.enemy_bullets = [b for b in self.enemy_bullets if not b.offscreen()]
        self.powerups = [p for p in self.powerups if p.y < HEIGHT + 40]

        if self.kills >= self.level_kills_target:
            self.level += 1
            self.kills = 0
            self.level_kills_target += 6
            self.score += 60

        if self.level >= 6:
            self.state = "win"

        if self.player.hp <= 0:
            self.state = "game_over"

    def check_collisions(self, now):
        player_rect = self.player.rect

        for bullet in self.player_bullets:
            for enemy in self.enemies:
                if bullet.rect.colliderect(enemy.rect):
                    enemy.hp -= 1
                    bullet.y = -100
                    if enemy.hp <= 0:
                        self.kills += 1
                        self.score += enemy.score_value
                    break

        for enemy in self.enemies:
            if enemy.rect.colliderect(player_rect):
                enemy.hp = 0
                self.player.hp -= 1

        for bullet in self.enemy_bullets:
            if bullet.rect.colliderect(player_rect):
                bullet.y = HEIGHT + 200
                self.player.hp -= 1

        for p in self.powerups:
            if p.rect.colliderect(player_rect):
                if p.kind == "heal":
                    self.player.hp = min(self.player.max_hp, self.player.hp + 1)
                elif p.kind == "rapid_fire":
                    self.rapid_fire_end = now + 6500
                p.y = HEIGHT + 100
                self.score += 10

    def draw_hud(self, now):
        hp_text = self.font_small.render(f"HP: {self.player.hp}/{self.player.max_hp}", True, WHITE)
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        level_text = self.font_small.render(f"Level: {self.level}", True, WHITE)
        target_text = self.font_small.render(
            f"Kills: {self.kills}/{self.level_kills_target}", True, WHITE
        )

        self.screen.blit(hp_text, (18, 12))
        self.screen.blit(score_text, (18, 40))
        self.screen.blit(level_text, (18, 68))
        self.screen.blit(target_text, (18, 96))

        if now < self.rapid_fire_end:
            left_sec = math.ceil((self.rapid_fire_end - now) / 1000)
            buff = self.font_small.render(f"Rapid fire: {left_sec}s", True, YELLOW)
            self.screen.blit(buff, (WIDTH - 220, 14))

        pause_tip = self.font_small.render("P - pause", True, (180, 180, 180))
        self.screen.blit(pause_tip, (WIDTH - 130, HEIGHT - 34))

    def draw_center(self, lines):
        y = HEIGHT // 2 - 120
        for text, font, color in lines:
            surf = font.render(text, True, color)
            rect = surf.get_rect(center=(WIDTH // 2, y))
            self.screen.blit(surf, rect)
            y += 62

    def draw(self, now):
        self.screen.fill((10, 12, 20))
        self.starfield.draw(self.screen)

        if self.state in {"playing", "paused"}:
            for p in self.powerups:
                p.draw(self.screen)
            for bullet in self.player_bullets:
                bullet.draw(self.screen)
            for bullet in self.enemy_bullets:
                bullet.draw(self.screen)
            for enemy in self.enemies:
                enemy.draw(self.screen)
            self.player.draw(self.screen)
            self.draw_hud(now)

            if self.state == "paused":
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 130))
                self.screen.blit(overlay, (0, 0))
                self.draw_center(
                    [
                        ("PAUSE", self.font_big, WHITE),
                        ("Press P to continue", self.font_main, (220, 220, 220)),
                    ]
                )

        elif self.state == "menu":
            self.draw_center(
                [
                    ("STAR DEFENDER", self.font_big, WHITE),
                    ("Move: WASD / arrows", self.font_main, (210, 210, 210)),
                    ("Shoot: SPACE", self.font_main, (210, 210, 210)),
                    ("Press ENTER to start", self.font_main, YELLOW),
                ]
            )

        elif self.state == "game_over":
            self.draw_center(
                [
                    ("GAME OVER", self.font_big, RED),
                    (f"Score: {self.score}", self.font_main, WHITE),
                    ("Press ENTER for menu", self.font_main, YELLOW),
                ]
            )

        elif self.state == "win":
            self.draw_center(
                [
                    ("YOU WIN", self.font_big, GREEN),
                    (f"Final score: {self.score}", self.font_main, WHITE),
                    ("Press ENTER for menu", self.font_main, YELLOW),
                ]
            )

        pygame.display.flip()


if __name__ == "__main__":
    Game().run()
