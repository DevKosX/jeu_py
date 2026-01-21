import pygame
import math
from config import *

# classe pour gerer joe dalton
class Player:
    def __init__(self, x, y):
        # hitbox un peu plus petite que 60 pour passer les portes
        self.rect = pygame.Rect(x, y, 30, 30)
        self.speed = 6
        self.frame = 0 
        self.dir = 1 
        self.bob_y = 0 

    def move(self, dx, dy, walls):
        # deplacement sur l'axe x
        self.rect.x += dx
        for w in walls:
            if self.rect.colliderect(w):
                # collision a droite ou gauche
                if dx > 0: self.rect.right = w.left
                if dx < 0: self.rect.left = w.right
        
        # deplacement sur l'axe y
        self.rect.y += dy
        for w in walls:
            if self.rect.colliderect(w):
                # collision en haut ou bas
                if dy > 0: self.rect.bottom = w.top
                if dy < 0: self.rect.top = w.bottom
        
        # gestion de l'animation de marche
        if dx != 0 or dy != 0:
            self.frame += 0.3
            # effet de sautillement cartoon
            self.bob_y = math.sin(self.frame) * 4
            # direction du regard
            if dx != 0: self.dir = 1 if dx > 0 else -1
        else:
            # reset animation si a l'arret
            self.frame = 0
            self.bob_y = 0

    def draw(self, surface, cam):
        # position relative camera
        rx = self.rect.x + cam.offset_x
        ry = self.rect.y + cam.offset_y + self.bob_y
        
        # ombre semi transparente au sol
        shadow_surf = pygame.Surface((34, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 80), (0, 0, 34, 12))
        surface.blit(shadow_surf, (rx - 2, ry + 35 - self.bob_y))

        # animation des jambes
        leg_amp = 8
        cx, by = rx + 15, ry + 30
        leg_l = math.sin(self.frame) * leg_amp if self.frame > 0 else 0
        leg_r = math.sin(self.frame + 3.14) * leg_amp if self.frame > 0 else 0
        pygame.draw.line(surface, (0,0,0), (cx-4, by-5), (cx-4+leg_l, by+10), 6)
        pygame.draw.line(surface, (0,0,0), (cx+4, by-5), (cx+4+leg_r, by+10), 6)

        # corps jaune
        pygame.draw.rect(surface, COLOR_DALTON, (rx, ry, 30, 30))
        pygame.draw.rect(surface, (0,0,0), (rx, ry, 30, 30), 3)
        # rayures noires pyjama
        for i in range(int(ry)+6, int(ry)+28, 8):
            pygame.draw.line(surface, COLOR_STRIPES, (rx+3, i), (rx+27, i), 4)

        # tete et visage
        off = 6 * self.dir
        pygame.draw.circle(surface, (255, 200, 160), (rx+15, ry-5), 14)
        pygame.draw.circle(surface, (0,0,0), (rx+15, ry-5), 14, 2)
        
        # gros nez et oeil
        pygame.draw.circle(surface, (240, 180, 140), (rx+15+off, ry-2), 6) 
        pygame.draw.circle(surface, (0,0,0), (rx+15+off, ry-2), 6, 1)
        pygame.draw.circle(surface, (255,255,255), (rx+15+(2*self.dir), ry-8), 5) 
        pygame.draw.circle(surface, (0,0,0), (rx+15+(2*self.dir), ry-8), 1)

        # chapeau
        pygame.draw.rect(surface, (20,20,20), (rx-5, ry-18, 40, 8))
        pygame.draw.rect(surface, (20,20,20), (rx+2, ry-28, 26, 12))
