import random
import pygame
from config import TILE_SIZE

# algo recursive backtracker pour generer le labyrinthe
def generate_maze(w, h):
    # je remplis tout de murs au debut (1)
    grid = [[1 for _ in range(w)] for _ in range(h)]
    
    def carve(cx, cy):
        # je melange les directions pour que ce soit aleatoire
        dirs = [(0,-2), (0,2), (-2,0), (2,0)]
        random.shuffle(dirs)
        
        for dx, dy in dirs:
            nx, ny = cx+dx, cy+dy
            # si je suis dans la grille et que c'est un mur
            if 0<=nx<w and 0<=ny<h and grid[ny][nx] == 1:
                grid[cy+dy//2][cx+dx//2] = 0 # je casse le mur entre les deux
                grid[ny][nx] = 0             # je casse le mur cible
                carve(nx, ny) # je continue de creuser
                
    # je commence en haut a gauche
    carve(1, 1)
    
    # ici je transforme la grille en rectangles pygame
    walls = []
    for y in range(h):
        for x in range(w):
            if grid[y][x] == 1:
                walls.append(pygame.Rect(x*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE))
                
    return walls, (TILE_SIZE, TILE_SIZE)
