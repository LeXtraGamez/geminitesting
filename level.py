import pygame
from settings import *
from sprites import Tile, Spike, Goal, ReverseZone

class Level:
    def __init__(self, level_data, surface):
        self.display_surface = surface
        self.level_data = level_data
        self.setup_level(level_data)
        self.world_shift = 0

    def setup_level(self, layout):
        self.tiles = pygame.sprite.Group()
        self.spikes = pygame.sprite.Group()
        self.goals = pygame.sprite.Group()
        self.reverse_zones = pygame.sprite.Group()
        self.player_spawn = (TILE_SIZE, TILE_SIZE)

        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE

                if cell == 'X':
                    tile = Tile(x, y, TILE_SIZE)
                    self.tiles.add(tile)
                elif cell == 'I':
                    tile = Tile(x, y, TILE_SIZE, invisible=True)
                    self.tiles.add(tile)
                elif cell == 'F':
                    tile = Tile(x, y, TILE_SIZE, color=WHITE, fake=True)
                    self.tiles.add(tile)
                elif cell == 'P':
                    self.player_spawn = (x, y)
                elif cell == 'S':
                    spike = Spike(x, y, TILE_SIZE)
                    self.spikes.add(spike)
                elif cell == 'H': # Hidden Spike
                    spike = Spike(x, y, TILE_SIZE, hidden=True)
                    self.spikes.add(spike)
                elif cell == 'U': # Upward moving spike
                    spike = Spike(x, y, TILE_SIZE, direction='up')
                    spike.moving = 'up'
                    self.spikes.add(spike)
                elif cell == 'G':
                    goal = Goal(x, y, TILE_SIZE)
                    self.goals.add(goal)
                elif cell == 'R':
                    zone = ReverseZone(x, y, TILE_SIZE, TILE_SIZE)
                    self.reverse_zones.add(zone)

    def horizontal_movement_collision(self, player):
        player.rect.x += player.direction.x * player.speed

        for sprite in self.tiles.sprites():
            if sprite.rect.colliderect(player.rect):
                if not sprite.fake:
                    if player.direction.x < 0:
                        player.rect.left = sprite.rect.right
                        player.on_left_wall = True
                    elif player.direction.x > 0:
                        player.rect.right = sprite.rect.left
                        player.on_right_wall = True

                    if sprite.invisible:
                        sprite.image.set_alpha(255)
                        sprite.invisible = False

    def vertical_movement_collision(self, player):
        player.apply_gravity()

        for sprite in self.tiles.sprites():
            if sprite.rect.colliderect(player.rect):
                if not sprite.fake:
                    if player.direction.y > 0:
                        player.rect.bottom = sprite.rect.top
                        player.direction.y = 0
                        player.on_ground = True
                    elif player.direction.y < 0:
                        player.rect.top = sprite.rect.bottom
                        player.direction.y = 0

                    if sprite.invisible:
                        sprite.image.set_alpha(255)
                        sprite.invisible = False

        if player.on_ground and player.direction.y < 0 or player.direction.y > 1:
            player.on_ground = False

    def check_death(self, player):
        # Collision with spikes
        for spike in self.spikes.sprites():
            if spike.rect.colliderect(player.rect):
                if not spike.hidden:
                    return True

        # Proximity activation for hidden spikes and moving spikes
        for spike in self.spikes.sprites():
            dist = pygame.math.Vector2(player.rect.center).distance_to(pygame.math.Vector2(spike.rect.center))
            if spike.hidden and dist < TILE_SIZE * 2.5:
                spike.activate()

            if hasattr(spike, 'moving') and spike.moving == 'up' and not spike.active:
                 if abs(player.rect.centerx - spike.rect.centerx) < TILE_SIZE * 2 and player.rect.bottom > spike.rect.top - TILE_SIZE * 4:
                     spike.active = True

        # Fall off screen
        if player.rect.top > HEIGHT:
            return True

        return False

    def check_goal(self, player):
        for goal in self.goals.sprites():
            if goal.rect.colliderect(player.rect):
                return True
        return False

    def check_reverse_zones(self, player):
        player.controls_reversed = False
        for zone in self.reverse_zones.sprites():
            if zone.rect.colliderect(player.rect):
                player.controls_reversed = True
                break

    def scroll_x(self, player):
        player_x = player.rect.centerx
        direction_x = player.direction.x

        if player_x < WIDTH / 4 and direction_x < 0:
            self.world_shift = PLAYER_SPEED
            player.speed = 0
        elif player_x > WIDTH - (WIDTH / 4) and direction_x > 0:
            self.world_shift = -PLAYER_SPEED
            player.speed = 0
        else:
            self.world_shift = 0
            player.speed = PLAYER_SPEED

    def run(self, player):
        # Camera scroll
        self.scroll_x(player)

        # Shift sprites
        self.tiles.update() # Not strictly needed unless tiles move, but for consistency
        for sprite in self.tiles.sprites() + self.spikes.sprites() + self.goals.sprites() + self.reverse_zones.sprites():
            sprite.rect.x += self.world_shift

        # Reverse zones
        self.check_reverse_zones(player)

        # Update spikes
        self.spikes.update()

        # Tiles
        self.tiles.draw(self.display_surface)

        # Spikes
        self.spikes.draw(self.display_surface)

        # Goals
        self.goals.draw(self.display_surface)

        # Reverse zones
        self.reverse_zones.draw(self.display_surface)

        # Movement and collisions
        player.on_left_wall = False
        player.on_right_wall = False
        self.horizontal_movement_collision(player)

        self.vertical_movement_collision(player)

        player.is_wall_sliding = False
        if (player.on_left_wall or player.on_right_wall) and not player.on_ground:
            player.is_wall_sliding = True

        # Check death/goal in main loop
