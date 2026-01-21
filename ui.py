import pygame
from config import *

# j'ai cree une classe pour gerer les boutons facilement
class Button:
    def __init__(self, x, y, width, height, text, font):
        # ici je definis le rectangle du bouton
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        # savoir si la souris est dessus
        self.is_hovered = False

    def update(self, mouse_pos):
        # je verifie si la position de la souris touche le rectangle
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, surface):
        # je change la couleur si on passe la souris
        color = COLOR_BTN_HOVER if self.is_hovered else COLOR_BTN_NORMAL
        
        # dessin du fond du bouton
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        # dessin du contour noir
        pygame.draw.rect(surface, (0,0,0), self.rect, 3, border_radius=10)
        
        # ici je centre le texte dans le bouton
        txt_surf = self.font.render(self.text, True, COLOR_BTN_TEXT)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def is_clicked(self, event):
        # detection du clic gauche
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered:
                return True
        return False
