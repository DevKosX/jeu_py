from config import SCREEN_WIDTH, SCREEN_HEIGHT

# classe camera pour scroller la map
class Camera:
    def __init__(self):
        # decalage x et y
        self.offset_x = 0
        self.offset_y = 0
    
    def update(self, target):
        # ici je calcule le centre de l'ecran par rapport au joueur
        target_x = -target.rect.centerx + SCREEN_WIDTH // 2
        target_y = -target.rect.centery + SCREEN_HEIGHT // 2
        
        # j'applique un lissage pour que ce soit fluide (lerp)
        self.offset_x += (target_x - self.offset_x) * 0.1
        self.offset_y += (target_y - self.offset_y) * 0.1
