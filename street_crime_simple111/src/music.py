import os
import random
import pygame
from settings import *
import sound

MUSIC_EXT = (".mp3", ".ogg", ".wav", ".flac")
FADE_TIME = 0.8  
state = {"current": "none", "fading": False, "volume": 1.0, "base": 0.5,
         "playlist": [], "index": 0, "applied": -1}


def find_tracks(prefix):
    tracks = []
    if os.path.isdir(MUSIC_DIR) == False:
        return tracks
    for filename in sorted(os.listdir(MUSIC_DIR)):
        base, ext = os.path.splitext(filename)
        if ext.lower() in MUSIC_EXT and base.lower().startswith(prefix):
            tracks.append(os.path.join(MUSIC_DIR, filename))
    return tracks


def play_file(path, loops):
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(0 if sound.muted else state["volume"])
        pygame.mixer.music.play(loops)
        state["applied"] = -1
        return True
    except Exception:
        print("Не удалось включить музыку:", path)
        return False


def play_intro(path, volume):
    state["base"] = volume
    state["volume"] = volume
    state["fading"] = False
    if play_file(path, 0):
        state["current"] = "intro"


def start_menu():
    state["current"] = "menu"
    state["fading"] = False
    state["base"] = MENU_MUSIC_VOLUME
    state["volume"] = MENU_MUSIC_VOLUME
    tracks = find_tracks("menu")
    if len(tracks) == 0 or MENU_MUSIC_VOLUME <= 0:
        state["playlist"] = []
        return
    random.shuffle(tracks)
    state["playlist"] = tracks
    state["index"] = 0
    if len(tracks) == 1:
        play_file(tracks[0], -1)
    else:
        play_file(tracks[0], 0)


def next_track():
    state["index"] = (state["index"] + 1) % len(state["playlist"])
    play_file(state["playlist"][state["index"]], 0)


def fade_out():
    if state["current"] != "none":
        state["fading"] = True


def stop():
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    state["current"] = "none"
    state["fading"] = False
    state["playlist"] = []


def apply_volume():
    target = state["volume"]
    if sound.muted:
        target = 0
    if target != state["applied"]:
        try:
            pygame.mixer.music.set_volume(max(0, target))
        except Exception:
            pass
        state["applied"] = target


def update(dt):
    mode = game["mode"]

    if state["fading"]:
        state["volume"] = state["volume"] - state["base"] * dt / FADE_TIME
        if state["volume"] <= 0:
            stop()

    if state["fading"] == False:
        if mode == "menu" and state["current"] != "menu":
            start_menu()
        elif mode != "menu" and mode != "intro" and state["current"] == "menu":
            fade_out()
        elif mode == "menu" and len(state["playlist"]) > 1:
            try:
                if pygame.mixer.music.get_busy() == False:
                    next_track()
            except Exception:
                pass
    apply_volume()
