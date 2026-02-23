import unittest

from snake_logic import SnakeGame


class SnakeLogicTests(unittest.TestCase):
    def test_move_forward(self):
        game = SnakeGame(grid_w=10, grid_h=10, seed=1)
        head_before = game.snake[0]
        game.step()
        head_after = game.snake[0]
        self.assertEqual(head_after, (head_before[0] + 1, head_before[1]))

    def test_growth_on_food(self):
        game = SnakeGame(grid_w=6, grid_h=6, seed=1)
        head_x, head_y = game.snake[0]
        game.food = (head_x + 1, head_y)
        length_before = len(game.snake)
        game.step()
        self.assertEqual(len(game.snake), length_before + 1)
        self.assertEqual(game.score, 1)

    def test_wall_collision(self):
        game = SnakeGame(grid_w=4, grid_h=4, seed=1)
        game.snake = [(3, 1), (2, 1), (1, 1)]
        game.direction = (1, 0)
        game.step()
        self.assertFalse(game.alive)

    def test_self_collision(self):
        game = SnakeGame(grid_w=5, grid_h=5, seed=1)
        game.snake = [(2, 2), (2, 3), (1, 3), (1, 2), (1, 1), (2, 1)]
        game.direction = (1, 0)
        game.step()
        self.assertFalse(game.alive)

    def test_food_not_on_snake(self):
        game = SnakeGame(grid_w=3, grid_h=3, seed=2)
        game.snake = [(0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1), (0, 2), (1, 2)]
        game.food = game._spawn_food()
        self.assertNotIn(game.food, game.snake)


if __name__ == "__main__":
    unittest.main()
