import pygame

# ici je definis la taille de la fenetre
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
# la taille des cases du jeu
TILE_SIZE = 60
FPS = 60

# la configuration des niveaux du jeu
# niveau 1 : 2 cartes, 90 secondes
# niveau 2 : 3 cartes, 70 secondes
# niveau 3 : 1 carte, 50 secondes
LEVELS_CONFIG = [
    {"cards": 2, "time": 90, "label": "NIVEAU 1"},
    {"cards": 3, "time": 70, "label": "NIVEAU 2"},
    {"cards": 1, "time": 50, "label": "NIVEAU FINAL"}
]

# les etats du jeu pour savoir ou on en est
COVER_STATE = 0  
GAME_STATE = 1
PAUSE_STATE = 2
TRANSITION_STATE = 3
LEVEL_WIN_STATE = 4 # j'ai ajoute ca pour l'ecran de victoire intermediaire

# palette de couleurs style western
COLOR_FLOOR = (235, 180, 100)
COLOR_DUST = (210, 160, 80)
# couleurs des murs de la prison
COLOR_WALL = (100, 110, 130)
COLOR_WALL_TOP = (120, 130, 150)
COLOR_DALTON = (255, 220, 0)
# couleurs diverses
COLOR_STRIPES = (20, 20, 20)
COLOR_DOOR_WOOD = (139, 69, 19)
COLOR_VOID = (20, 10, 5)
COLOR_DOOR_LOCKED = (200, 50, 50)
COLOR_DOOR_OPEN = (50, 200, 50)
COLOR_KEY = (0, 255, 255)
COLOR_TEXT = (255, 255, 255)

# couleurs pour l'interface et les menus
COLOR_BTN_NORMAL = (100, 100, 100)
COLOR_BTN_HOVER = (150, 150, 150)
COLOR_BTN_TEXT = (255, 255, 255)
COLOR_PAUSE_OVERLAY = (0, 0, 0, 150)
# couleurs pour la page de garde technique
COLOR_BLUEPRINT_BG = (40, 60, 100)
COLOR_BLUEPRINT_LINES = (100, 150, 200)
COLOR_ANNOTATION = (255, 255, 255)
