import pygame
import numpy as np
import math

def generate_beep_sound(frequency, duration, volume=0.1):
    pygame.mixer.init()
    sample_rate = 44100
    n_samples = int(sample_rate * duration)

    # Generate sine wave using numpy
    t = np.linspace(0, duration, n_samples, False)
    tone = np.sin(frequency * t * 2 * np.pi)

    # Normalize to 16-bit range
    audio = (tone * (2**15 - 1) * volume).astype(np.int16)

    # Make 2D array for stereo if necessary, but mono should work for basic beeps
    # Pygame often expects (n_samples, n_channels)
    audio = np.repeat(audio[:, np.newaxis], 2, axis=1)

    return pygame.sndarray.make_sound(audio)

class AudioManager:
    def __init__(self):
        try:
            pygame.mixer.init()
            self.jump_sound = generate_beep_sound(440, 0.1) # A4
            self.death_sound = generate_beep_sound(220, 0.3) # A3
            self.goal_sound = generate_beep_sound(880, 0.5) # A5
        except Exception as e:
            # Fallback if audio init fails
            print(f"Audio init failed: {e}")
            self.jump_sound = None
            self.death_sound = None
            self.goal_sound = None

    def play_jump(self):
        if self.jump_sound: self.jump_sound.play()

    def play_death(self):
        if self.death_sound: self.death_sound.play()

    def play_goal(self):
        if self.goal_sound: self.goal_sound.play()
