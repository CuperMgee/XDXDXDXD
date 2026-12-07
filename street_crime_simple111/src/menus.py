import sys
import pygame
from settings import *
import draw
import logic

buttons = []


def add_button(rect, text, action, value="", active=False):
    mouse = pygame.mouse.get_pos()
    hover = rect.collidepoint(mouse)
    if active:
        color = ORANGE
    elif hover:
        color = (80, 88, 100)
    else:
        color = (60, 66, 76)
    pygame.draw.rect(draw.screen, color, rect, border_radius=5)
    if hover and active == False:
        pygame.draw.rect(draw.screen, ORANGE, rect, 2, border_radius=5)
    if active:
        text_color = (27, 18, 6)
    else:
        text_color = WHITE
    draw.draw_text(text, draw.font_medium, text_color, rect.centerx, rect.centery, "center")
    buttons.append({"rect": rect, "action": action, "value": value})


def click(pos):
    for b in buttons:
        if b["rect"].collidepoint(pos):
            do_action(b["action"], b["value"])
            return True
    return False


def do_action(action, value):
    if action == "level":
        game["level_choice"] = value
    elif action == "new":
        logic.new_game(False)
    elif action == "continue":
        logic.new_game(True)
    elif action == "quit":
        pygame.quit()
        sys.exit()
    elif action == "resume":
        game["mode"] = "play"
    elif action == "save":
        logic.save_game(True)
    elif action == "menu":
        game["mode"] = "menu"
    elif action == "respawn":
        logic.respawn()
    elif action == "buy":
        logic.buy_weapon(value)
    elif action == "ammo":
        logic.buy_ammo(value)
    elif action == "close_shop":
        game["mode"] = "play"


def draw_menu():
    cx = WIDTH // 2
    draw.screen.fill((20, 22, 26))
    draw.draw_text("Grand Theft Auto Nikita", draw.font_title, ORANGE, cx, 165, "center")

    draw.draw_text("Сложность", draw.font_medium, WHITE, cx, 215, "center")
    i = 0
    for key in levels:
        rect = pygame.Rect(cx - 250 + i * 170, 240, 160, 42)
        add_button(rect, levels[key]["name"], "level", key, game["level_choice"] == key)
        i = i + 1

    add_button(pygame.Rect(cx - 170, 320, 340, 48), "Новая игра", "new", "", True)
    if logic.has_save():
        add_button(pygame.Rect(cx - 170, 380, 340, 48), "Продолжить сохранение", "continue")
    add_button(pygame.Rect(cx - 170, 440, 340, 48), "Выход", "quit")

    draw.draw_text("Начал с ножом закончишься с Миниганом.",
                   draw.font_small, (185, 180, 168), cx, 520, "center")
    help_text = "WASD — движение · мышь — прицел, ЛКМ — удар/стрельба · E — машина · F — ограбить · Q — задания · B — магазин · H — лечение · 1–6 — оружие · Esc — пауза · M — звук"
    draw.draw_text(help_text, draw.font_small, (185, 180, 168), cx, HEIGHT - 40, "center")


def draw_box(title, subtitle, count):
    draw.draw_panel(0, 0, WIDTH, HEIGHT, 170)
    cx = WIDTH // 2
    height = 120 + 62 * count
    pygame.draw.rect(draw.screen, (31, 34, 40), (cx - 200, 200, 400, height), border_radius=6)
    pygame.draw.rect(draw.screen, ORANGE, (cx - 200, 200, 400, height), 2, border_radius=6)
    draw.draw_text(title, draw.font_big, WHITE, cx, 235, "center")
    if subtitle != "":
        draw.draw_text(subtitle, draw.font_small, (185, 180, 168), cx, 265, "center")


def draw_pause():
    draw_box("Пауза", "", 3)
    cx = WIDTH // 2
    add_button(pygame.Rect(cx - 150, 290, 300, 48), "Продолжить", "resume", "", True)
    add_button(pygame.Rect(cx - 150, 352, 300, 48), "Сохранить игру", "save")
    add_button(pygame.Rect(cx - 150, 414, 300, 48), "В главное меню", "menu")


def draw_dead():
    draw_box("Вас убили", "Тебя отвезут в больницу, счёт - 25% денег", 1)
    cx = WIDTH // 2
    add_button(pygame.Rect(cx - 150, 290, 300, 48), "Возродиться", "respawn", "", True)


def draw_shop():
    p = game["player"]
    draw.draw_panel(0, 0, WIDTH, HEIGHT, 170)
    cx = WIDTH // 2
    left = cx - 330
    top = 90
    pygame.draw.rect(draw.screen, (31, 34, 40), (left, top, 660, 520), border_radius=6)
    pygame.draw.rect(draw.screen, ORANGE, (left, top, 660, 520), 2, border_radius=6)
    draw.draw_text("Магазин оружия", draw.font_big, WHITE, cx, top + 32, "center")
    draw.draw_text("Деньги: ₸" + str(p["money"]), draw.font_medium, (124, 252, 124), cx, top + 62, "center")

    y = top + 90
    for key in weapon_order:
        w = weapons[key]
        draw.draw_text(w["name"], draw.font_medium, WHITE, left + 20, y + 2)
        draw.draw_text(w["info"], draw.font_small, (185, 180, 168), left + 20, y + 26)
        if key == "knife":
            draw.draw_text("есть всегда", draw.font_small, (255, 207, 112), left + 440, y + 14)
        elif p["owned"][key]:
            draw.draw_text("Патроны: " + str(p["ammo"][key]), draw.font_small, (255, 207, 112), left + 190, y + 6)
            rect = pygame.Rect(left + 420, y, 220, 44)
            add_button(rect, "+" + str(w["pack"]) + " патр. — ₸" + str(w["pack_price"]), "ammo", key)
        else:
            rect = pygame.Rect(left + 420, y, 220, 44)
            add_button(rect, "Купить — ₸" + str(w["price"]), "buy", key, p["money"] >= w["price"])
        y = y + 56

    add_button(pygame.Rect(cx - 100, top + 440, 200, 44), "Закрыть (Esc)", "close_shop")
    if game["message_timer"] > 0:
        draw.draw_text(game["message"], draw.font_medium, (255, 211, 77), cx, top + 500, "center")
