import os
import math
import pygame
from settings import *
import draw

VIDEO_EXT = (".mp4", ".avi", ".mov", ".mkv", ".webm")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif")
AUDIO_EXT = (".mp3", ".ogg", ".wav", ".flac")
FADE = 0.6

state = {"kind": "none", "time": 0.0, "length": 0.0, "done": True,
         "images": [], "cap": None, "cv2": None, "fps": 30, "frame_no": 0, "frame": None,
         "black": None}


def scan_files(folder):
    result = {"video": None, "images": [], "music": None}
    if os.path.isdir(folder) == False:
        return result
    for name in sorted(os.listdir(folder)):
        low = name.lower()
        path = os.path.join(folder, name)
        if low.endswith(VIDEO_EXT):
            if result["video"] is None:
                result["video"] = path
        elif low.endswith(IMAGE_EXT):
            result["images"].append(path)
        elif low.endswith(AUDIO_EXT):
            if result["music"] is None:
                result["music"] = path
    return result


def fit_size(w, h):
    scale = min(WIDTH / w, HEIGHT / h)
    return int(w * scale), int(h * scale)


def load_images(paths):
    images = []
    for path in paths:
        try:
            img = pygame.image.load(path).convert()
            w, h = fit_size(img.get_width(), img.get_height())
            images.append(pygame.transform.smoothscale(img, (w, h)))
        except Exception:
            print("Не удалось загрузить картинку:", path)
    return images


def open_video(path):
    try:
        import cv2
    except ImportError:
        print("Для видео-заставки установи opencv: pip install opencv-python")
        return False
    cap = cv2.VideoCapture(path)
    if cap.isOpened() == False:
        print("Не удалось открыть видео:", path)
        return False
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0 or fps > 120:
        fps = 30
    state["cv2"] = cv2
    state["cap"] = cap
    state["fps"] = fps
    state["frame_no"] = 0
    state["frame"] = None
    return True


def start_music(path):
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(INTRO_VOLUME)
        pygame.mixer.music.play()
    except Exception:
        print("Не удалось включить музыку заставки:", path)

def start():
    if SHOW_INTRO == False:
        game["mode"] = "menu"
        return

    files = scan_files(INTRO_DIR)
    kind = "none"
    length = 0.0

    if files["video"] is not None:
        if open_video(files["video"]):
            kind = "video"
    if kind == "none" and len(files["images"]) > 0:
        images = load_images(files["images"])
        if len(images) > 0:
            state["images"] = images
            kind = "images"
            length = len(images) * INTRO_IMAGE_TIME

    if kind == "none":
        game["mode"] = "menu"
        return

    state["black"] = pygame.Surface((WIDTH, HEIGHT))
    state["black"].fill((0, 0, 0))
    state["kind"] = kind
    state["length"] = length
    state["time"] = 0.0
    state["done"] = False

    if files["music"] is not None:
        start_music(files["music"])
    game["mode"] = "intro"


def finish():
    if state["done"]:
        return
    state["done"] = True
    if state["cap"] is not None:
        state["cap"].release()
        state["cap"] = None
    try:
        pygame.mixer.music.fadeout(600)
    except Exception:
        pass
    game["mode"] = "menu"


def skip():
    finish()


def update_video():
    target = int(state["time"] * state["fps"])
    img = None
    while state["frame_no"] <= target:
        ok, frame = state["cap"].read()
        if ok == False:
            finish()
            return
        state["frame_no"] = state["frame_no"] + 1
        img = frame
    if img is not None:
        cv2 = state["cv2"]
        w, h = fit_size(img.shape[1], img.shape[0])
        small = cv2.resize(img, (w, h))
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        state["frame"] = pygame.image.frombuffer(rgb.tobytes(), (w, h), "RGB")


def update(dt):
    if state["done"]:
        return
    state["time"] = state["time"] + dt
    if state["kind"] == "video":
        update_video()
    elif state["time"] >= state["length"]:
        finish()


def draw_faded_text(screen, text, font, color, x, y, alpha):
    image = font.render(text, True, color)
    image.set_alpha(max(0, min(255, int(alpha))))
    rect = image.get_rect()
    rect.center = (x, y)
    screen.blit(image, rect)


def render_images(screen, t):
    index = int(t // INTRO_IMAGE_TIME)
    if index >= len(state["images"]):
        return
    local = t - index * INTRO_IMAGE_TIME
    alpha = 1.0
    if local < FADE:
        alpha = local / FADE
    elif local > INTRO_IMAGE_TIME - FADE:
        alpha = (INTRO_IMAGE_TIME - local) / FADE
    img = state["images"][index]
    img.set_alpha(int(255 * max(0, min(1, alpha))))
    rect = img.get_rect()
    rect.center = (WIDTH // 2, HEIGHT // 2)
    screen.blit(img, rect)


def render_video(screen):
    if state["frame"] is not None:
        rect = state["frame"].get_rect()
        rect.center = (WIDTH // 2, HEIGHT // 2)
        screen.blit(state["frame"], rect)


def render(screen):
    t = state["time"]
    screen.fill((0, 0, 0))
    if state["done"]:
        return

    if state["kind"] == "video":
        render_video(screen)
    elif state["kind"] == "images":
        render_images(screen, t)

    if state["kind"] != "video":
        fade = 0
        if t < FADE:
            fade = 1 - t / FADE
        elif t > state["length"] - FADE:
            fade = (t - (state["length"] - FADE)) / FADE
        if fade > 0:
            state["black"].set_alpha(int(255 * min(1, fade)))
            screen.blit(state["black"], (0, 0))

    if t > 0.8:
        alpha = 120 + 80 * math.sin(t * 4)
        draw_faded_text(screen, "Нажми любую клавишу, чтобы пропустить", draw.font_small, (210, 210, 210),
                        WIDTH // 2, HEIGHT - 24, alpha)