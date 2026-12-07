import math
import random
import pygame
from settings import *
import world
import logic

screen = None
font_small = None
font_medium = None
font_big = None
font_title = None


def setup():
    global screen, font_small, font_medium, font_big, font_title
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Grand Theft auto Nikita")
    names = "arial,dejavusans,liberationsans"
    font_small = pygame.font.SysFont(names, 14)
    font_medium = pygame.font.SysFont(names, 18, True)
    font_big = pygame.font.SysFont(names, 24, True)
    font_title = pygame.font.SysFont("impact,arialblack,arial", 64)


def draw_text(text, font, color, x, y, align="left"):
    # align: left, center или right
    image = font.render(text, True, color)
    rect = image.get_rect()
    if align == "center":
        rect.center = (x, y)
    elif align == "right":
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(image, rect)


def draw_panel(x, y, w, h, alpha):
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    surface.fill((0, 0, 0, alpha))
    screen.blit(surface, (x, y))


def draw_star(x, y, r, color):
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        if i % 2 == 0:
            size = r
        else:
            size = r * 0.45
        points.append((x + math.cos(angle) * size, y + math.sin(angle) * size))
    pygame.draw.polygon(screen, color, points)


def draw_rotated(x, y, angle, points, color):
    new_points = []
    for px, py in points:
        nx = x + px * math.cos(angle) - py * math.sin(angle)
        ny = y + px * math.sin(angle) + py * math.cos(angle)
        new_points.append((nx, ny))
    pygame.draw.polygon(screen, color, new_points)


def rotate_point(x, y, angle, px, py):
    nx = x + px * math.cos(angle) - py * math.sin(angle)
    ny = y + px * math.sin(angle) + py * math.cos(angle)
    return (nx, ny)


def draw_person(x, y, angle, phase, body, skin, hair, armed, hat=None, light=None, money=False, weapon="pistol"):
    swing = math.sin(phase / 6) * 3.5
    dark = (30, 30, 30)
    pygame.draw.circle(screen, dark, rotate_point(x, y, angle, swing, -4), 3)
    pygame.draw.circle(screen, dark, rotate_point(x, y, angle, -swing, 4), 3)
    draw_rotated(x, y, angle, [(-4, -8), (4, -8), (4, 8), (-4, 8)], body)
    pygame.draw.circle(screen, body, rotate_point(x, y, angle, 0, -8), 4)
    pygame.draw.circle(screen, body, rotate_point(x, y, angle, 0, 8), 4)
    if armed:
        left_hand = rotate_point(x, y, angle, 12, -2.5)
        right_hand = rotate_point(x, y, angle, 12, 2.5)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, -8), left_hand, 4)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, 8), right_hand, 4)
        if weapon == "knife":
            pygame.draw.line(screen, (210, 215, 225), rotate_point(x, y, angle, 10, 0), rotate_point(x, y, angle, 19, 0), 2)
        elif weapon == "minigun":
            pygame.draw.line(screen, dark, rotate_point(x, y, angle, 8, 0), rotate_point(x, y, angle, 28, 0), 6)
        elif weapon == "rpg":
            pygame.draw.line(screen, (80, 90, 60), rotate_point(x, y, angle, -4, 0), rotate_point(x, y, angle, 26, 0), 6)
            pygame.draw.circle(screen, (60, 70, 45), rotate_point(x, y, angle, 27, 0), 4)
        else:
            pygame.draw.line(screen, dark, rotate_point(x, y, angle, 10, 0), rotate_point(x, y, angle, 22, 0), 3)
        pygame.draw.circle(screen, skin, left_hand, 2.5)
        pygame.draw.circle(screen, skin, right_hand, 2.5)
    else:
        left_hand = rotate_point(x, y, angle, -swing, -10)
        right_hand = rotate_point(x, y, angle, swing, 10)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, -8), left_hand, 4)
        pygame.draw.line(screen, body, rotate_point(x, y, angle, 0, 8), right_hand, 4)
        pygame.draw.circle(screen, skin, left_hand, 2.5)
        pygame.draw.circle(screen, skin, right_hand, 2.5)
    if money:
        pygame.draw.circle(screen, (255, 210, 60), rotate_point(x, y, angle, -4, 0), 2)
    pygame.draw.circle(screen, skin, (x, y), 5.5)
    pygame.draw.circle(screen, hair, rotate_point(x, y, angle, -1.5, 0), 4.5)
    if hat is not None:
        pygame.draw.circle(screen, hat, (x, y), 6.5)
        draw_rotated(x, y, angle, [(4, -4), (10, -3), (10, 3), (4, 4)], (15, 20, 50))
    if light is not None:
        pygame.draw.circle(screen, light, rotate_point(x, y, angle, 0, 8), 2.5)


def draw_roads(cam_x, cam_y):
    line_color = (216, 200, 74)
    for i in range(BLOCKS):
        x = i * BLOCK + 45 - cam_x
        if x > -5 and x < WIDTH + 5:
            y0 = int(max(0, cam_y)) // 44 * 44
            while y0 < min(WORLD, cam_y + HEIGHT):
                pygame.draw.line(screen, line_color, (x, y0 - cam_y), (x, y0 + 22 - cam_y), 3)
                y0 = y0 + 44
        y = i * BLOCK + 45 - cam_y
        if y > -5 and y < HEIGHT + 5:
            x0 = int(max(0, cam_x)) // 44 * 44
            while x0 < min(WORLD, cam_x + WIDTH):
                pygame.draw.line(screen, line_color, (x0 - cam_x, y), (x0 + 22 - cam_x, y), 3)
                x0 = x0 + 44


roof_colors = [(150, 70, 55), (110, 80, 60), (90, 100, 125), (140, 120, 80), (120, 60, 70)]


def draw_shadow(x, y, w, h):
    pygame.draw.rect(screen, (44, 46, 52), (x + 8, y + 8, w, h))


def draw_tower(x, y, i, j):
    r, g, b = building_colors[(i * 7 + j * 13) % 6]
    light = (min(255, r + 30), min(255, g + 30), min(255, b + 30))
    dark = (r // 2, g // 2, b // 2)
    draw_shadow(x, y, 190, 190)
    pygame.draw.rect(screen, (r, g, b), (x, y, 190, 190))
    pygame.draw.rect(screen, light, (x, y, 190, 190), 6)
    pygame.draw.rect(screen, dark, (x + 12, y + 12, 166, 166), 2)
    ac_x = x + 30 + (i * 5 % 3) * 30
    pygame.draw.rect(screen, (150, 150, 155), (ac_x, y + 30, 36, 26))
    pygame.draw.rect(screen, (100, 100, 105), (ac_x, y + 30, 36, 26), 2)
    pygame.draw.circle(screen, (90, 90, 95), (x + 140, y + 55), 13)
    pygame.draw.circle(screen, (60, 60, 65), (x + 140, y + 55), 7)
    if (i + j) % 3 == 0:
        pygame.draw.circle(screen, (235, 235, 235), (x + 95, y + 135), 32, 3)
        draw_text("H", font_big, (235, 235, 235), x + 95, y + 135, "center")
    else:
        pygame.draw.rect(screen, dark, (x + 110, y + (j * 7 % 4) * 20 + 85, 34, 40))
        pygame.draw.rect(screen, light, (x + 110, y + (j * 7 % 4) * 20 + 85, 34, 40), 2)


def draw_shop_block(x, y, i, j):
    colors = [(200, 60, 60), (60, 130, 200), (70, 160, 90), (220, 160, 40)]
    names = ["МАГАЗИН", "АПТЕКА", "КАФЕ", "БАНК"]
    sign = colors[(i + j) % 4]
    draw_shadow(x, y, 190, 190)
    pygame.draw.rect(screen, (190, 185, 175), (x, y, 190, 190))
    pygame.draw.rect(screen, (150, 145, 135), (x, y, 190, 190), 6)
    pygame.draw.rect(screen, sign, (x, y + 150, 190, 40))
    for k in range(0, 190, 20):
        pygame.draw.rect(screen, (240, 240, 240), (x + k, y + 150, 10, 40))
    pygame.draw.rect(screen, (120, 120, 125), (x + 30, y + 30, 50, 30))
    pygame.draw.rect(screen, (120, 120, 125), (x + 115, y + 50, 35, 30))
    draw_text(names[(i + j) % 4], font_medium, sign, x + 95, y + 105, "center")


def draw_houses(x, y, i, j):
    rng = random.Random(i * 100 + j)
    pygame.draw.rect(screen, (70, 115, 70), (x - 8, y - 8, 206, 206))
    pygame.draw.rect(screen, (125, 122, 112), (x + 80, y, 30, 190))
    pygame.draw.rect(screen, (125, 122, 112), (x, y + 80, 190, 30))
    for pos in [(0, 0), (110, 0), (0, 110), (110, 110)]:
        hx = x + pos[0]
        hy = y + pos[1]
        c = roof_colors[rng.randint(0, len(roof_colors) - 1)]
        dark = (c[0] * 3 // 4, c[1] * 3 // 4, c[2] * 3 // 4)
        pygame.draw.rect(screen, (45, 80, 45), (hx + 6, hy + 6, 80, 80))
        if rng.random() < 0.5:
            pygame.draw.rect(screen, c, (hx, hy, 40, 80))
            pygame.draw.rect(screen, dark, (hx + 40, hy, 40, 80))
            pygame.draw.line(screen, (225, 215, 200), (hx + 40, hy), (hx + 40, hy + 80), 3)
        else:
            pygame.draw.rect(screen, c, (hx, hy, 80, 40))
            pygame.draw.rect(screen, dark, (hx, hy + 40, 80, 40))
            pygame.draw.line(screen, (225, 215, 200), (hx, hy + 40), (hx + 80, hy + 40), 3)
        pygame.draw.rect(screen, (40, 35, 35), (hx + rng.randint(8, 60), hy + rng.randint(8, 60), 8, 8))


def draw_park(x, y, i, j):
    rng = random.Random(i * 100 + j)
    pygame.draw.rect(screen, (62, 122, 62), (x - 8, y - 8, 206, 206))
    pygame.draw.line(screen, (190, 175, 140), (x, y), (x + 190, y + 190), 14)
    pygame.draw.line(screen, (190, 175, 140), (x + 190, y), (x, y + 190), 14)
    if (i + j) % 2 == 0:
        pygame.draw.ellipse(screen, (70, 130, 190), (x + 60, y + 70, 70, 50))
        pygame.draw.ellipse(screen, (130, 180, 225), (x + 60, y + 70, 70, 50), 3)
    for k in range(14):
        tx = x + rng.randint(10, 180)
        ty = y + rng.randint(10, 180)
        pygame.draw.circle(screen, (35, 80, 40), (tx + 4, ty + 4), 14)
        pygame.draw.circle(screen, (50, 120, 55), (tx, ty), 13)
        pygame.draw.circle(screen, (75, 155, 80), (tx - 3, ty - 3), 7)


def draw_hospital(x, y):
    draw_shadow(x, y, 190, 190)
    pygame.draw.rect(screen, (225, 228, 232), (x, y, 190, 190))
    pygame.draw.rect(screen, (170, 175, 185), (x, y, 190, 190), 6)
    pygame.draw.rect(screen, (200, 40, 40), (x + 70, y + 40, 50, 110))
    pygame.draw.rect(screen, (200, 40, 40), (x + 40, y + 70, 110, 50))
    pygame.draw.rect(screen, (255, 255, 255), (x + 70, y + 40, 50, 110), 3)
    pygame.draw.rect(screen, (255, 255, 255), (x + 40, y + 70, 110, 50), 3)
    draw_text("БОЛЬНИЦА", font_medium, (90, 100, 120), x + 95, y + 168, "center")
    pygame.draw.rect(screen, (130, 135, 145), (x + 12, y + 12, 26, 20))
    pygame.draw.rect(screen, (130, 135, 145), (x + 152, y + 12, 26, 20))


def draw_buildings(cam_x, cam_y):
    first_i = max(0, int(cam_x // BLOCK))
    last_i = min(BLOCKS - 1, int((cam_x + WIDTH) // BLOCK))
    first_j = max(0, int(cam_y // BLOCK))
    last_j = min(BLOCKS - 1, int((cam_y + HEIGHT) // BLOCK))
    for i in range(first_i, last_i + 1):
        for j in range(first_j, last_j + 1):
            x = i * BLOCK + 100 - cam_x
            y = j * BLOCK + 100 - cam_y
            kind = world.BLOCK_TYPES[(i, j)]
            if kind == "tower" or kind == "shop" or kind == "hospital":
                pygame.draw.rect(screen, (154, 154, 148), (x - 8, y - 8, 206, 206))
            if kind == "tower":
                draw_tower(x, y, i, j)
            elif kind == "hospital":
                draw_hospital(x, y)
            elif kind == "shop":
                draw_shop_block(x, y, i, j)
            elif kind == "houses":
                draw_houses(x, y, i, j)
            else:
                draw_park(x, y, i, j)

car_shapes = {
    "sedan": {"cabin": (-0.2, 0.12), "wind": (0.12, 0.28), "rear": (-0.32, -0.2)},
    "taxi": {"cabin": (-0.2, 0.12), "wind": (0.12, 0.28), "rear": (-0.32, -0.2)},
    "police": {"cabin": (-0.2, 0.12), "wind": (0.12, 0.28), "rear": (-0.32, -0.2)},
    "sports": {"cabin": (-0.12, 0.14), "wind": (0.14, 0.3), "rear": (-0.26, -0.12)},
    "van": {"cabin": (-0.42, 0.18), "wind": (0.18, 0.34), "rear": (-0.46, -0.42)},
}


def body_points(L, Wd):
    h = L / 2
    w = Wd / 2
    return [(-h + 3, -w), (h - 5, -w), (h, -w + 4), (h, w - 4), (h - 5, w), (-h + 3, w), (-h, w - 3), (-h, -w + 3)]


def box(x1, x2, half_w):
    return [(x1, -half_w), (x2, -half_w), (x2, half_w), (x1, half_w)]


def draw_smoke(x, y, a, L, part):
    if part < 0.35:
        for k in range(4):
            t = (game["time"] * 1.3 + k / 4) % 1
            sx, sy = rotate_point(x, y, a, L * 0.3, 0)
            sx = sx + math.sin(t * 6 + k) * 6
            sy = sy - t * 28
            size = int(3 + t * 8)
            surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, (70, 70, 70, int(170 * (1 - t))), (size, size), size)
            screen.blit(surface, (sx - size, sy - size))
    if part < 0.15:
        fx, fy = rotate_point(x, y, a, L * 0.3, 0)
        flicker = 5 + math.sin(game["time"] * 20) * 2
        pygame.draw.circle(screen, (255, 140, 30), (fx, fy), flicker)
        pygame.draw.circle(screen, (255, 230, 120), (fx, fy), flicker * 0.5)


def draw_car(x, y, car):
    a = car["angle"]
    L = car["length"]
    Wd = car["width"]
    shape = car_shapes[car["type"]]
    part = max(0, min(1, car["hp"] / car["max_hp"]))
    shade = 0.5 + 0.5 * part
    r, g, b = car["color"]
    body = (int(r * shade), int(g * shade), int(b * shade))
    roof = (min(255, body[0] + 28), min(255, body[1] + 28), min(255, body[2] + 28))
    glass = (30, 50, 70)

    draw_rotated(x + 4, y + 4, a, body_points(L, Wd), (44, 46, 52))  
    for wx in (-L * 0.28, L * 0.28):
        for side in (-1, 1):
            c = side * Wd / 2
            draw_rotated(x, y, a, [(wx - 4, c - 2), (wx + 4, c - 2), (wx + 4, c + 2), (wx - 4, c + 2)], (20, 20, 20))
    draw_rotated(x, y, a, body_points(L, Wd), body)

    if car["type"] == "police":
        draw_rotated(x, y, a, box(-L * 0.12, L * 0.12, Wd / 2), (240, 240, 240))
    if car["type"] == "sports":
        draw_rotated(x, y, a, [(-L / 2 + 3, -3), (L / 2 - 4, -3), (L / 2 - 4, -1), (-L / 2 + 3, -1)], (235, 235, 235))
        draw_rotated(x, y, a, [(-L / 2 + 3, 1), (L / 2 - 4, 1), (L / 2 - 4, 3), (-L / 2 + 3, 3)], (235, 235, 235))

    draw_rotated(x, y, a, box(L * shape["cabin"][0], L * shape["cabin"][1], Wd / 2 - 3), roof)
    draw_rotated(x, y, a, box(L * shape["wind"][0], L * shape["wind"][1], Wd / 2 - 3), glass)
    draw_rotated(x, y, a, box(L * shape["rear"][0], L * shape["rear"][1], Wd / 2 - 4), glass)

    for side in (-1, 1):
        yy = side * (Wd / 2 - 4)
        draw_rotated(x, y, a, [(L / 2 - 3, yy - 2), (L / 2, yy - 2), (L / 2, yy + 2), (L / 2 - 3, yy + 2)], (255, 235, 160))
        draw_rotated(x, y, a, [(-L / 2, yy - 2), (-L / 2 + 2, yy - 2), (-L / 2 + 2, yy + 2), (-L / 2, yy + 2)], (200, 30, 30))

    if car["type"] == "taxi":
        draw_rotated(x, y, a, box(-3, 3, 4), (255, 230, 100))
    if car["type"] == "police" and car["cops_inside"] > 0:
        if int(game["time"] * 6) % 2 == 0:
            left_color = (255, 48, 48)
            right_color = (48, 144, 255)
        else:
            left_color = (48, 144, 255)
            right_color = (255, 48, 48)
        draw_rotated(x, y, a, [(-3, -Wd / 2 + 3), (3, -Wd / 2 + 3), (3, 0), (-3, 0)], left_color)
        draw_rotated(x, y, a, [(-3, 0), (3, 0), (3, Wd / 2 - 3), (-3, Wd / 2 - 3)], right_color)

    if part < 0.6:
        pygame.draw.line(screen, (30, 30, 30), rotate_point(x, y, a, L * 0.2, -Wd / 2 + 3),
                         rotate_point(x, y, a, L * 0.36, -2), 2)
        pygame.draw.line(screen, (30, 30, 30), rotate_point(x, y, a, L * 0.3, 3),
                         rotate_point(x, y, a, L * 0.4, Wd / 2 - 2), 2)
    draw_smoke(x, y, a, L, part)


def draw_cars(cam_x, cam_y):
    for car in game["cars"]:
        x = car["x"] - cam_x
        y = car["y"] - cam_y
        if x > -60 and x < WIDTH + 60 and y > -60 and y < HEIGHT + 60:
            draw_car(x, y, car)
            if car is game["player"]["car"]:
                head = rotate_point(x, y, car["angle"], -car["length"] * 0.04, 0)
                pygame.draw.circle(screen, (235, 190, 150), head, 5)
                pygame.draw.circle(screen, (40, 30, 25), rotate_point(x, y, car["angle"], -car["length"] * 0.04 - 1.5, 0), 4)
            if car["quest"]:
                bob = math.sin(game["time"] * 6) * 3
                pygame.draw.polygon(screen, (255, 220, 0),
                                    [(x - 8, y - 38 + bob), (x + 8, y - 38 + bob), (x, y - 26 + bob)])


def draw_hospital_zone(cam_x, cam_y):
    x = HOSPITAL_X - cam_x
    y = HOSPITAL_Y - cam_y
    if x < -80 or x > WIDTH + 80 or y < -80 or y > HEIGHT + 80:
        return
    pygame.draw.circle(screen, (225, 235, 230), (x, y), HOSPITAL_RADIUS)
    pygame.draw.circle(screen, (60, 170, 90), (x, y), HOSPITAL_RADIUS, 4)
    pygame.draw.rect(screen, (200, 40, 40), (x - 6, y - 20, 12, 40))
    pygame.draw.rect(screen, (200, 40, 40), (x - 20, y - 6, 40, 12))


def draw_garage(cam_x, cam_y):
    x = GARAGE_X - cam_x
    y = GARAGE_Y - cam_y
    if x < -80 or x > WIDTH + 80 or y < -80 or y > HEIGHT + 80:
        return
    pygame.draw.circle(screen, (80, 45, 110), (x, y), GARAGE_RADIUS)
    pygame.draw.circle(screen, (180, 100, 230), (x, y), GARAGE_RADIUS, 4)
    draw_text("ГАРАЖ", font_medium, WHITE, x, y - 10, "center")
    draw_text("₸" + str(GARAGE_PRICE), font_small, (255, 211, 77), x, y + 12, "center")


def draw_blood(cam_x, cam_y):
    for stain in game["blood"]:
        x = stain["x"] - cam_x
        y = stain["y"] - cam_y
        if x < -40 or x > WIDTH + 40 or y < -40 or y > HEIGHT + 40:
            continue
        alpha = 255
        if stain["time"] < 3:
            alpha = int(255 * stain["time"] / 3)
        surface = pygame.Surface((44, 44), pygame.SRCALPHA)
        for blob in stain["blobs"]:
            pygame.draw.circle(surface, (150, 10, 10, alpha), (22 + blob[0], 22 + blob[1]), blob[2])
        pygame.draw.circle(surface, (105, 0, 0, alpha), (22, 22), stain["blobs"][0][2] - 3)
        screen.blit(surface, (x - 22, y - 22))


def draw_world():
    p = game["player"]
    cam_x = p["x"] - WIDTH / 2
    cam_y = p["y"] - HEIGHT / 2

    screen.fill((11, 12, 14))
    pygame.draw.rect(screen, (58, 61, 68), (-cam_x, -cam_y, WORLD, WORLD))
    draw_roads(cam_x, cam_y)
    draw_buildings(cam_x, cam_y)
    draw_blood(cam_x, cam_y)
    draw_garage(cam_x, cam_y)
    draw_hospital_zone(cam_x, cam_y)
    draw_cars(cam_x, cam_y)

    # прохожие
    for npc in game["npcs"]:
        x = npc["x"] - cam_x
        y = npc["y"] - cam_y
        if x > -30 and x < WIDTH + 30 and y > -30 and y < HEIGHT + 30:
            has_money = npc["money"] > 0
            draw_person(x, y, npc["angle"], npc["x"] + npc["y"], npc["color"],
                        npc["skin"], npc["hair"], npc["fight"] > 0, None, None, has_money)
            if npc["call"] > 0:
                pygame.draw.rect(screen, (240, 240, 240), (x + 3, y - 7, 5, 9))
                draw_text("!", font_medium, (255, 80, 80), x, y - 22, "center")

    for cop in game["cops"]:
        x = cop["x"] - cam_x
        y = cop["y"] - cam_y
        if int(game["time"] * 6) % 2 == 0:
            light = (255, 48, 48)
        else:
            light = (48, 144, 255)
        draw_person(x, y, cop["angle"], cop["x"] + cop["y"], (42, 79, 191),
                    (235, 190, 150), (35, 30, 30), True, (25, 40, 110), light, False)


    giver = game["giver"]
    gx = giver["x"] - cam_x
    gy = giver["y"] - cam_y
    draw_person(gx, gy, giver["angle"], 0, (120, 60, 160), (235, 190, 150), (120, 120, 120), False, None, None, False)
    mark = ""
    if game["quest"] is not None:
        mark = "?"
    elif game["quest_index"] < len(quests):
        mark = "!"
    if mark != "":
        bob = math.sin(game["time"] * 5) * 3
        draw_text(mark, font_big, (255, 220, 0), gx, gy - 26 + bob, "center")


    dealer = game["dealer"]
    dx = dealer["x"] - cam_x
    dy = dealer["y"] - cam_y
    draw_person(dx, dy, dealer["angle"], 0, (150, 40, 40), (210, 160, 120), (30, 30, 30), False, (60, 60, 60), None, False)
    bob = math.sin(game["time"] * 5 + 1) * 3
    draw_text("₸", font_big, (124, 252, 124), dx, dy - 26 + bob, "center")


    if p["car"] is None:
        draw_person(WIDTH / 2, HEIGHT / 2, p["angle"], p["x"] + p["y"], (232, 120, 40),
                    (235, 190, 150), (40, 30, 25), True, None, None, False, p["weapon"])


    for b in game["bullets"]:
        if b["mine"]:
            color = (255, 243, 160)
        else:
            color = (255, 112, 80)
        start = (b["x"] - cam_x, b["y"] - cam_y)
        end = (b["x"] - b["vx"] * 0.02 - cam_x, b["y"] - b["vy"] * 0.02 - cam_y)
        if b.get("explode", 0) > 0:
            tail = (b["x"] - b["vx"] * 0.05 - cam_x, b["y"] - b["vy"] * 0.05 - cam_y)
            pygame.draw.line(screen, (255, 140, 30), start, tail, 4)
            pygame.draw.line(screen, (200, 200, 200), start, end, 5)
        else:
            pygame.draw.line(screen, color, start, end, 2)


    if game["slash"]["time"] > 0 and p["car"] is None:
        points = []
        for i in range(7):
            a = game["slash"]["angle"] - 0.9 + i * 0.3
            points.append((WIDTH / 2 + math.cos(a) * 38, HEIGHT / 2 + math.sin(a) * 38))
        pygame.draw.lines(screen, (235, 235, 235), False, points, 3)


    for e in game["explosions"]:
        t = e["time"] / 0.4
        size = max(2, int(e["radius"] * (1.1 - t * 0.6)))
        surface = pygame.Surface((size * 2 + 2, size * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(surface, (255, 150, 30, int(200 * t)), (size, size), size)
        pygame.draw.circle(surface, (255, 235, 140, int(230 * t)), (size, size), int(size * 0.55))
        screen.blit(surface, (e["x"] - cam_x - size, e["y"] - cam_y - size))


    for t in game["texts"]:
        draw_text(t["text"], font_medium, t["color"], t["x"] - cam_x, t["y"] - cam_y, "center")


def draw_minimap():
    p = game["player"]
    size = 140
    scale = size / WORLD
    left = WIDTH - size - 10
    top = HEIGHT - size - 10
    pygame.draw.rect(screen, (0, 0, 0), (left - 2, top - 2, size + 4, size + 4))
    pygame.draw.rect(screen, (58, 61, 68), (left, top, size, size))
    for i in range(BLOCKS):
        for j in range(BLOCKS):
            pygame.draw.rect(screen, (106, 106, 102),
                             (left + (i * BLOCK + 100) * scale, top + (j * BLOCK + 100) * scale, 190 * scale, 190 * scale))
    for car in game["cars"]:
        if car["police"]:
            pygame.draw.rect(screen, (74, 128, 255), (left + car["x"] * scale - 2, top + car["y"] * scale - 2, 5, 5))
        else:
            pygame.draw.rect(screen, (232, 192, 48), (left + car["x"] * scale - 1, top + car["y"] * scale - 1, 3, 3))
    for cop in game["cops"]:
        pygame.draw.rect(screen, (74, 128, 255), (left + cop["x"] * scale - 2, top + cop["y"] * scale - 2, 4, 4))
    g = game["giver"]
    pygame.draw.rect(screen, (255, 200, 0), (left + g["x"] * scale - 3, top + g["y"] * scale - 3, 6, 6))
    dl = game["dealer"]
    pygame.draw.rect(screen, (124, 252, 124), (left + dl["x"] * scale - 3, top + dl["y"] * scale - 3, 6, 6))
    pygame.draw.circle(screen, (180, 100, 230), (left + GARAGE_X * scale, top + GARAGE_Y * scale), 4)
    pygame.draw.rect(screen, (255, 60, 60), (left + HOSPITAL_X * scale - 3, top + HOSPITAL_Y * scale - 3, 6, 6))
    for car in game["cars"]:
        if car["quest"]:
            pygame.draw.circle(screen, (255, 60, 60), (left + car["x"] * scale, top + car["y"] * scale), 4)
    pygame.draw.rect(screen, (255, 255, 255), (left + p["x"] * scale - 3, top + p["y"] * scale - 3, 6, 6))


def draw_hud():
    p = game["player"]

    draw_panel(10, 10, 210, 64, 140)
    pygame.draw.rect(screen, (51, 51, 51), (18, 18, 194, 14))
    hp_part = p["hp"] / game["max_hp"]
    if hp_part < 0:
        hp_part = 0
    pygame.draw.rect(screen, (216, 58, 58), (18, 18, 194 * hp_part, 14))
    draw_text("₸ " + str(p["money"]), font_big, WHITE, 18, 40)


    if game["quest"] is not None:
        draw_panel(10, 80, 470, 30, 140)
        draw_text("Задание: " + logic.quest_text(game["quest"]), font_medium, (255, 211, 77), 18, 84)


    stars = int(math.ceil(game["wanted"]))
    for i in range(5):
        if i >= 5 - stars:
            color = (255, 77, 77)
            if game["seen"] == False and int(game["time"] * 4) % 2 == 0:
                color = (150, 60, 60)         # копы потеряли тебя - звёзды мигают
        else:
            color = (90, 90, 90)
        draw_star(WIDTH - 24 - i * 26, 28, 11, color)
    draw_text(levels[game["level"]]["name"], font_medium, WHITE, WIDTH - 12, 46, "right")
    if game["wanted"] > 0:
        lose = levels[game["level"]]["lose_time"]
        if game["seen"]:
            draw_text("Тебя видят! Скройся за зданием", font_small, (255, 110, 110), WIDTH - 12, 74, "right")
        elif game["search_timer"] < lose:
            left = int(math.ceil(lose - game["search_timer"]))
            draw_text("Копы ищут тебя... " + str(left) + " с", font_small, (255, 211, 77), WIDTH - 12, 74, "right")
        else:
            draw_text("Розыск снижается...", font_small, (124, 252, 124), WIDTH - 12, 74, "right")

    draw_panel(10, HEIGHT - 52, 250, 42, 140)
    if p["car"] is not None:
        draw_text("За рулём · пробел — тормоз", font_medium, (255, 207, 112), 20, HEIGHT - 48)
        draw_text("E — выйти", font_small, (187, 187, 187), 20, HEIGHT - 28)
    else:
        if p["weapon"] == "knife":
            weapon_text = "Нож"
        else:
            weapon_text = weapons[p["weapon"]]["name"] + " · " + str(p["ammo"][p["weapon"]])
        draw_text(weapon_text, font_medium, (255, 207, 112), 20, HEIGHT - 48)
        draw_text("1–6 — сменить оружие", font_small, (187, 187, 187), 20, HEIGHT - 28)

    for i in range(len(weapon_order)):
        key = weapon_order[i]
        x = 10 + i * 36
        y = HEIGHT - 90
        if p["owned"][key]:
            color = (70, 78, 90)
            text_color = WHITE
        else:
            color = (35, 37, 42)
            text_color = (100, 100, 100)
        pygame.draw.rect(screen, color, (x, y, 32, 30), border_radius=4)
        if key == p["weapon"]:
            pygame.draw.rect(screen, ORANGE, (x, y, 32, 30), 2, border_radius=4)
        draw_text(str(i + 1), font_small, text_color, x + 16, y + 15, "center")

    hint = ""
    if p["car"] is None:
        giver = game["giver"]
        if world.distance(giver["x"], giver["y"], p["x"], p["y"]) < 70:
            hint = "Q — поговорить"
        elif world.distance(game["dealer"]["x"], game["dealer"]["y"], p["x"], p["y"]) < 70:
            hint = "B — магазин оружия"
        elif world.find_nearest(game["cars"], 60) is not None:
            hint = "E — сесть в машину"
        else:
            npc = world.find_rich_npc(45)
            if npc is not None:
                hint = "F — ограбить"
    if p["car"] is not None and game["wanted"] > 0:
        if world.distance(GARAGE_X, GARAGE_Y, p["x"], p["y"]) < 400:
            hint = "Гараж рядом: заезжай в фиолетовый круг"
    if p["car"] is None and world.distance(HOSPITAL_X, HOSPITAL_Y, p["x"], p["y"]) < HOSPITAL_RADIUS:
        if p["hp"] < game["max_hp"] - 0.5:
            hint = "H — лечение (₸" + str(max(10, int((game["max_hp"] - p["hp"]) * 2))) + ")"
        else:
            hint = "Больница: здоровье в норме"
    if hint != "":
        draw_text(hint, font_big, (255, 255, 255), WIDTH / 2, HEIGHT - 60, "center")

    if game["message_timer"] > 0:
        draw_text(game["message"], font_big, (255, 211, 77), WIDTH / 2, 50, "center")

    draw_minimap()
