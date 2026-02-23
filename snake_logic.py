import random
from dataclasses import dataclass
from typing import List, Optional, Tuple


Point = Tuple[int, int]


@dataclass
class SnakeState:
    grid_w: int
    grid_h: int
    snake: List[Point]
    direction: Point
    food: Point
    score: int
    alive: bool


class SnakeGame:
    def __init__(self, grid_w: int = 20, grid_h: int = 20, seed: Optional[int] = None):
        self.grid_w = grid_w
        self.grid_h = grid_h
        self._rng = random.Random(seed)
        self.reset()

    def reset(self):
        cx = self.grid_w // 2
        cy = self.grid_h // 2
        self.snake = [(cx + 1, cy), (cx, cy), (cx - 1, cy)]
        self.direction = (1, 0)
        self._pending_direction: Optional[Point] = None
        self.score = 0
        self.alive = True
        self.food = self._spawn_food()

    def set_direction(self, direction: Point):
        if not self.alive:
            return
        if direction == self._opposite(self.direction):
            return
        self._pending_direction = direction

    def step(self):
        if not self.alive:
            return

        if self._pending_direction is not None:
            self.direction = self._pending_direction
            self._pending_direction = None

        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        if self._hits_wall(new_head) or self._hits_self(new_head):
            self.alive = False
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.food = self._spawn_food()
        else:
            self.snake.pop()

    def get_state(self) -> SnakeState:
        return SnakeState(
            grid_w=self.grid_w,
            grid_h=self.grid_h,
            snake=list(self.snake),
            direction=self.direction,
            food=self.food,
            score=self.score,
            alive=self.alive,
        )

    def _spawn_food(self) -> Point:
        empty = [
            (x, y)
            for x in range(self.grid_w)
            for y in range(self.grid_h)
            if (x, y) not in self.snake
        ]
        if not empty:
            return (-1, -1)
        return self._rng.choice(empty)

    def _hits_wall(self, point: Point) -> bool:
        x, y = point
        return x < 0 or y < 0 or x >= self.grid_w or y >= self.grid_h

    def _hits_self(self, point: Point) -> bool:
        return point in self.snake

    @staticmethod
    def _opposite(direction: Point) -> Point:
        dx, dy = direction
        return (-dx, -dy)
