import pygame
import math
from config import *

# classe pour dessiner les murs en 2.5d
class WallRenderer:
    @staticmethod
    def draw(surface, rect, cam):
        # on calcule la position par rapport a la camera
        dest = rect.move(cam.offset_x, cam.offset_y)
        # optimisation : si c'est hors ecran je dessine pas
        if not dest.colliderect(pygame.Rect(0,0,SCREEN_WIDTH, SCREEN_HEIGHT)): return
        
        # face du mur
        pygame.draw.rect(surface, COLOR_WALL, dest)
        # dessus du mur pour l'effet 3d
        pygame.draw.rect(surface, COLOR_WALL_TOP, (dest.x, dest.y, dest.width, 10))
        # contour noir pour le style bd
        pygame.draw.rect(surface, (0,0,0), dest, 3)

# classe pour les cartes d'acces
class KeyCard:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x+15, y+15, 30, 20)
        self.collected = False
        self.anim = 0

    def draw(self, surf, cam):
        # si elle est ramassee on la dessine plus
        if self.collected: return
        self.anim += 0.1
        # petite animation de flottement avec sinus
        dy = math.sin(self.anim) * 5
        dest = self.rect.move(cam.offset_x, cam.offset_y + dy)
        
        # dessin de la carte
        pygame.draw.rect(surf, COLOR_KEY, dest, border_radius=5)
        pygame.draw.rect(surf, (255,255,255), (dest.x+5, dest.y+5, 20, 10))
        pygame.draw.rect(surf, (0,0,0), dest, 2)

# la porte de la phase 1 (cellule)
class Door:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        self.open = False
        
    def draw(self, surf, cam):
        dest = self.rect.move(cam.offset_x, cam.offset_y)
        if not self.open:
            # porte rouge fermee
            pygame.draw.rect(surf, COLOR_DOOR_LOCKED, dest)
            pygame.draw.rect(surf, (0,0,0), dest, 3)
            pygame.draw.line(surf, (0,0,0), (dest.x, dest.y), (dest.right, dest.bottom), 3)

# la grande porte de sortie du labyrinthe
class ExitDoor:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        self.anim = 0
        
    def draw(self, surf, cam):
        dest = self.rect.move(cam.offset_x, cam.offset_y)
        self.anim += 0.2
        
        # le trou noir vers la liberte
        pygame.draw.rect(surf, COLOR_VOID, dest)
        
        # portes en bois ouvertes sur les cotes
        p_left = pygame.Rect(dest.x - 10, dest.y, 15, dest.height)
        pygame.draw.rect(surf, COLOR_DOOR_WOOD, p_left)
        pygame.draw.rect(surf, (0,0,0), p_left, 2)
        
        p_right = pygame.Rect(dest.right - 5, dest.y, 15, dest.height)
        pygame.draw.rect(surf, COLOR_DOOR_WOOD, p_right)
        pygame.draw.rect(surf, (0,0,0), p_right, 2)
        
        # panneau sortie au dessus
        sign_rect = pygame.Rect(dest.x - 10, dest.y - 30, dest.width + 20, 25)
        pygame.draw.rect(surf, (200, 200, 200), sign_rect)
        pygame.draw.rect(surf, (0,0,0), sign_rect, 2)
        # texte gribouille
        pygame.draw.line(surf, (200,0,0), (sign_rect.x+5, sign_rect.centery), (sign_rect.right-5, sign_rect.centery), 4)

        # la fleche qui rebondit pour indiquer la sortie
        arrow_y = dest.y - 50 + math.sin(self.anim)*10
        center_x = dest.centerx
        pygame.draw.polygon(surf, (0, 255, 0), [
            (center_x, arrow_y + 20), (center_x - 15, arrow_y), (center_x + 15, arrow_y)
        ])
        pygame.draw.polygon(surf, (0, 0, 0), [
            (center_x, arrow_y + 20), (center_x - 15, arrow_y), (center_x + 15, arrow_y)
        ], 2)
