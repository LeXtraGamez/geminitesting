import pygame
import sys
from settings import *
from player import Player
from level import Level
from levels import levels_data
from audio import AudioManager

class Game:
    def __init__(self):
        pygame.init()
        self.audio = AudioManager()
        # Borderless 1920x1080
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
        pygame.display.set_caption("Rage Game")
        self.clock = pygame.time.Clock()

        self.death_count = 0
        self.current_level_idx = 0

        self.levels_data = levels_data

        self.load_level(self.current_level_idx)
        self.font = pygame.font.SysFont('Arial', 30)

    def load_level(self, idx):
        if idx < len(self.levels_data):
            self.level = Level(self.levels_data[idx], self.screen)
            self.player = Player(self.level.player_spawn[0], self.level.player_spawn[1])
            self.player_sprite = pygame.sprite.GroupSingle(self.player)
        else:
            # Game won
            print("You won!")
            pygame.quit()
            sys.exit()

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()

            self.screen.fill(BLACK)

            self.level.run(self.player)
            self.player_sprite.update()
            self.player_sprite.draw(self.screen)

            if self.level.check_death(self.player):
                self.audio.play_death()
                self.death_count += 1
                self.load_level(self.current_level_idx)

            if self.level.check_goal(self.player):
                self.audio.play_goal()
                self.current_level_idx += 1
                self.load_level(self.current_level_idx)

            # Play jump sound
            if self.player.jumped:
                 self.audio.play_jump()
                 self.player.jumped = False

            # Draw UI
            death_text = self.font.render(f"Deaths: {self.death_count}", True, WHITE)
            level_text = self.font.render(f"Level: {self.current_level_idx + 1}", True, WHITE)
            quit_text = self.font.render("ESC to Quit", True, WHITE)
            self.screen.blit(death_text, (20, 20))
            self.screen.blit(level_text, (20, 60))
            self.screen.blit(quit_text, (WIDTH - 200, 20))

            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()
