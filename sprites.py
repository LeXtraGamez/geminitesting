import pygame
from settings import *

def create_8bit_surface(size, color, border_color=BLACK, border_width=2):
    surf = pygame.Surface((size, size))
    surf.fill(color)
    pygame.draw.rect(surf, border_color, (0, 0, size, size), border_width)
    # Add some "highlights" for 8-bit look
    pygame.draw.line(surf, WHITE, (border_width, border_width), (size - border_width, border_width), 1)
    pygame.draw.line(surf, WHITE, (border_width, border_width), (border_width, size - border_width), 1)
    return surf

class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, size, color=WHITE, invisible=False, fake=False):
        super().__init__()
        self.image = create_8bit_surface(size, color)
        if invisible:
            self.image.set_alpha(0)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.invisible = invisible
        self.fake = fake
        self.color = color

    def reveal(self):
        if self.invisible:
            self.image.set_alpha(255)
            self.invisible = False

class Spike(pygame.sprite.Sprite):
    def __init__(self, x, y, size, direction='up', hidden=False):
        super().__init__()
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        # Draw a simple 8-bit style spike
        points = []
        if direction == 'up':
            points = [(size // 2, 0), (0, size), (size, size)]
        elif direction == 'down':
            points = [(0, 0), (size, 0), (size // 2, size)]
        elif direction == 'left':
            points = [(0, size // 2), (size, 0), (size, size)]
        elif direction == 'right':
            points = [(0, 0), (size, size // 2), (0, size)]

        pygame.draw.polygon(self.image, RED, points)
        pygame.draw.polygon(self.image, BLACK, points, 2) # Outline

        if hidden:
            self.image.set_alpha(0)

        self.rect = self.image.get_rect(topleft=(x, y))
        self.hidden = hidden
        self.direction = direction
        self.active = not hidden
        self.moving = None
        self.original_y = y
        self.speed = 10

    def activate(self):
        self.hidden = False
        self.image.set_alpha(255)
        self.active = True

    def update(self):
        if self.moving == 'up' and self.active:
            self.rect.y -= self.speed

class ReverseZone(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        # Checkered pattern for reverse zone
        for i in range(0, w, 10):
            for j in range(0, h, 10):
                if (i + j) % 20 == 0:
                    pygame.draw.rect(self.image, (255, 0, 255, 150), (i, j, 10, 10))
                else:
                    pygame.draw.rect(self.image, (100, 0, 100, 100), (i, j, 10, 10))

        self.rect = self.image.get_rect(topleft=(x, y))

class Goal(pygame.sprite.Sprite):
    def __init__(self, x, y, size):
        super().__init__()
        self.image = create_8bit_surface(size, GREEN)
        # Add a flag or something
        pygame.draw.rect(self.image, YELLOW, (size//4, size//4, size//2, size//2))
        self.rect = self.image.get_rect(topleft=(x, y))
