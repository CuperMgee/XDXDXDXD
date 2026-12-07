import array
import math
import random
import pygame
from settings import *

RATE = 22050
VOLUME = 0.6 
sounds = {}
muted = False


def make_sound(freq, length, volume, slide=0, noise=0.0, shape="decay"):
    count = int(RATE * length)
    data = array.array("h")
    phase = 0.0
    smooth_noise = 0.0
    for i in range(count):
        t = i / count
        phase = phase + (freq + slide * t) / RATE
        tone = math.sin(2 * math.pi * phase) 
        smooth_noise = smooth_noise * 0.9 + random.uniform(-1, 1) * 0.1
        wave = tone * (1 - noise) + smooth_noise * 4 * noise
        if wave > 1:
            wave = 1
        if wave < -1:
            wave = -1
        start = min(1, (i / RATE) / 0.008)
        if shape == "bell":
            fade = math.sin(math.pi * t)
        else:
            fade = (1 - t) ** 2
        data.append(int(32767 * volume * wave * start * fade))
    return pygame.mixer.Sound(buffer=data.tobytes())


def load_sounds():
    try:
        sounds["shoot"] = make_sound(150, 0.12, 0.30, -90, 0.5)
        sounds["shotgun"] = make_sound(100, 0.22, 0.35, -60, 0.7)
        sounds["cop"] = make_sound(130, 0.10, 0.14, -60, 0.5)
        sounds["hit"] = make_sound(220, 0.12, 0.18, -100)
        sounds["hurt"] = make_sound(160, 0.15, 0.25, -80, 0.2)
        sounds["boom"] = make_sound(55, 0.6, 0.40, -20, 0.8)
        sounds["click"] = make_sound(600, 0.04, 0.08)
        sounds["cash"] = make_sound(880, 0.18, 0.16, 440, 0, "bell")
        sounds["crash"] = make_sound(70, 0.2, 0.30, -30, 0.7)
        sounds["siren1"] = make_sound(520, 0.35, 0.04, 0, 0, "bell")
        sounds["siren2"] = make_sound(620, 0.35, 0.04, 0, 0, "bell")
        sounds["engine"] = make_sound(55, 0.3, 0.07, 0, 0.1, "bell")
        sounds["slash"] = make_sound(500, 0.12, 0.10, -300, 0.85, "bell")
        sounds["mini"] = make_sound(140, 0.05, 0.10, -60, 0.5)
        sounds["rocket"] = make_sound(120, 0.35, 0.22, -70, 0.8)
        for name in sounds:
            sounds[name].set_volume(VOLUME)
    except Exception:
        print("Звук не работает")


def play(name):
    if muted == False and name in sounds:
        sounds[name].play()


def toggle_mute():
    global muted
    muted = not muted
