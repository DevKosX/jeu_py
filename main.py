import pygame
import sys
import numpy as np
import math
from config import *
from camera import Camera
from player import Player
from game_objects import WallRenderer, KeyCard, Door, ExitDoor
from maze_gen import generate_maze
from ui import Button

# --- PAGE DE GARDE TECHNIQUE ---
def draw_cover_page(surface, time):
    # dessin du fond bleu architecte
    w, h = surface.get_width(), surface.get_height()
    surface.fill(COLOR_BLUEPRINT_BG)
    
    # je dessine la grille millimetree
    for x in range(0, w, 40):
        pygame.draw.line(surface, COLOR_BLUEPRINT_LINES, (x, 0), (x, h), 1)
    for y in range(0, h, 40):
        pygame.draw.line(surface, COLOR_BLUEPRINT_LINES, (0, y), (w, y), 1)

    # le titre du projet
    font_title = pygame.font.SysFont("impact", 80)
    font_sub = pygame.font.SysFont("monospace", 20)
    title = font_title.render("DALTON ESCAPE", True, COLOR_DALTON)
    subtitle = font_sub.render("PROJET R506 - ARCHITECTURE MULTI-NIVEAUX", True, (200, 200, 200))
    surface.blit(title, (w//2 - title.get_width()//2, 50))
    surface.blit(subtitle, (w//2 - subtitle.get_width()//2, 140))

    # ici je dessine les daltons avec une echelle qui grandit
    scales = [1.0, 1.2, 1.4, 1.6]
    names = ["JOE", "WILLIAM", "JACK", "AVERELL"]
    start_x = w // 2 - 250
    base_y = h - 150
    
    for i, scale in enumerate(scales):
        char_w = 80
        char_h = 120 * scale # transformation affine k
        x = start_x + i * 150
        y = base_y - char_h
        
        # dessin du corps
        pygame.draw.rect(surface, COLOR_DALTON, (x, y, char_w, char_h))
        pygame.draw.rect(surface, (0,0,0), (x, y, char_w, char_h), 2)
        
        # dessin tete
        head_r = int(25 * scale)
        pygame.draw.circle(surface, (255, 200, 160), (x + char_w//2, int(y - head_r + 5)), head_r)
        
        # les annotations techniques pour le prof
        lbl_name = font_sub.render(f"{names[i]}", True, COLOR_ANNOTATION)
        lbl_scale = font_sub.render(f"k={scale:.1f}", True, (0, 255, 255))
        surface.blit(lbl_name, (x, base_y + 10))
        surface.blit(lbl_scale, (x, base_y + 35))
        
    # bouton start qui clignote
    alpha = abs(math.sin(time * 0.005)) * 255
    start_txt = font_title.render("PRESS SPACE TO START", True, (255, 255, 255))
    start_txt.set_alpha(int(alpha))
    surface.blit(start_txt, (w//2 - start_txt.get_width()//2, h//2))

# fonction pour creer l'image du dezoom
def create_maze_preview(walls, width_tiles, height_tiles, start_pos, goal_rect):
    w_px = width_tiles * TILE_SIZE
    h_px = height_tiles * TILE_SIZE
    surf = pygame.Surface((w_px, h_px))
    surf.fill(COLOR_FLOOR)
    
    for i in range(0, w_px, 100):
        for j in range(0, h_px, 100):
            pygame.draw.circle(surf, COLOR_DUST, (i, j), 4)

    for wall in walls:
        pygame.draw.rect(surf, COLOR_WALL, wall)
        pygame.draw.rect(surf, (0,0,0), wall, 2)

    pygame.draw.circle(surf, (0, 255, 0), (start_pos[0]+30, start_pos[1]+30), 40)
    pygame.draw.rect(surf, (255, 0, 0), goal_rect)
    return surf

# --- MAIN ---
def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("DALTON ESCAPE: LEVELS")
    clock = pygame.time.Clock()
    
    font_ui = pygame.font.SysFont("comicsansms", 24, bold=True)
    font_timer = pygame.font.SysFont("impact", 60)
    font_count = pygame.font.SysFont("impact", 150)
    font_btn = pygame.font.SysFont("impact", 30)
    
    # je commence sur la page de garde
    game_state = COVER_STATE
    
    # boutons pause
    btn_pause = Button(SCREEN_WIDTH - 110, 10, 100, 40, "PAUSE", font_ui)
    btn_resume = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 - 30, 200, 60, "REPRENDRE", font_btn)
    pause_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    pause_overlay.fill(COLOR_PAUSE_OVERLAY)

    # variables globales
    phase = 1
    player = None
    cam = Camera()
    walls = []
    keys = []
    door_rect = None
    door_open = False
    keys_count = 0
    start_time_maze = 0
    exit_door_obj = None
    goal_rect = pygame.Rect(0,0,0,0)
    result_text = ""
    time_limit_current = 90
    
    # variable de niveau
    current_level_idx = 0 
    
    # transition
    maze_preview_surf = None
    trans_start_time = 0
    TRANSITION_DURATION_ZOOM_OUT = 2000 
    TRANSITION_DURATION_HOLD = 10000 
    TRANSITION_DURATION_ZOOM_IN = 2000  

    # fonction pour lancer ou relancer un niveau
    def start_level():
        nonlocal phase, player, walls, keys, door_rect, door_open, keys_count, result_text, time_limit_current
        
        # je recupere la config du niveau actuel
        level_data = LEVELS_CONFIG[current_level_idx]
        cards_needed = level_data["cards"]
        time_limit_current = level_data["time"]
        
        phase = 1
        result_text = ""
        keys_count = 0
        door_open = False
        
        # creation de la salle d'acces
        walls = []
        for x in range(14):
            walls.append(pygame.Rect(x*TILE_SIZE, 0, TILE_SIZE, TILE_SIZE))
            walls.append(pygame.Rect(x*TILE_SIZE, 11*TILE_SIZE, TILE_SIZE, TILE_SIZE))
        for y in range(12):
            walls.append(pygame.Rect(0, y*TILE_SIZE, TILE_SIZE, TILE_SIZE))
            walls.append(pygame.Rect(13*TILE_SIZE, y*TILE_SIZE, TILE_SIZE, TILE_SIZE))
        
        player = Player(2*TILE_SIZE, 5*TILE_SIZE)
        
        # placement des cartes selon le niveau
        keys = []
        # je place les cles a des endroits un peu aleatoires mais fixes
        positions = [(2,2), (10,9), (10,2), (2,9)]
        for i in range(cards_needed):
            pos = positions[i % len(positions)]
            keys.append(KeyCard(pos[0]*TILE_SIZE, pos[1]*TILE_SIZE))
            
        door_rect = pygame.Rect(6*TILE_SIZE, 0, TILE_SIZE, TILE_SIZE)
        walls = [w for w in walls if not w.colliderect(door_rect)]
    
    # on commence au niveau 0
    start_level()

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        current_time = pygame.time.get_ticks()
        clock.tick(FPS)
        
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT: running = False

        # --- PAGE DE GARDE ---
        if game_state == COVER_STATE:
            draw_cover_page(screen, current_time)
            for e in events:
                if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                    game_state = GAME_STATE
                    current_level_idx = 0
                    start_level()

        # --- JEU ---
        elif game_state == GAME_STATE:
            btn_pause.update(mouse_pos)
            for e in events:
                if btn_pause.is_clicked(e):
                    game_state = PAUSE_STATE

            keys_p = pygame.key.get_pressed()
            dx, dy = 0, 0
            if keys_p[pygame.K_LEFT]: dx = -player.speed
            if keys_p[pygame.K_RIGHT]: dx = player.speed
            if keys_p[pygame.K_UP]: dy = -player.speed
            if keys_p[pygame.K_DOWN]: dy = player.speed
            
            if result_text == "":
                walls_col = walls[:]
                if phase == 1 and not door_open: walls_col.append(door_rect)
                player.move(dx, dy, walls_col)
                cam.update(player)
                
                # logique phase 1 : salle d'acces
                if phase == 1:
                    level_data = LEVELS_CONFIG[current_level_idx]
                    cards_needed = level_data["cards"]
                    
                    for k in keys:
                        if not k.collected and player.rect.colliderect(k.rect):
                            k.collected = True
                            keys_count += 1
                    
                    if keys_count == cards_needed: door_open = True
                    
                    # passage de la porte vers le labyrinthe
                    if door_open and player.rect.y < door_rect.y:
                        MAZE_SIZE = 45
                        walls, start = generate_maze(MAZE_SIZE, MAZE_SIZE)
                        player.rect.topleft = start
                        goal_pos = ((MAZE_SIZE-1)*TILE_SIZE, (MAZE_SIZE-1)*TILE_SIZE)
                        goal_rect = pygame.Rect(goal_pos[0], goal_pos[1], TILE_SIZE, TILE_SIZE)
                        
                        # je casse les murs autour de la sortie pour etre sur
                        safe_zone = [goal_rect, pygame.Rect(goal_pos[0]-TILE_SIZE, goal_pos[1], TILE_SIZE, TILE_SIZE), pygame.Rect(goal_pos[0], goal_pos[1]-TILE_SIZE, TILE_SIZE, TILE_SIZE)]
                        walls = [w for w in walls if not any(w.colliderect(safe) for safe in safe_zone)]
                        exit_door_obj = ExitDoor(goal_pos[0], goal_pos[1])
                        
                        maze_preview_surf = create_maze_preview(walls, MAZE_SIZE, MAZE_SIZE, start, goal_rect)
                        phase = 2
                        game_state = TRANSITION_STATE
                        trans_start_time = current_time
                
                # logique phase 2 : labyrinthe et chrono
                time_str = ""
                if phase == 2:
                    elapsed = (current_time - start_time_maze) / 1000
                    time_left = time_limit_current - elapsed
                    
                    minutes = int(time_left // 60)
                    seconds = int(time_left % 60)
                    time_str = f"{minutes}:{seconds:02d}"
                    
                    # gestion defaite
                    if time_left <= 0: 
                        result_text = "TEMPS ÉCOULÉ ! REESSAYER"
                    
                    # gestion victoire
                    if player.rect.colliderect(goal_rect):
                        # si c'est le dernier niveau c'est fini
                        if current_level_idx == len(LEVELS_CONFIG) - 1:
                            result_text = "VICTOIRE TOTALE !!"
                        else:
                            # sinon on passe au niveau suivant
                            current_level_idx += 1
                            result_text = "NIVEAU TERMINE !"
                            game_state = LEVEL_WIN_STATE

            # rendu du jeu
            screen.fill(COLOR_FLOOR)
            ox, oy = cam.offset_x % 100, cam.offset_y % 100
            for i in range(0, SCREEN_WIDTH+100, 100):
                for j in range(0, SCREEN_HEIGHT+100, 100):
                    pygame.draw.circle(screen, COLOR_DUST, (i+ox-50, j+oy-50), 3)

            for w in walls: WallRenderer.draw(screen, w, cam)
            if phase == 1:
                dest = door_rect.move(cam.offset_x, cam.offset_y)
                if not door_open:
                    pygame.draw.rect(screen, (200,50,50), dest)
                    pygame.draw.rect(screen, (0,0,0), dest, 3)
                for k in keys: k.draw(screen, cam)
            if phase == 2 and exit_door_obj: exit_door_obj.draw(screen, cam)
            player.draw(screen, cam)
            
            # interface
            if phase == 1:
                txt = font_ui.render(f"{LEVELS_CONFIG[current_level_idx]['label']} : {keys_count}/{LEVELS_CONFIG[current_level_idx]['cards']} CARTES", True, (255,255,255))
                screen.blit(txt, (20, 20))

            if phase == 2 and result_text == "":
                shad = font_timer.render(time_str, True, (0,0,0))
                screen.blit(shad, (SCREEN_WIDTH//2 - shad.get_width()//2 + 3, 23))
                col = (255, 255, 255) if minutes > 0 or seconds > 15 else (255, 0, 0)
                txt = font_timer.render(time_str, True, col)
                screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, 20))

            if result_text == "": btn_pause.draw(screen)

            # ecran game over / victoire finale
            if result_text != "" and game_state != LEVEL_WIN_STATE:
                screen.fill((20, 20, 30))
                col = (255, 215, 0) if "VICTOIRE" in result_text else (200, 50, 50)
                txt = font_timer.render(result_text, True, col)
                rect = txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
                screen.blit(txt, rect)
                
                # bouton rejouer le niveau ou menu
                btn_retry = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 80, 200, 50, "REJOUER NIVEAU", font_ui)
                btn_retry.update(mouse_pos)
                btn_retry.draw(screen)
                
                for e in events:
                    if btn_retry.is_clicked(e):
                        # on relance le niveau actuel
                        game_state = GAME_STATE
                        start_level()

        # --- TRANSITION ---
        elif game_state == TRANSITION_STATE:
            t = current_time - trans_start_time
            if t < TRANSITION_DURATION_ZOOM_OUT:
                screen.fill((0,0,0))
                progress = t / TRANSITION_DURATION_ZOOM_OUT
                scale_factor = 1.0 - (progress * 0.8)
                new_w = int(maze_preview_surf.get_width() * scale_factor)
                new_h = int(maze_preview_surf.get_height() * scale_factor)
                scaled_surf = pygame.transform.scale(maze_preview_surf, (new_w, new_h))
                dest_x = (SCREEN_WIDTH - new_w) // 2
                dest_y = (SCREEN_HEIGHT - new_h) // 2
                screen.blit(scaled_surf, (dest_x, dest_y))
                
            elif t < TRANSITION_DURATION_ZOOM_OUT + TRANSITION_DURATION_HOLD:
                screen.fill((0,0,0))
                scale_factor = 0.2
                new_w = int(maze_preview_surf.get_width() * scale_factor)
                new_h = int(maze_preview_surf.get_height() * scale_factor)
                scaled_surf = pygame.transform.scale(maze_preview_surf, (new_w, new_h))
                dest_x = (SCREEN_WIDTH - new_w) // 2
                dest_y = (SCREEN_HEIGHT - new_h) // 2
                screen.blit(scaled_surf, (dest_x, dest_y))
                
                time_rem = (TRANSITION_DURATION_ZOOM_OUT + TRANSITION_DURATION_HOLD - t) // 1000
                txt = font_timer.render(f"MEMORISE: {int(time_rem)}s", True, (255,255,255))
                screen.blit(txt, (SCREEN_WIDTH//2 - txt.get_width()//2, 50))
            
            elif t < TRANSITION_DURATION_ZOOM_OUT + TRANSITION_DURATION_HOLD + TRANSITION_DURATION_ZOOM_IN:
                screen.fill((0,0,0))
                local_t = t - (TRANSITION_DURATION_ZOOM_OUT + TRANSITION_DURATION_HOLD)
                progress = local_t / TRANSITION_DURATION_ZOOM_IN
                scale_factor = 0.2 + (progress * 0.8)
                new_w = int(maze_preview_surf.get_width() * scale_factor)
                new_h = int(maze_preview_surf.get_height() * scale_factor)
                scaled_surf = pygame.transform.scale(maze_preview_surf, (new_w, new_h))
                dest_x = (SCREEN_WIDTH - new_w) // 2
                dest_y = (SCREEN_HEIGHT - new_h) // 2
                screen.blit(scaled_surf, (dest_x, dest_y))
                
            else:
                game_state = GAME_STATE
                start_time_maze = current_time
                
        # --- VICTOIRE INTERMEDIAIRE ---
        elif game_state == LEVEL_WIN_STATE:
            screen.fill((50, 100, 50))
            txt = font_timer.render(f"NIVEAU {current_level_idx} TERMINE !", True, (255, 255, 255))
            rect = txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
            screen.blit(txt, rect)
            
            btn_next = Button(SCREEN_WIDTH//2 - 120, SCREEN_HEIGHT//2 + 50, 240, 60, "NIVEAU SUIVANT", font_ui)
            btn_next.update(mouse_pos)
            btn_next.draw(screen)
            
            for e in events:
                if btn_next.is_clicked(e):
                    game_state = GAME_STATE
                    start_level()

        # --- PAUSE ---
        elif game_state == PAUSE_STATE:
            btn_resume.update(mouse_pos)
            for e in events:
                if btn_resume.is_clicked(e):
                    if phase == 2:
                        start_time_maze = pygame.time.get_ticks() - (time_limit_current - (time_limit_current - (pygame.time.get_ticks() - start_time_maze)/1000))*1000
                    game_state = GAME_STATE

            screen.blit(pause_overlay, (0,0))
            txt_pause = font_timer.render("PAUSE", True, COLOR_TEXT)
            txt_rect = txt_pause.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 100))
            screen.blit(txt_pause, txt_rect)
            btn_resume.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
