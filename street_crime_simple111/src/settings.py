import os
import pygame
WIDTH = 1920
HEIGHT = 1100
BLOCK = 300
BLOCKS = 10
WORLD = BLOCK * BLOCKS

CAR_COUNT = 22 
NPC_COUNT = 50 


ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")
INTRO_DIR = os.path.join(ASSETS_DIR, "intro")
SAVE_FILE = os.path.join(ROOT_DIR, "save.json")
SHOW_INTRO = True 
INTRO_IMAGE_TIME = 3.0 
INTRO_VOLUME = 0.7 

ORANGE = (255, 159, 28)
WHITE = (241, 237, 228)

weapons = {
    "knife": {"name": "Нож", "info": "ближний бой, бесплатно", "type": "melee", "delay": 0.4,
              "damage": 30, "range": 42, "bullets": 0, "spread": 0, "speed": 0,
              "price": 0, "pack": 0, "pack_price": 0, "drop": 0, "sound": "slash"},
    "pistol": {"name": "Пистолет", "info": "точный, средний урон", "type": "gun", "delay": 0.35,
               "damage": 25, "bullets": 1, "spread": 0.03, "speed": 700,
               "price": 150, "pack": 30, "pack_price": 60, "drop": 10, "sound": "shoot"},
    "smg": {"name": "Автомат", "info": "быстрая очередь", "type": "gun", "delay": 0.09,
            "damage": 14, "bullets": 1, "spread": 0.1, "speed": 800,
            "price": 600, "pack": 90, "pack_price": 120, "drop": 25, "sound": "shoot"},
    "shotgun": {"name": "Дробовик", "info": "картечь, бьёт вблизи", "type": "gun", "delay": 0.8,
                "damage": 16, "bullets": 6, "spread": 0.28, "speed": 650,
                "price": 900, "pack": 12, "pack_price": 100, "drop": 4, "sound": "shotgun"},
    "minigun": {"name": "Миниган", "info": "шквал огня", "type": "gun", "delay": 0.04,
                "damage": 10, "bullets": 1, "spread": 0.12, "speed": 1000,
                "price": 3500, "pack": 300, "pack_price": 300, "drop": 40, "sound": "mini"},
    "rpg": {"name": "РПГ", "info": "ракета, взрыв по площади", "type": "rocket", "delay": 1.2,
            "damage": 40, "bullets": 1, "spread": 0, "speed": 450, "radius": 110, "blast": 130,
            "price": 2000, "pack": 4, "pack_price": 400, "drop": 1, "sound": "rocket"},
}

weapon_order = ["knife", "pistol", "smg", "shotgun", "minigun", "rpg"]
MAX_AMMO = 999

levels = {
    "easy": {"name": "Лёгкий", "hp": 150, "cop_damage": 4, "cop_speed": 95, "cop_count": 1, "decay": 0.08, "lose_time": 5},
    "normal": {"name": "Средний", "hp": 100, "cop_damage": 7, "cop_speed": 120, "cop_count": 1.6, "decay": 0.05, "lose_time": 8},
    "hard": {"name": "Сложный", "hp": 80, "cop_damage": 11, "cop_speed": 145, "cop_count": 2.4, "decay": 0.03, "lose_time": 12},
}

car_types = {
    "sedan": {"length": 40, "width": 22, "max_speed": 340, "accel": 260, "turn": 2.4, "hp": 100, "radius": 17},
    "sports": {"length": 42, "width": 20, "max_speed": 420, "accel": 340, "turn": 2.7, "hp": 80, "radius": 17},
    "van": {"length": 50, "width": 26, "max_speed": 260, "accel": 190, "turn": 1.9, "hp": 150, "radius": 20},
    "taxi": {"length": 40, "width": 22, "max_speed": 340, "accel": 260, "turn": 2.4, "hp": 100, "radius": 17},
    "police": {"length": 42, "width": 22, "max_speed": 380, "accel": 300, "turn": 2.5, "hp": 140, "radius": 18},
}
LANE = 15
GARAGE_X = BLOCK * 7 + 45
GARAGE_Y = BLOCK * 3 + 150
GARAGE_RADIUS = 45
GARAGE_PRICE = 200
HOSPITAL_BLOCK = (3, 5)
HOSPITAL_X = 3 * BLOCK + 195
HOSPITAL_Y = 5 * BLOCK + 318
HOSPITAL_RADIUS = 45

building_colors = [(122, 92, 88), (92, 107, 122), (110, 122, 92),
                   (122, 110, 138), (138, 122, 92), (92, 122, 116)]

skin_tones = [(235, 190, 150), (210, 160, 120), (170, 120, 85), (120, 80, 55)]
hair_colors = [(40, 30, 25), (90, 60, 35), (200, 170, 80), (130, 130, 130), (160, 50, 30)]
KEY_W = pygame.KSCAN_W
KEY_A = pygame.KSCAN_A
KEY_S = pygame.KSCAN_S
KEY_D = pygame.KSCAN_D
KEY_E = pygame.KSCAN_E
KEY_F = pygame.KSCAN_F
KEY_M = pygame.KSCAN_M
KEY_Q = pygame.KSCAN_Q
KEY_UP = pygame.KSCAN_UP
KEY_DOWN = pygame.KSCAN_DOWN
KEY_LEFT = pygame.KSCAN_LEFT
KEY_RIGHT = pygame.KSCAN_RIGHT
KEY_SPACE = pygame.KSCAN_SPACE
KEY_1 = pygame.KSCAN_1
KEY_2 = pygame.KSCAN_2
KEY_3 = pygame.KSCAN_3
KEY_4 = pygame.KSCAN_4
KEY_5 = pygame.KSCAN_5
KEY_6 = pygame.KSCAN_6
KEY_B = pygame.KSCAN_B
KEY_H = pygame.KSCAN_H
weapon_keys = [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6]
BLOOD_TIME = 10
quests = [
    {"type": "steal", "reward": 300},               
    {"type": "rob", "goal": 10, "reward": 500},   
    {"type": "kill", "goal": 30, "reward": 1000},  
]

quest_colors = [
    ("красную", (200, 40, 40)),
    ("синюю", (40, 90, 200)),
    ("жёлтую", (235, 205, 40)),
    ("белую", (235, 235, 235)),
]


game = {
    "mode": "menu",  
    "keys": [],              
    "mouse_down": False,     
    "weapon_choice": "pistol",
    "level_choice": "normal",
    "message": "",
    "message_timer": 0,
    "texts": [],
}
