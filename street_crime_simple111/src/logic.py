import math
import random
import json
import os
import pygame
from settings import *
import sound
import world
def pressed(key1, key2=None):
    if key1 in game["keys"]:
        return True
    if key2 is not None and key2 in game["keys"]:
        return True
    return False


def show_message(text, seconds=2.5):
    game["message"] = text
    game["message_timer"] = seconds


def add_text(x, y, text, color):
    game["texts"].append({"x": x, "y": y, "text": text, "color": color, "time": 1.3})


def add_crime(amount):
    game["wanted"] = game["wanted"] + amount
    if game["wanted"] > 5:
        game["wanted"] = 5
    game["crime_timer"] = 0
    game["search_timer"] = 0


def scare(npc, x, y, seconds):
    if seconds > npc["flee"]:
        npc["flee"] = seconds
    npc["fear_x"] = x
    npc["fear_y"] = y


def alarm(x, y, radius, seconds):
    for npc in game["npcs"]:
        if npc["dead"]:
            continue
        d = world.distance(npc["x"], npc["y"], x, y)
        if d < radius:
            if npc["brave"] and d > 120:
                continue
            scare(npc, x, y, seconds)


def witness_crime(x, y, radius):
    p = game["player"]
    for npc in game["npcs"]:
        if npc["dead"]:
            continue
        if world.distance(npc["x"], npc["y"], x, y) < radius and world.can_see(npc["x"], npc["y"], x, y):
            scare(npc, p["x"], p["y"], 8)
            if npc["call"] == 0 and npc["fight"] <= 0 and random.random() < 0.4:
                npc["call"] = 4          # 4 секунды стоит и звонит
                add_text(npc["x"], npc["y"] - 14, "звонит в полицию!", (255, 110, 110))


def call_police(npc):
    p = game["player"]
    npc["call"] = -1
    add_crime(0.4)
    game["last_seen"] = (p["x"], p["y"])
    add_text(npc["x"], npc["y"] - 14, "Полиция вызвана!", (255, 110, 110))
    show_message("Свидетель вызвал полицию!", 2.5)
    scare(npc, p["x"], p["y"], 6)


def pick_destination(npc):
    npc["stuck"] = 0
    for i in range(10):
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(150, 450)
        x = npc["x"] + math.cos(angle) * dist
        y = npc["y"] + math.sin(angle) * dist
        if world.is_wall(x, y, 9) == False:
            npc["dest"] = (x, y)
            return
    npc["dest"] = None


def give_cop_ammo():
    p = game["player"]
    for key in weapons:
        if p["owned"][key] and weapons[key]["drop"] > 0:
            p["ammo"][key] = min(MAX_AMMO, p["ammo"][key] + weapons[key]["drop"])


def kill_cops_in_car(car):
    n = car["cops_inside"]
    if n <= 0:
        return
    car["cops_inside"] = 0
    for k in range(n):
        add_blood(car["x"] + random.uniform(-12, 12), car["y"] + random.uniform(-12, 12))
        add_crime(0.5)
        quest_progress("kill")
        give_cop_ammo()
    add_text(car["x"], car["y"] - 22, "копы погибли", (255, 211, 77))


def bullet_hits_car(b, car):
    for c in car_circles(car):
        if world.distance(b["x"], b["y"], c[0], c[1]) < c[2] + 2:
            return True
    return False


def hurt_car(car, damage):
    car["hp"] = car["hp"] - damage * 0.8
    if car["hit"] == False:
        car["hit"] = True
        if car["police"]:
            add_crime(0.5)
        else:
            add_crime(0.2)
    if car["ai"] == "traffic":
        car["cruise"] = 170 


def add_blood(x, y):
    blobs = [(0, 0, random.randint(7, 10))]
    for i in range(random.randint(6, 9)):
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(6, 15)
        blobs.append((int(math.cos(angle) * dist), int(math.sin(angle) * dist), random.randint(2, 5)))
    game["blood"].append({"x": x, "y": y, "time": BLOOD_TIME, "blobs": blobs})


def update_blood(dt):
    alive = []
    for stain in game["blood"]:
        stain["time"] = stain["time"] - dt
        if stain["time"] > 0:
            alive.append(stain)
    game["blood"] = alive



def quest_text(q):
    if q["type"] == "steal":
        return "Угнать " + q["color_name"] + " машину (жёлтая стрелка)"
    if q["type"] == "rob":
        return "Ограбить " + str(q["goal"]) + " человек (" + str(q["progress"]) + "/" + str(q["goal"]) + ")"
    return "Убить " + str(q["goal"]) + " человек (" + str(q["progress"]) + "/" + str(q["goal"]) + ")"


def ensure_quest_car():
    q = game["quest"]
    if q is None or q["type"] != "steal":
        return
    for car in game["cars"]:
        if car["quest"]:
            return
    p = game["player"]
    candidates = []
    for car in game["cars"]:
        d = world.distance(car["x"], car["y"], p["x"], p["y"])
        if car is not p["car"] and car["ai"] == "none" and car["type"] != "taxi" and d > 250 and d < 1200:
            candidates.append(car)
    if len(candidates) == 0:
        for car in game["cars"]:
            if car is not p["car"] and car["ai"] == "none":
                candidates.append(car)
    car = random.choice(candidates)
    car["quest"] = True
    car["color"] = q["color"]
    car["hp"] = car["max_hp"]


def start_quest(index, progress, color_index):
    info = quests[index]
    q = {"type": info["type"], "goal": info.get("goal", 1), "progress": progress,
         "reward": info["reward"], "color_index": color_index, "color_name": "", "color": (0, 0, 0)}
    if info["type"] == "steal":
        q["color_name"] = quest_colors[color_index][0]
        q["color"] = quest_colors[color_index][1]
    game["quest"] = q
    ensure_quest_car()


def complete_quest():
    q = game["quest"]
    p = game["player"]
    p["money"] = p["money"] + q["reward"]
    add_text(p["x"], p["y"], "+₸" + str(q["reward"]), (255, 211, 77))
    show_message("Задание выполнено! +₸" + str(q["reward"]), 3.5)
    sound.play("cash")
    for car in game["cars"]:
        car["quest"] = False
    game["quest"] = None
    game["quest_index"] = game["quest_index"] + 1


def quest_progress(kind):
    q = game["quest"]
    if q is None or q["type"] != kind:
        return
    q["progress"] = q["progress"] + 1
    if q["progress"] >= q["goal"]:
        complete_quest()


def talk_to_giver():
    g = game["giver"]
    p = game["player"]
    if world.distance(g["x"], g["y"], p["x"], p["y"]) > 70:
        return
    if game["quest"] is not None:
        show_message("Сначала закончи: " + quest_text(game["quest"]), 3.5)
        return
    if game["quest_index"] >= len(quests):
        show_message("Больше заданий нет. Спасибо за помощь!", 3.5)
        return
    start_quest(game["quest_index"], 0, random.randint(0, len(quest_colors) - 1))
    sound.play("click")
    show_message("Задание: " + quest_text(game["quest"]), 4)


def update_giver():
    g = game["giver"]
    p = game["player"]
    if world.distance(g["x"], g["y"], p["x"], p["y"]) < 300:
        g["angle"] = math.atan2(p["y"] - g["y"], p["x"] - g["x"])


def has_save():
    return os.path.exists(SAVE_FILE)


def save_game(manual):
    p = game["player"]
    x = p["x"]
    y = p["y"]
    if p["car"] is not None:
        x = p["car"]["x"]
        y = p["car"]["y"]
    data = {"level": game["level"], "wanted": game["wanted"], "x": x, "y": y,
            "hp": p["hp"], "money": p["money"], "weapon": p["weapon"], "ammo": p["ammo"], "owned": p["owned"],
            "quest_index": game["quest_index"], "quest_active": game["quest"] is not None,
            "quest_progress": 0, "quest_color": 0}
    if game["quest"] is not None:
        data["quest_progress"] = game["quest"]["progress"]
        data["quest_color"] = game["quest"]["color_index"]
    try:
        file = open(SAVE_FILE, "w")
        json.dump(data, file)
        file.close()
        if manual:
            show_message("Игра сохранена")
        else:
            show_message("Автосохранение")
    except Exception:
        show_message("Не удалось сохранить")


def load_save():
    if has_save() == False:
        return None
    try:
        file = open(SAVE_FILE)
        data = json.load(file)
        file.close()
        return data
    except Exception:
        return None


def new_game(load):
    saved = None
    if load:
        saved = load_save()

    if saved is not None:
        level = saved["level"]
    else:
        level = game["level_choice"]
    info = levels[level]
    ammo = {}
    owned = {}
    for key in weapons:
        ammo[key] = 0
        owned[key] = False
    owned["knife"] = True

    player = {"x": BLOCK * 5 + 45, "y": BLOCK * 5 + 45, "angle": 0, "hp": info["hp"],
              "money": 0, "weapon": "knife", "ammo": ammo, "owned": owned, "car": None}
    game["wanted"] = 0.0
    if saved is not None:
        player["x"] = saved["x"]
        player["y"] = saved["y"]
        player["hp"] = saved["hp"]
        player["money"] = saved["money"]
        for key in saved["ammo"]:
            if key in ammo:
                ammo[key] = saved["ammo"][key]
        if "owned" in saved:
            for key in saved["owned"]:
                if key in owned:
                    owned[key] = saved["owned"][key]
        else:
            owned["pistol"] = True
            owned["smg"] = True
            owned["shotgun"] = True
        if owned.get(saved["weapon"], False):
            player["weapon"] = saved["weapon"]
        game["wanted"] = saved["wanted"]

    game["player"] = player
    game["level"] = level
    game["max_hp"] = info["hp"]
    game["cars"] = []
    game["npcs"] = []
    game["cops"] = []
    game["bullets"] = []
    game["texts"] = []
    game["time"] = 0
    game["crime_timer"] = 9
    game["shoot_timer"] = 0
    game["cop_timer"] = 0
    game["siren_timer"] = 0
    game["save_timer"] = 0
    game["engine_timer"] = 0
    game["blood"] = []
    game["explosions"] = []
    game["seen"] = False
    game["last_seen"] = (player["x"], player["y"])
    game["search_timer"] = 0
    game["police_timer"] = 0
    game["garage_timer"] = 0
    game["slash"] = {"time": 0, "angle": 0}
    game["dealer"] = {"x": BLOCK * 5 + 45, "y": BLOCK * 5 + 120, "angle": -math.pi / 2}
    game["quest"] = None
    game["quest_index"] = 0
    game["giver"] = {"x": BLOCK * 5 + 45, "y": BLOCK * 5 - 30, "angle": math.pi / 2}

    for i in range(CAR_COUNT):
        world.make_car()
    for i in range(NPC_COUNT):
        world.make_npc()

    if saved is not None:
        game["quest_index"] = saved.get("quest_index", 0)
        if saved.get("quest_active", False):
            start_quest(game["quest_index"], saved.get("quest_progress", 0), saved.get("quest_color", 0))

    if saved is not None:
        show_message("Сохранение загружено")
    else:
        show_message("Добро пожаловать в город!")
    game["mode"] = "play"


def respawn():
    p = game["player"]
    bill = min(p["money"], max(50, p["money"] // 4))
    p["money"] = p["money"] - bill
    p["hp"] = game["max_hp"]
    p["x"] = HOSPITAL_X
    p["y"] = HOSPITAL_Y
    p["car"] = None
    p["invincible"] = 2
    game["wanted"] = 0
    game["seen"] = False
    game["cops"] = []
    game["bullets"] = []
    for car in game["cars"]:
        if car["police"]:
            car["dead"] = True
    game["mode"] = "play"
    show_message("Тебя привезли в больницу. Счёт: ₸" + str(bill), 4)


def heal_at_hospital():
    p = game["player"]
    if world.distance(p["x"], p["y"], HOSPITAL_X, HOSPITAL_Y) > HOSPITAL_RADIUS:
        return
    missing = game["max_hp"] - p["hp"]
    if missing <= 0.5:
        show_message("Ты полностью здоров")
        return
    cost = max(10, int(missing * 2))
    if p["money"] >= cost:
        p["money"] = p["money"] - cost
        p["hp"] = game["max_hp"]
        sound.play("cash")
        show_message("Вылечен! Счёт: ₸" + str(cost), 3)
    elif p["money"] >= 10:
        p["hp"] = p["hp"] + p["money"] / 2
        show_message("Денег хватило на частичное лечение", 3)
        p["money"] = 0
        sound.play("cash")
    else:
        show_message("Не хватает денег на лечение", 3)
        sound.play("click")


# ---------- урон ----------

def hurt_npc(npc, damage):
    npc["hp"] = npc["hp"] - damage
    p = game["player"]
    scare(npc, p["x"], p["y"], 6) 
    if npc["armed"] and npc["hp"] > 0:
        npc["fight"] = 10 
    add_crime(0.15)
    if npc["hp"] <= 0 and npc["dead"] == False:
        npc["dead"] = True
        add_crime(0.6)
        add_blood(npc["x"], npc["y"])
        quest_progress("kill")
        witness_crime(npc["x"], npc["y"], 300)
        if npc["money"] > 0:
            game["player"]["money"] = game["player"]["money"] + npc["money"]
            add_text(npc["x"], npc["y"], "+₸" + str(npc["money"]), (124, 252, 124))
            npc["money"] = 0
        sound.play("hit")


def hurt_cop(cop, damage):
    cop["hp"] = cop["hp"] - damage
    if cop["hp"] <= 0 and cop["dead"] == False:
        cop["dead"] = True
        add_crime(0.5)
        add_blood(cop["x"], cop["y"])
        quest_progress("kill")
        give_cop_ammo()
        add_text(cop["x"], cop["y"], "+патроны", (255, 211, 77))
        sound.play("hit")


def hurt_player(damage):
    p = game["player"]
    if p["car"] is not None:
        damage = damage * 0.6
    p["hp"] = p["hp"] - damage
    sound.play("hurt")
    if p["hp"] <= 0 and game["mode"] == "play":
        p["car"] = None
        game["mode"] = "dead"


def in_knife_arc(target, reach):
    p = game["player"]
    if world.distance(target["x"], target["y"], p["x"], p["y"]) > reach:
        return False
    diff = math.atan2(target["y"] - p["y"], target["x"] - p["x"]) - p["angle"]
    diff = (diff + math.pi) % (2 * math.pi) - math.pi
    return abs(diff) < 1.0


def melee_attack(weapon):
    p = game["player"]
    game["shoot_timer"] = weapon["delay"]
    game["slash"] = {"time": 0.15, "angle": p["angle"]}
    sound.play(weapon["sound"])
    for npc in game["npcs"]:
        if npc["dead"] == False and in_knife_arc(npc, weapon["range"]):
            hurt_npc(npc, weapon["damage"])
    for cop in game["cops"]:
        if cop["dead"] == False and in_knife_arc(cop, weapon["range"]):
            hurt_cop(cop, weapon["damage"])


def shoot():
    p = game["player"]
    weapon = weapons[p["weapon"]]

    if weapon["type"] == "melee":
        melee_attack(weapon)
        return

    if p["ammo"][p["weapon"]] <= 0:
        sound.play("click")
        game["shoot_timer"] = 0.3
        return
    p["ammo"][p["weapon"]] = p["ammo"][p["weapon"]] - 1
    game["shoot_timer"] = weapon["delay"]
    for i in range(weapon["bullets"]):
        angle = p["angle"] + random.uniform(-1, 1) * weapon["spread"]
        bullet = {"x": p["x"] + math.cos(p["angle"]) * 14, "y": p["y"] + math.sin(p["angle"]) * 14,
                  "vx": math.cos(angle) * weapon["speed"], "vy": math.sin(angle) * weapon["speed"],
                  "life": 0.7, "mine": True, "damage": weapon["damage"], "explode": 0, "blast": 0}
        if weapon["type"] == "rocket":
            bullet["life"] = 1.6                      
            bullet["explode"] = weapon["radius"]      
            bullet["blast"] = weapon["blast"]         
        game["bullets"].append(bullet)
    sound.play(weapon["sound"])
    alarm(p["x"], p["y"], 350, 5)


def explode(x, y, radius, damage):
    game["explosions"].append({"x": x, "y": y, "time": 0.4, "radius": radius})
    sound.play("boom")
    alarm(x, y, 600, 6)
    for npc in game["npcs"]:
        d = world.distance(npc["x"], npc["y"], x, y)
        if npc["dead"] == False and d < radius:
            hurt_npc(npc, damage * (1 - d / radius))
    for cop in game["cops"]:
        d = world.distance(cop["x"], cop["y"], x, y)
        if cop["dead"] == False and d < radius:
            hurt_cop(cop, damage * (1 - d / radius))
    for car in game["cars"]:
        d = world.distance(car["x"], car["y"], x, y)
        if d < radius:
            car["hp"] = car["hp"] - damage * (1 - d / radius)
    p = game["player"]
    d = world.distance(p["x"], p["y"], x, y)
    if d < radius:
        hurt_player(damage * 0.4 * (1 - d / radius))


def update_effects(dt):
    game["slash"]["time"] = game["slash"]["time"] - dt
    alive = []
    for e in game["explosions"]:
        e["time"] = e["time"] - dt
        if e["time"] > 0:
            alive.append(e)
    game["explosions"] = alive
    d = game["dealer"]
    p = game["player"]
    if world.distance(d["x"], d["y"], p["x"], p["y"]) < 300:
        d["angle"] = math.atan2(p["y"] - d["y"], p["x"] - d["x"])

def open_shop():
    d = game["dealer"]
    p = game["player"]
    if world.distance(d["x"], d["y"], p["x"], p["y"]) < 70:
        game["mode"] = "shop"
        sound.play("click")


def buy_weapon(key):
    p = game["player"]
    w = weapons[key]
    if p["owned"][key]:
        show_message("Это оружие уже куплено")
    elif p["money"] < w["price"]:
        show_message("Не хватает денег!")
        sound.play("click")
    else:
        p["money"] = p["money"] - w["price"]
        p["owned"][key] = True
        p["ammo"][key] = w["pack"]
        p["weapon"] = key
        sound.play("cash")
        show_message("Куплено: " + w["name"])


def buy_ammo(key):
    p = game["player"]
    w = weapons[key]
    if p["ammo"][key] >= MAX_AMMO:
        show_message("Патронов уже максимум")
    elif p["money"] < w["pack_price"]:
        show_message("Не хватает денег!")
        sound.play("click")
    else:
        p["money"] = p["money"] - w["pack_price"]
        p["ammo"][key] = min(MAX_AMMO, p["ammo"][key] + w["pack"])
        sound.play("cash")
        show_message("Патроны куплены")


def select_weapon(number):
    p = game["player"]
    key = weapon_order[number]
    if p["owned"][key]:
        p["weapon"] = key
    else:
        show_message(weapons[key]["name"] + " не куплено - загляни к торговцу (B)")

def key_action(key):
    p = game["player"]
    if key == KEY_E:
        if p["car"] is not None:
            car = p["car"]
            angle = car["angle"] + math.pi / 2
            p["car"] = None
            p["x"] = car["x"] + math.cos(angle) * 30
            p["y"] = car["y"] + math.sin(angle) * 30
            if world.is_wall(p["x"], p["y"], 9):
                p["x"] = car["x"]
                p["y"] = car["y"]
        else:
            car = world.find_nearest(game["cars"], 60)
            if car is not None:
                p["car"] = car
                car["ai"] = "none" 
                car["police"] = False
                car["cops_inside"] = 0
                sound.play("click")
                if car["quest"]:
                    quest_progress("steal")
    elif key == KEY_F and p["car"] is None:
        npc = world.find_rich_npc(45)
        if npc is not None:
            p["money"] = p["money"] + npc["money"]
            add_text(npc["x"], npc["y"], "ограблен +₸" + str(npc["money"]), (124, 252, 124))
            npc["money"] = 0
            scare(npc, p["x"], p["y"], 6)
            witness_crime(npc["x"], npc["y"], 200)
            add_crime(0.5)
            sound.play("cash")
            quest_progress("rob")
    elif key == KEY_Q and p["car"] is None:
        talk_to_giver()
    elif key == KEY_B and p["car"] is None:
        open_shop()
    elif key == KEY_H and p["car"] is None:
        heal_at_hospital()
    elif key in weapon_keys:
        select_weapon(weapon_keys.index(key))

def update_player(dt):
    p = game["player"]
    mouse_x, mouse_y = pygame.mouse.get_pos()
    p["angle"] = math.atan2(mouse_y - HEIGHT / 2, mouse_x - WIDTH / 2)

    if p["car"] is None:
        dx = 0
        dy = 0
        if pressed(KEY_D, KEY_RIGHT):
            dx = dx + 1
        if pressed(KEY_A, KEY_LEFT):
            dx = dx - 1
        if pressed(KEY_S, KEY_DOWN):
            dy = dy + 1
        if pressed(KEY_W, KEY_UP):
            dy = dy - 1
        length = math.hypot(dx, dy)
        if length > 0:
            dx = dx / length
            dy = dy / length
        world.move(p, dx * 160 * dt, dy * 160 * dt, 9)
        if game["mouse_down"] and game["shoot_timer"] <= 0:
            shoot()


def normalize_angle(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def police_cars():
    result = []
    for car in game["cars"]:
        if car["police"]:
            result.append(car)
    return result


def active_police_cars():
    result = []
    for car in game["cars"]:
        if car["police"] and car["cops_inside"] > 0:
            result.append(car)
    return result


def cops_exit(car):
    side_angle = car["angle"] + math.pi / 2
    offset = car["width"] / 2 + 14
    for k in range(car["cops_inside"]):
        sign = 1
        if k % 2 == 1:
            sign = -1
        x = car["x"] + math.cos(side_angle) * offset * sign
        y = car["y"] + math.sin(side_angle) * offset * sign
        if world.is_wall(x, y, 10):
            x = car["x"] - math.cos(side_angle) * offset * sign
            y = car["y"] - math.sin(side_angle) * offset * sign
            if world.is_wall(x, y, 10):
                x = car["x"]
                y = car["y"]
        world.make_cop(x, y)
    car["cops_inside"] = 0
    car["speed"] = 0
    sound.play("click")


def drive_player_car(car, dt):
    kind = car_types[car["type"]]
    if pressed(KEY_W, KEY_UP):
        car["speed"] = car["speed"] + kind["accel"] * dt
    if pressed(KEY_S, KEY_DOWN):
        car["speed"] = car["speed"] - kind["accel"] * 0.8 * dt
    if pressed(KEY_SPACE):
        car["speed"] = car["speed"] * (1 - 4 * dt)
    turn = 0
    if pressed(KEY_D, KEY_RIGHT):
        turn = turn + 1
    if pressed(KEY_A, KEY_LEFT):
        turn = turn - 1
    factor = car["speed"] / 120
    if factor > 1:
        factor = 1
    if factor < -1:
        factor = -1
    car["angle"] = car["angle"] + turn * kind["turn"] * dt * factor
    car["speed"] = car["speed"] * (1 - 1.1 * dt)


def blocked_ahead(car):
    fx = math.cos(car["angle"])
    fy = math.sin(car["angle"])
    things = [game["player"]] + game["npcs"] + game["cops"] + game["cars"]
    for t in things:
        if t is car:
            continue
        dx = t["x"] - car["x"]
        dy = t["y"] - car["y"]
        ahead = dx * fx + dy * fy
        side = -dx * fy + dy * fx
        if ahead > 0 and ahead < 75 and abs(side) < 17:
            return True
    return False


def drive_traffic(car, dt):
    dir_angles = [0, math.pi / 2, math.pi, -math.pi / 2]
    step_x = [1, 0, -1, 0]
    step_y = [0, 1, 0, -1]

    ci = round((car["x"] - 45) / BLOCK)
    cj = round((car["y"] - 45) / BLOCK)
    if world.distance(car["x"], car["y"], ci * BLOCK + 45, cj * BLOCK + 45) < 20 and car["last_node"] != (ci, cj):
        car["last_node"] = (ci, cj)
        options = []
        for choice in [(car["dir"], 3), ((car["dir"] + 1) % 4, 1), ((car["dir"] + 3) % 4, 1)]:
            ni = ci + step_x[choice[0]]
            nj = cj + step_y[choice[0]]
            if ni >= 0 and nj >= 0 and ni < BLOCKS and nj < BLOCKS:
                for k in range(choice[1]):
                    options.append(choice[0])
        if len(options) == 0:
            options = [(car["dir"] + 2) % 4]
        car["dir"] = random.choice(options)

    d = car["dir"]
    if d == 0 or d == 2:
        lane = round((car["y"] - 45) / BLOCK) * BLOCK + 45
        if d == 0:
            lane = lane + LANE
        else:
            lane = lane - LANE
        error = lane - car["y"]
    else:
        lane = round((car["x"] - 45) / BLOCK) * BLOCK + 45
        if d == 1:
            lane = lane - LANE
        else:
            lane = lane + LANE
        error = lane - car["x"]
    sign = 1
    if d == 1 or d == 2:
        sign = -1
    correction = max(-0.5, min(0.5, error * 0.02)) * sign
    diff = normalize_angle(dir_angles[d] + correction - car["angle"])
    step = 3 * dt
    car["angle"] = car["angle"] + max(-step, min(step, diff))
    if blocked_ahead(car) and car["wait"] < 3:
        car["wait"] = car["wait"] + dt
        car["speed"] = car["speed"] * (1 - 6 * dt)
    else:
        if car["wait"] >= 3:
            car["wait"] = car["wait"] + dt
            if car["wait"] > 5:
                car["wait"] = 0
        else:
            car["wait"] = 0
        car["speed"] = car["speed"] + (car["cruise"] - car["speed"]) * min(1, 2 * dt)


def drive_police(car, dt):
    p = game["player"]
    kind = car_types["police"]
    tx = game["last_seen"][0]
    ty = game["last_seen"][1]
    d = world.distance(car["x"], car["y"], tx, ty)
    dp = world.distance(car["x"], car["y"], p["x"], p["y"])
    car["sees"] = dp < 550 and world.can_see(car["x"], car["y"], p["x"], p["y"])
    if game["wanted"] <= 0 and dp > 450:
        car["dead"] = True
    if dp > 1600:
        car["dead"] = True
    if car["cops_inside"] <= 0:
        car["sees"] = False
        car["speed"] = car["speed"] * (1 - 4 * dt)
        return

    desired = math.atan2(ty - car["y"], tx - car["x"])
    steer = max(-1, min(1, normalize_angle(desired - car["angle"]) * 2.5))
    arrived = d < 120 or (car["sees"] and dp < 250)
    if car["reverse"] > 0:
        car["reverse"] = car["reverse"] - dt
        car["speed"] = car["speed"] - kind["accel"] * dt
        steer = -steer
    elif arrived == False:
        car["speed"] = car["speed"] + kind["accel"] * dt
    else:
        car["speed"] = car["speed"] * (1 - 5 * dt)
        if abs(car["speed"]) < 30 and game["wanted"] > 0:
            cops_exit(car)
            return
    factor = max(0.35, min(1, abs(car["speed"]) / 120))
    car["angle"] = car["angle"] + steer * kind["turn"] * dt * factor
    car["speed"] = car["speed"] * (1 - 0.6 * dt)

    if abs(car["speed"]) < 25 and d > 180 and car["reverse"] <= 0:
        car["stuck"] = car["stuck"] + dt
        if car["stuck"] > 0.8:
            car["reverse"] = 1.0
            car["stuck"] = 0
    else:
        car["stuck"] = 0
    car["shoot_timer"] = car["shoot_timer"] - dt
    if car["sees"] and dp < 350 and game["wanted"] > 0 and car["shoot_timer"] <= 0:
        car["shoot_timer"] = random.uniform(0.8, 1.3)
        b = math.atan2(p["y"] - car["y"], p["x"] - car["x"]) + random.uniform(-0.15, 0.15)
        bullet = {"x": car["x"], "y": car["y"], "vx": math.cos(b) * 450, "vy": math.sin(b) * 450,
                  "life": 1, "mine": False, "damage": levels[game["level"]]["cop_damage"]}
        game["bullets"].append(bullet)
        sound.play("cop")


def car_circles(car):
    off = car["length"] * 0.25
    ox = math.cos(car["angle"]) * off
    oy = math.sin(car["angle"]) * off
    r = car["width"] / 2 + 1
    return [(car["x"] + ox, car["y"] + oy, r), (car["x"] - ox, car["y"] - oy, r)]


def car_collisions():
    p = game["player"]
    cars = game["cars"]
    for i in range(len(cars)):
        a = cars[i]
        for j in range(i + 1, len(cars)):
            b = cars[j]
            if world.distance(a["x"], a["y"], b["x"], b["y"]) > 60:
                continue
            crashed = False
            for ca in car_circles(a):
                for cb in car_circles(b):
                    dx = cb[0] - ca[0]
                    dy = cb[1] - ca[1]
                    d = math.hypot(dx, dy)
                    overlap = ca[2] + cb[2] - d
                    if overlap > 0 and d > 0.01:
                        push = overlap / 2 + 0.3
                        world.move(a, -dx / d * push, -dy / d * push, a["radius"])
                        world.move(b, dx / d * push, dy / d * push, b["radius"])
                        crashed = True
            if crashed:
                rel_x = math.cos(a["angle"]) * a["speed"] - math.cos(b["angle"]) * b["speed"]
                rel_y = math.sin(a["angle"]) * a["speed"] - math.sin(b["angle"]) * b["speed"]
                hit = math.hypot(rel_x, rel_y)
                if hit > 70:
                    a["hp"] = a["hp"] - hit / 14
                    b["hp"] = b["hp"] - hit / 14
                    a["speed"] = a["speed"] * 0.5
                    b["speed"] = b["speed"] * 0.5
                    if a is p["car"] or b is p["car"]:
                        sound.play("crash")


def update_cars(dt):
    p = game["player"]
    for car in game["cars"]:
        kind = car_types[car["type"]]
        if car is p["car"]:
            drive_player_car(car, dt)
        elif car["police"]:
            drive_police(car, dt)
        elif car["ai"] == "traffic":
            drive_traffic(car, dt)
        else:
            car["speed"] = car["speed"] * (1 - 4 * dt)

        if car["speed"] > kind["max_speed"]:
            car["speed"] = kind["max_speed"]
        if car["speed"] < -150:
            car["speed"] = -150

        new_x = car["x"] + math.cos(car["angle"]) * car["speed"] * dt
        new_y = car["y"] + math.sin(car["angle"]) * car["speed"] * dt
        if world.is_wall(new_x, new_y, car["radius"]):
            if abs(car["speed"]) > 60:
                car["hp"] = car["hp"] - abs(car["speed"]) / 9
                sound.play("crash")
            if car is p["car"]:
                car["speed"] = car["speed"] * -0.35
            else:
                car["speed"] = 0
        else:
            car["x"] = new_x
            car["y"] = new_y

        if car is p["car"]:
            p["x"] = car["x"]
            p["y"] = car["y"]
            if abs(car["speed"]) > 90:
                for npc in game["npcs"]:
                    if npc["dead"] == False and world.distance(npc["x"], npc["y"], car["x"], car["y"]) < 24:
                        hurt_npc(npc, 999)
                for cop in game["cops"]:
                    if cop["dead"] == False and world.distance(cop["x"], cop["y"], car["x"], car["y"]) < 24:
                        hurt_cop(cop, 999)
        elif p["car"] is None and abs(car["speed"]) > 80:
            if world.distance(p["x"], p["y"], car["x"], car["y"]) < car["radius"] + 9:
                hurt_player(20)

    car_collisions()

    for car in game["cars"]:
        if car["hp"] <= 0 and car["dead"] == False:
            car["dead"] = True
            add_text(car["x"], car["y"], "БУМ!", (255, 106, 61))
            if car is p["car"]:
                p["car"] = None 
            kill_cops_in_car(car)
            explode(car["x"], car["y"], 85, 90) 
    alive = []
    civilians = 0
    for car in game["cars"]:
        if car["dead"] == False:
            alive.append(car)
            if car["police"] == False:
                civilians = civilians + 1
    game["cars"] = alive
    while civilians < CAR_COUNT:
        world.make_car()
        civilians = civilians + 1
    ensure_quest_car()  

    # звук двигателя
    if p["car"] is not None:
        game["engine_timer"] = game["engine_timer"] - dt
        if game["engine_timer"] <= 0:
            sound.play("engine")
            game["engine_timer"] = 0.2


def update_npcs(dt):
    p = game["player"]
    for npc in game["npcs"]:
        npc["flee"] = npc["flee"] - dt
        speed = npc["speed"]
        move_angle = None
        d_player = world.distance(npc["x"], npc["y"], p["x"], p["y"])
        dodge = None
        for car in game["cars"]:
            if abs(car["speed"]) < 60:
                continue
            heading = car["angle"]
            if car["speed"] < 0:
                heading = heading + math.pi
            dx = npc["x"] - car["x"]
            dy = npc["y"] - car["y"]
            ahead = dx * math.cos(heading) + dy * math.sin(heading)
            side = -dx * math.sin(heading) + dy * math.cos(heading)
            if ahead > 0 and ahead < 130 and abs(side) < 32:
                if side >= 0:
                    dodge = heading + math.pi / 2
                else:
                    dodge = heading - math.pi / 2
                break

        if dodge is not None:
            move_angle = dodge
            speed = 150
        elif npc["fight"] > 0:
            npc["fight"] = npc["fight"] - dt
            angle = math.atan2(p["y"] - npc["y"], p["x"] - npc["x"])
            npc["angle"] = angle
            if d_player > 250:
                move_angle = angle
                speed = 70
            elif d_player < 120:
                move_angle = angle + math.pi
                speed = 70
            npc["shoot_timer"] = npc["shoot_timer"] - dt
            if npc["shoot_timer"] <= 0 and d_player < 400 and world.can_see(npc["x"], npc["y"], p["x"], p["y"]):
                npc["shoot_timer"] = random.uniform(0.8, 1.2)
                b = angle + random.uniform(-0.15, 0.15)
                bullet = {"x": npc["x"], "y": npc["y"], "vx": math.cos(b) * 450, "vy": math.sin(b) * 450,
                          "life": 1, "mine": False, "damage": 5}
                game["bullets"].append(bullet)
                sound.play("cop")
        elif npc["call"] > 0:
            npc["call"] = npc["call"] - dt
            npc["angle"] = math.atan2(p["y"] - npc["y"], p["x"] - npc["x"])
            if npc["call"] <= 0:
                call_police(npc)

        elif npc["flee"] > 0:
            move_angle = math.atan2(npc["y"] - npc["fear_y"], npc["x"] - npc["fear_x"])
            speed = 140

        elif p["car"] is None and p["weapon"] != "knife" and npc["brave"] == False and d_player < 130 \
                and world.can_see(npc["x"], npc["y"], p["x"], p["y"]):
            move_angle = math.atan2(npc["y"] - p["y"], npc["x"] - p["x"])
            speed = 90
        else:
            if npc["idle"] > 0:
                npc["idle"] = npc["idle"] - dt
            else:
                if npc["dest"] is None:
                    pick_destination(npc)
                    if npc["dest"] is None:
                        npc["idle"] = 1
                if npc["dest"] is not None:
                    dd = world.distance(npc["x"], npc["y"], npc["dest"][0], npc["dest"][1])
                    if dd < 25 or npc["stuck"] > 3:
                        npc["dest"] = None
                        npc["idle"] = random.uniform(1, 6)
                        npc["stuck"] = 0
                    else:
                        move_angle = math.atan2(npc["dest"][1] - npc["y"], npc["dest"][0] - npc["x"])
        if move_angle is not None:
            a = move_angle + npc["side"]
            old_x = npc["x"]
            old_y = npc["y"]
            world.move(npc, math.cos(a) * speed * dt, math.sin(a) * speed * dt, 9)
            moved = world.distance(old_x, old_y, npc["x"], npc["y"])
            if moved < speed * dt * 0.3:
                if npc["side_timer"] <= 0:
                    if random.random() < 0.5:
                        npc["side"] = 1.3
                    else:
                        npc["side"] = -1.3
                    npc["side_timer"] = 0.7
                npc["stuck"] = npc["stuck"] + dt
            else:
                npc["stuck"] = max(0, npc["stuck"] - dt)
            if npc["fight"] <= 0:
                npc["angle"] = move_angle
        npc["side_timer"] = npc["side_timer"] - dt
        if npc["side_timer"] <= 0:
            npc["side"] = 0

    alive = []
    for npc in game["npcs"]:
        if npc["dead"] == False:
            alive.append(npc)
    game["npcs"] = alive
    while len(game["npcs"]) < NPC_COUNT:
        world.make_npc()


def spawn_police_cars(dt):
    stars = int(math.ceil(game["wanted"]))
    want = 0
    if stars >= 2:
        want = min(3, stars - 1)
    game["police_timer"] = game["police_timer"] - dt
    if len(active_police_cars()) < want and game["police_timer"] < 0 and (game["seen"] or game["search_timer"] < 4):
        game["police_timer"] = 4
        spot = world.road_spawn(700)
        if spot is not None:
            world.make_police_car(spot[0], spot[1], spot[2], spot[3])


def update_cops(dt):
    p = game["player"]
    info = levels[game["level"]]
    spawn_police_cars(dt)
    want = 0
    if game["wanted"] > 0:
        want = int(math.ceil(game["wanted"]) * info["cop_count"])
    game["cop_timer"] = game["cop_timer"] - dt
    if len(game["cops"]) < want and game["cop_timer"] < 0 and (game["seen"] or game["search_timer"] < 4):
        game["cop_timer"] = 1.5
        angle = random.uniform(0, 7)
        dist = random.uniform(550, 800)
        x = p["x"] + math.cos(angle) * dist
        y = p["y"] + math.sin(angle) * dist
        if world.is_wall(x, y, 10) == False:
            world.make_cop(x, y)

    seen = False
    for cop in game["cops"]:
        d = world.distance(p["x"], p["y"], cop["x"], cop["y"])
        if d > 1400:
            cop["dead"] = True
        if game["wanted"] <= 0 and d > 450:
            cop["dead"] = True

        cop["sees"] = d < 500 and world.can_see(cop["x"], cop["y"], p["x"], p["y"])
        if cop["sees"]:
            seen = True
            tx = p["x"]
            ty = p["y"]
            stop_dist = 200
        else:
            tx = game["last_seen"][0]
            ty = game["last_seen"][1]
            stop_dist = 40
        angle = math.atan2(ty - cop["y"], tx - cop["x"])
        cop["angle"] = angle

        if world.distance(cop["x"], cop["y"], tx, ty) > stop_dist:
            speed = info["cop_speed"]
            old_x = cop["x"]
            old_y = cop["y"]
            world.move(cop, math.cos(angle + cop["side"]) * speed * dt,
                       math.sin(angle + cop["side"]) * speed * dt, 9)
            if world.distance(old_x, old_y, cop["x"], cop["y"]) < speed * dt * 0.3:
                if random.random() < 0.5:
                    cop["side"] = 1.3
                else:
                    cop["side"] = -1.3
                cop["side_timer"] = 0.7
        cop["side_timer"] = cop["side_timer"] - dt
        if cop["side_timer"] <= 0:
            cop["side"] = 0
        cop["shoot_timer"] = cop["shoot_timer"] - dt
        if cop["sees"] and d < 380 and game["wanted"] > 0 and cop["shoot_timer"] <= 0:
            cop["shoot_timer"] = random.uniform(0.7, 1.3)
            b = math.atan2(p["y"] - cop["y"], p["x"] - cop["x"]) + random.uniform(-0.125, 0.125)
            bullet = {"x": cop["x"], "y": cop["y"], "vx": math.cos(b) * 480, "vy": math.sin(b) * 480,
                      "life": 1, "mine": False, "damage": info["cop_damage"]}
            game["bullets"].append(bullet)
            sound.play("cop")

    for car in police_cars():
        if car["sees"]:
            seen = True
    game["seen"] = seen
    if seen:
        game["last_seen"] = (p["x"], p["y"])

    alive = []
    for cop in game["cops"]:
        if cop["dead"] == False:
            alive.append(cop)
    game["cops"] = alive
    game["siren_timer"] = game["siren_timer"] - dt
    if game["wanted"] > 0 and (len(game["cops"]) > 0 or len(police_cars()) > 0) and game["siren_timer"] < 0:
        game["siren_timer"] = 0.4
        if int(game["time"] * 2.5) % 2 == 0:
            sound.play("siren1")
        else:
            sound.play("siren2")


def update_wanted(dt):
    if game["wanted"] <= 0:
        game["search_timer"] = 0
        return
    if game["seen"]:
        game["search_timer"] = 0
    else:
        game["search_timer"] = game["search_timer"] + dt
        if game["search_timer"] > levels[game["level"]]["lose_time"]:
            game["wanted"] = game["wanted"] - dt / 4 
            if game["wanted"] < 0:
                game["wanted"] = 0


def update_garage(dt):
    game["garage_timer"] = game["garage_timer"] - dt
    p = game["player"]
    car = p["car"]
    if car is None or game["garage_timer"] > 0:
        return
    if world.distance(car["x"], car["y"], GARAGE_X, GARAGE_Y) > GARAGE_RADIUS:
        return
    game["garage_timer"] = 4
    if game["wanted"] > 0:
        if game["seen"]:
            show_message("Копы рядом - гараж закрыт!", 3)
        elif p["money"] < GARAGE_PRICE:
            show_message("Покраска стоит ₸" + str(GARAGE_PRICE) + " - не хватает денег", 3)
        else:
            p["money"] = p["money"] - GARAGE_PRICE
            game["wanted"] = 0
            car["hp"] = car["max_hp"]
            if car["quest"] == False:
                car["color"] = random.choice(world.car_colors)
            show_message("Машину перекрасили - розыск снят!", 3.5)
            sound.play("cash")
    elif car["hp"] < car["max_hp"] and p["money"] >= 50:
        p["money"] = p["money"] - 50
        car["hp"] = car["max_hp"]
        show_message("Машина отремонтирована (-50₸)", 3)
        sound.play("cash")


def update_bullets(dt):
    p = game["player"]
    for b in game["bullets"]:
        b["x"] = b["x"] + b["vx"] * dt
        b["y"] = b["y"] + b["vy"] * dt
        b["life"] = b["life"] - dt
        if world.is_wall(b["x"], b["y"], 0):
            b["life"] = 0
            continue
        if b["mine"]:
            for npc in game["npcs"]:
                if npc["dead"] == False and world.distance(npc["x"], npc["y"], b["x"], b["y"]) < 11:
                    hurt_npc(npc, b["damage"])
                    b["life"] = 0
                    break
            if b["life"] > 0:
                for cop in game["cops"]:
                    if cop["dead"] == False and world.distance(cop["x"], cop["y"], b["x"], b["y"]) < 11:
                        hurt_cop(cop, b["damage"])
                        b["life"] = 0
                        break
            if b["life"] > 0:
                for car in game["cars"]:
                    if car["dead"] == False and car is not p["car"] and bullet_hits_car(b, car):
                        hurt_car(car, b["damage"])
                        b["life"] = 0
                        break
        else:
            if p["car"] is not None:
                hit_size = 18
            else:
                hit_size = 11
            if game["mode"] == "play" and world.distance(p["x"], p["y"], b["x"], b["y"]) < hit_size:
                hurt_player(b["damage"])
                b["life"] = 0

    for b in game["bullets"]:
        if b["life"] <= 0 and b.get("explode", 0) > 0:
            explode(b["x"], b["y"], b["explode"], b["blast"])

    alive = []
    for b in game["bullets"]:
        if b["life"] > 0:
            alive.append(b)
    game["bullets"] = alive


def update(dt):
    game["time"] = game["time"] + dt
    game["crime_timer"] = game["crime_timer"] + dt
    game["shoot_timer"] = game["shoot_timer"] - dt
    game["save_timer"] = game["save_timer"] + dt
    game["message_timer"] = game["message_timer"] - dt
    if game["save_timer"] > 30:
        game["save_timer"] = 0
        save_game(False)

    update_player(dt)
    update_cars(dt)
    update_npcs(dt)
    update_cops(dt)
    update_wanted(dt)
    update_garage(dt)
    update_bullets(dt)
    update_blood(dt)
    update_giver()
    update_effects(dt)

    alive = []
    for t in game["texts"]:
        t["time"] = t["time"] - dt
        t["y"] = t["y"] - 30 * dt
        if t["time"] > 0:
            alive.append(t)
    game["texts"] = alive
