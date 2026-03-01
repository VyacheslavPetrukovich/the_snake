"""Игра «Змейка» на pygame.
Реализована логика движения, роста и столкновения змейки.
"""

from random import choice

import pygame as pg  # type: ignore

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
ALL_CELLS = set(
    (x * GRID_SIZE, y * GRID_SIZE)
    for x in range(GRID_WIDTH)
    for y in range(GRID_HEIGHT)
)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 20)
BORDER_COLOR = (0, 180, 90)
APPLE_COLOR = (255, 20, 100)
SNAKE_COLOR = (0, 255, 120)
STONE_COLOR = (120, 120, 140)
SPEED = 20

pg.init()
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов."""

    def __init__(self, color=None, position=None):
        self.body_color = color
        self.position = position

    def draw(self):
        """Метод заглушка"""
        raise NotImplementedError(
            'Метод должен быть реализован в класса-наследниках.'
        )


class Stone(GameObject):
    """Класс, представляющий камень."""

    def __init__(self, color=STONE_COLOR, occupied_positions=None):
        super().__init__(color=color)
        if occupied_positions is None:
            occupied_positions = []
        self.randomize_position(occupied_positions)

    def draw(self):
        """Отрисовки Яблока/Камня на поле."""
        rect = pg.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)

    def randomize_position(self, occupied_positions):
        """Выбирает случайную позицию, не занятую иными объектами."""
        occupied = set(occupied_positions)
        free_cells = ALL_CELLS - occupied

        if not free_cells:
            raise ValueError("Нет свободных ячеек на поле!")
        else:
            self.position = choice(tuple(free_cells))


class Apple(Stone):
    """Класс, представляющий яблоко."""

    def __init__(self, color=APPLE_COLOR, occupied_positions=None):
        super().__init__(color=color, occupied_positions=occupied_positions)


class Snake(GameObject):
    """Класс, представляющий змейку."""

    def __init__(self, color=SNAKE_COLOR, position=SCREEN_CENTER):
        super().__init__(color=color, position=position)
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def grow(self, flag):
        """Изменяет длину змейки в зависимости от условий."""
        if flag and self.last is not None:
            self.positions.append(self.last)
            self.last = None
        elif not flag and len(self.positions) > 1:
            self.positions.pop()
            self.last = None

    def move(self):
        """Перемещает змейку на одну клетку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        new_x = (head_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        new_position = (new_x, new_y)

        self.positions.insert(0, new_position)
        self.last = self.positions.pop()

    def draw(self):
        """Рисует змейку на поле."""
        for position in self.positions:
            rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, self.body_color, rect)
            pg.draw.rect(screen, BORDER_COLOR, rect, 1)

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def check_self_collision(self):
        """Проверяет столкновение змейки с самой собой."""
        return self.get_head_position() in self.positions[1:]

    def check_stone_collision(self, stone, apple):
        """Обрабатывает столкновение змейки с камнем."""
        if self.get_head_position() == stone.position:
            self.grow(False)
            occupied = self.positions + [apple.position]
            stone.randomize_position(occupied)
            return True
        return False

    def reset(self):
        """Сбрасывает змейку в начальное состояние."""
        self.last = None
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш управления."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Запускает основной игровой цикл."""
    snake = Snake()
    occupied_initial = snake.positions

    apple = Apple(occupied_positions=occupied_initial)
    occupied_after_apple = snake.positions + [apple.position]

    stone = Stone(occupied_positions=occupied_after_apple)

    while True:
        screen.fill(BOARD_BACKGROUND_COLOR)
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.grow(True)
            occupied = snake.positions + [stone.position]
            apple.randomize_position(occupied)

        elif snake.check_stone_collision(stone, apple):
            pass

        elif snake.check_self_collision():
            snake.reset()
            occupied_after_reset = snake.positions
            apple.randomize_position(occupied_after_reset)
            stone.randomize_position(
                occupied_after_reset + [apple.position]
            )

        snake.draw()
        apple.draw()
        stone.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
