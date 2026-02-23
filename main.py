import sys

import pygame

from snake_logic import SnakeGame


WIDTH, HEIGHT = 720, 720
FPS = 60
TITLE = "Snake"

WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
GREEN = (80, 220, 140)
YELLOW = (255, 215, 100)
RED = (225, 80, 80)


class SnakeApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()

        self.font_small = pygame.font.SysFont("arial", 20)
        self.font_main = pygame.font.SysFont("arial", 36, bold=True)
        self.font_big = pygame.font.SysFont("arial", 54, bold=True)

        self.state = "menu"
        self.paused = False
        self.last_tick = 0
        self.tick_ms = 140

        self.game = SnakeGame(grid_w=20, grid_h=20)

        self.grid_size = 24
        self.grid_pad = 18

    def run(self):
        while True:
            now = pygame.time.get_ticks()
            dt = self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if self.state == "menu":
                        if event.key == pygame.K_RETURN:
                            self.state = "playing"
                            self.game.reset()
                            self.last_tick = now
                    elif self.state == "game_over":
                        if event.key == pygame.K_RETURN:
                            self.state = "menu"
                    elif self.state == "playing":
                        if event.key == pygame.K_p:
                            self.paused = not self.paused
                        elif event.key == pygame.K_r:
                            self.game.reset()
                            self.last_tick = now
                            self.paused = False
                        else:
                            self.handle_direction_keys(event.key)

                if event.type == pygame.MOUSEBUTTONDOWN and self.state == "playing":
                    self.handle_touch_controls(event.pos)

            if self.state == "playing" and not self.paused:
                if now - self.last_tick >= self.tick_ms:
                    self.game.step()
                    self.last_tick = now
                    if not self.game.alive:
                        self.state = "game_over"

            self.draw(now)

    def handle_direction_keys(self, key):
        if key in (pygame.K_LEFT, pygame.K_a):
            self.game.set_direction((-1, 0))
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.game.set_direction((1, 0))
        elif key in (pygame.K_UP, pygame.K_w):
            self.game.set_direction((0, -1))
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.game.set_direction((0, 1))

    def handle_touch_controls(self, pos):
        x, y = pos
        btn = self._touch_buttons()
        for direction, rect in btn.items():
            if rect.collidepoint(x, y):
                self.game.set_direction(direction)
                return

    def _touch_buttons(self):
        size = 48
        gap = 10
        base_x = WIDTH - (size * 2 + gap) - 18
        base_y = HEIGHT - (size * 2 + gap) - 18
        return {
            (-1, 0): pygame.Rect(base_x, base_y + size + gap, size, size),
            (1, 0): pygame.Rect(base_x + size + gap, base_y + size + gap, size, size),
            (0, -1): pygame.Rect(base_x + size + gap, base_y, size, size),
            (0, 1): pygame.Rect(base_x + size + gap, base_y + size + gap * 2 + size, size, size),
        }

    def draw_grid(self):
        grid_w = self.game.grid_w
        grid_h = self.game.grid_h
        for x in range(grid_w + 1):
            px = self.grid_pad + x * self.grid_size
            pygame.draw.line(self.screen, (35, 35, 35), (px, self.grid_pad), (px, self.grid_pad + grid_h * self.grid_size))
        for y in range(grid_h + 1):
            py = self.grid_pad + y * self.grid_size
            pygame.draw.line(self.screen, (35, 35, 35), (self.grid_pad, py), (self.grid_pad + grid_w * self.grid_size, py))

    def draw_snake(self):
        for idx, (x, y) in enumerate(self.game.snake):
            px = self.grid_pad + x * self.grid_size
            py = self.grid_pad + y * self.grid_size
            color = GREEN if idx == 0 else (60, 180, 120)
            rect = pygame.Rect(px + 2, py + 2, self.grid_size - 4, self.grid_size - 4)
            pygame.draw.rect(self.screen, color, rect, border_radius=6)

    def draw_food(self):
        x, y = self.game.food
        if x < 0:
            return
        px = self.grid_pad + x * self.grid_size
        py = self.grid_pad + y * self.grid_size
        rect = pygame.Rect(px + 4, py + 4, self.grid_size - 8, self.grid_size - 8)
        pygame.draw.rect(self.screen, YELLOW, rect, border_radius=6)

    def draw_hud(self):
        score = self.font_small.render(f"Score: {self.game.score}", True, WHITE)
        self.screen.blit(score, (18, 18))
        tips = self.font_small.render("Arrows/WASD to move | P pause | R restart", True, (170, 170, 170))
        self.screen.blit(tips, (18, HEIGHT - 32))

    def draw_center(self, lines):
        y = HEIGHT // 2 - 120
        for text, font, color in lines:
            surf = font.render(text, True, color)
            rect = surf.get_rect(center=(WIDTH // 2, y))
            self.screen.blit(surf, rect)
            y += 60

    def draw_touch_controls(self):
        btn = self._touch_buttons()
        for rect in btn.values():
            pygame.draw.rect(self.screen, (30, 30, 30), rect, border_radius=8)
            pygame.draw.rect(self.screen, (70, 70, 70), rect, width=2, border_radius=8)

        arrow = self.font_main.render("^", True, (200, 200, 200))
        rect = arrow.get_rect(center=btn[(0, -1)].center)
        self.screen.blit(arrow, rect)

        arrow = self.font_main.render("v", True, (200, 200, 200))
        rect = arrow.get_rect(center=btn[(0, 1)].center)
        self.screen.blit(arrow, rect)

        arrow = self.font_main.render("<", True, (200, 200, 200))
        rect = arrow.get_rect(center=btn[(-1, 0)].center)
        self.screen.blit(arrow, rect)

        arrow = self.font_main.render(">", True, (200, 200, 200))
        rect = arrow.get_rect(center=btn[(1, 0)].center)
        self.screen.blit(arrow, rect)

    def draw(self, now):
        self.screen.fill((12, 14, 20))
        board_rect = pygame.Rect(self.grid_pad, self.grid_pad, self.game.grid_w * self.grid_size, self.game.grid_h * self.grid_size)
        pygame.draw.rect(self.screen, (18, 20, 28), board_rect, border_radius=8)

        self.draw_grid()
        self.draw_food()
        self.draw_snake()
        self.draw_hud()
        self.draw_touch_controls()

        if self.state == "menu":
            self.draw_center(
                [
                    ("SNAKE", self.font_big, WHITE),
                    ("Eat the food, avoid walls and yourself", self.font_main, (210, 210, 210)),
                    ("Press ENTER to start", self.font_main, YELLOW),
                ]
            )

        if self.state == "game_over":
            self.draw_center(
                [
                    ("GAME OVER", self.font_big, RED),
                    (f"Score: {self.game.score}", self.font_main, WHITE),
                    ("Press ENTER for menu", self.font_main, YELLOW),
                ]
            )

        if self.state == "playing" and self.paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            self.screen.blit(overlay, (0, 0))
            self.draw_center(
                [
                    ("PAUSED", self.font_big, WHITE),
                    ("Press P to continue", self.font_main, (210, 210, 210)),
                ]
            )

        pygame.display.flip()


if __name__ == "__main__":
    SnakeApp().run()
