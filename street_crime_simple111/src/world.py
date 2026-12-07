import math
import random
from settings import *
car_colors = [(200, 40, 40), (40, 90, 200), (60, 160, 80), (235, 235, 235),
              (35, 35, 40), (150, 150, 160), (230, 120, 30), (120, 60, 150)]


def distance(x1, y1, x2, y2):
    return math.hypot(x1 - x2, y1 - y2)

def block_type(i, j):
    if i == HOSPITAL_BLOCK[0] and j == HOSPITAL_BLOCK[1]:
        return "hospital"
    n = (i * 7 + j * 13 + i * j * 3) % 10
    if n < 4:
        return "tower"
    if n < 7:
        return "houses"
    if n < 9:
        return "shop"
    return "park"


def build_map():
    types = {}
    rects = {} 
    for i in range(BLOCKS):
        for j in range(BLOCKS):
            kind = block_type(i, j)
            x = i * BLOCK + 100
            y = j * BLOCK + 100
            types[(i, j)] = kind
            if kind == "tower" or kind == "shop" or kind == "hospital":
                rects[(i, j)] = [(x, y, x + 190, y + 190)]
            elif kind == "houses":
                rects[(i, j)] = [(x, y, x + 80, y + 80), (x + 110, y, x + 190, y + 80),
                                 (x, y + 110, x + 80, y + 190), (x + 110, y + 110, x + 190, y + 190)]
            else:
                rects[(i, j)] = []
    return types, rects


BLOCK_TYPES, BLOCK_RECTS = build_map()

def is_wall(x, y, r):
    if x < r or y < r or x > WORLD - r or y > WORLD - r:
        return True
    a = x % BLOCK
    b = y % BLOCK
    if (a >= r - 10 and a <= 100 - r) or (b >= r - 10 and b <= 100 - r):
        return False
    ci = int(x // BLOCK)
    cj = int(y // BLOCK)
    for i in (ci - 1, ci, ci + 1):
        for j in (cj - 1, cj, cj + 1):
            if i < 0 or j < 0 or i >= BLOCKS or j >= BLOCKS:
                continue
            for rect in BLOCK_RECTS[(i, j)]:
                if x > rect[0] - r and x < rect[2] + r and y > rect[1] - r and y < rect[3] + r:
                    return True
    return False


def can_see(x1, y1, x2, y2):
    steps = int(distance(x1, y1, x2, y2) / 16)
    for k in range(1, steps):
        t = k / steps
        if is_wall(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, 0):
            return False
    return True


def move(obj, dx, dy, r):
    if is_wall(obj["x"] + dx, obj["y"], r) == False:
        obj["x"] = obj["x"] + dx
    if is_wall(obj["x"], obj["y"] + dy, r) == False:
        obj["y"] = obj["y"] + dy

def far_from_player(x, y, min_dist):
    if min_dist <= 0 or "player" not in game:
        return True
    p = game["player"]
    return distance(x, y, p["x"], p["y"]) >= min_dist


def random_place(r, min_dist=0):
    for i in range(60):
        x = random.uniform(40, WORLD - 80)
        y = random.uniform(40, WORLD - 80)
        if is_wall(x, y, r) == False and far_from_player(x, y, min_dist):
            return x, y
    return BLOCK * 5 + 45, BLOCK * 3 + 45


def road_spawn(min_dist):
    for i in range(40):
        index = random.randint(0, BLOCKS - 1)
        along = random.uniform(60, WORLD - 60)
        d = random.randint(0, 3)
        if d == 0:
            x, y, angle = along, index * BLOCK + 45 + LANE, 0
        elif d == 2:
            x, y, angle = along, index * BLOCK + 45 - LANE, math.pi
        elif d == 1:
            x, y, angle = index * BLOCK + 45 - LANE, along, math.pi / 2
        else:
            x, y, angle = index * BLOCK + 45 + LANE, along, -math.pi / 2
        if is_wall(x, y, 22) == False and far_from_player(x, y, min_dist):
            return x, y, angle, d
    return None


def curb_spawn(radius, min_dist):
    offset = 54 - radius
    for i in range(40):
        index = random.randint(0, BLOCKS - 1)
        along = random.uniform(60, WORLD - 60)
        local = (along - 45) % BLOCK
        if local < 60 or local > BLOCK - 60:
            continue
        side = random.choice([-offset, offset])
        if random.random() < 0.5:
            x, y = along, index * BLOCK + 45 + side
            angle = random.choice([0, math.pi])
        else:
            x, y = index * BLOCK + 45 + side, along
            angle = random.choice([math.pi / 2, -math.pi / 2])
        if is_wall(x, y, radius) == False and far_from_player(x, y, min_dist):
            return x, y, angle
    return None


def new_car(kind, x, y, angle, ai):
    t = car_types[kind]
    if kind == "taxi":
        color = (240, 200, 30)
    elif kind == "police":
        color = (30, 32, 45)
    else:
        color = random.choice(car_colors)
    return {"x": x, "y": y, "angle": angle, "speed": 0, "hp": t["hp"], "max_hp": t["hp"],
            "dead": False, "color": color, "quest": False, "type": kind, "radius": t["radius"],
            "length": t["length"], "width": t["width"],
            "ai": ai,               
            "police": kind == "police",
            "dir": 0, "last_node": None, "cruise": random.uniform(80, 120), "wait": 0,
            "stuck": 0, "reverse": 0, "shoot_timer": 1, "sees": False,
            "cops_inside": 0, "hit": False}


def make_car():
    r = random.random()
    if r < 0.5:
        kind = "sedan"
    elif r < 0.65:
        kind = "sports"
    elif r < 0.82:
        kind = "van"
    else:
        kind = "taxi"

    if random.random() < 0.35:
        spot = road_spawn(300)
        if spot is not None:
            car = new_car(kind, spot[0], spot[1], spot[2], "traffic")
            car["dir"] = spot[3]
            game["cars"].append(car)
            return
    spot = curb_spawn(car_types[kind]["radius"], 300)
    if spot is None:
        x, y = random_place(24, 300)
        spot = (x, y, 0)
    game["cars"].append(new_car(kind, spot[0], spot[1], spot[2], "none"))


def make_police_car(x, y, angle, direction):
    car = new_car("police", x, y, angle, "police")
    car["cops_inside"] = random.randint(1, 2)
    car["dir"] = direction
    game["cars"].append(car)


def make_npc():
    if random.random() < 0.5:
        x, y = random_place(10, 0)
    else:
        x, y = random_place(10, 500)
    color = (random.randint(90, 220), random.randint(90, 220), random.randint(90, 220))
    npc = {"x": x, "y": y, "angle": random.uniform(0, 7), "hp": 40,
           "money": random.randint(15, 175), "timer": random.uniform(0, 3),
           "flee": 0, "dead": False, "color": color,
           "skin": random.choice(skin_tones), "hair": random.choice(hair_colors),
           "speed": random.uniform(40, 60),
           "dest": None, "idle": random.uniform(0, 3),  
           "stuck": 0, "side": 0, "side_timer": 0,      
           "fear_x": 0, "fear_y": 0,                   
           "fight": 0, "call": 0, "shoot_timer": 1,      
           "armed": random.random() < 0.08,              
           "brave": random.random() < 0.15}             
    game["npcs"].append(npc)


def make_cop(x, y):
    cop = {"x": x, "y": y, "hp": 60, "shoot_timer": 1, "side": 0,
           "side_timer": 0, "angle": 0, "dead": False, "sees": False}
    game["cops"].append(cop)


def find_rich_npc(max_dist):
    rich = []
    for npc in game["npcs"]:
        if npc["money"] > 0:
            rich.append(npc)
    return find_nearest(rich, max_dist)


def find_nearest(items, max_dist):
    p = game["player"]
    best = None
    best_dist = max_dist
    for item in items:
        d = distance(item["x"], item["y"], p["x"], p["y"])
        if d < best_dist and item["dead"] == False:
            best_dist = d
            best = item
    return best
