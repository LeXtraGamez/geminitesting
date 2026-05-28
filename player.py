import pygame
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE - 10, TILE_SIZE - 5))
        self.image.fill(BLUE)
        # Add 8-bit eyes
        pygame.draw.rect(self.image, WHITE, (5, 5, 6, 6))
        pygame.draw.rect(self.image, WHITE, (self.image.get_width() - 11, 5, 6, 6))
        pygame.draw.rect(self.image, BLACK, (7, 7, 2, 2))
        pygame.draw.rect(self.image, BLACK, (self.image.get_width() - 9, 7, 2, 2))

        self.rect = self.image.get_rect(topleft=(x, y))

        # Movement
        self.direction = pygame.math.Vector2(0, 0)
        self.speed = PLAYER_SPEED
        self.gravity = GRAVITY
        self.jump_speed = JUMP_FORCE

        # Status
        self.on_ground = False
        self.jumped = False
        self.on_left_wall = False
        self.on_right_wall = False
        self.is_wall_sliding = False

        # Troll mechanics
        self.controls_reversed = False

    def get_input(self):
        keys = pygame.key.get_pressed()

        move_left = keys[pygame.K_a] or keys[pygame.K_LEFT]
        move_right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        jump = keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]

        if self.controls_reversed:
            move_left, move_right = move_right, move_left

        if move_right:
            self.direction.x = 1
        elif move_left:
            self.direction.x = -1
        else:
            self.direction.x = 0

        if jump and self.on_ground:
            self.jump()
            self.jumped = True
        elif jump and self.is_wall_sliding:
            self.wall_jump()
            self.jumped = True

    def apply_gravity(self):
        if self.is_wall_sliding and self.direction.y > 0:
            self.direction.y += self.gravity * 0.5
            if self.direction.y > WALL_SLIDE_SPEED:
                self.direction.y = WALL_SLIDE_SPEED
        else:
            self.direction.y += self.gravity
        self.rect.y += self.direction.y

    def jump(self):
        self.direction.y = self.jump_speed

    def wall_jump(self):
        if self.on_left_wall:
            self.direction.y = WALL_JUMP_Y
            self.direction.x = WALL_JUMP_X
            # We might need a small lock on input here, but let's keep it simple first
        elif self.on_right_wall:
            self.direction.y = WALL_JUMP_Y
            self.direction.x = -WALL_JUMP_X

    def update(self):
        self.get_input()
