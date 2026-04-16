#Author: Ian Castillo
#Tower Defense
#Version: 1.1
#CSD-4523-01 Python2
#c0915850@mylambton.ca
import pygame as pg
from enemy import Enemy
from turret import Turret
from world import World
from button import Button 
import constants as c
from database import init_db, save_game
from player_info import get_player_name
from database import get_top_scores

init_db()

pg.init()


# Create clock
clock = pg.time.Clock()

# Create window
screen = pg.display.set_mode((c.SCREEN_WIDTH + c.SIDE_PANEL, c.SCREEN_HEIGHT))
pg.display.set_caption("Tower Defense")

#Game variables 
placing_turrets = False
selected_turret = None
level_started =False
game_over = False
#-1 is loss and 1 is win
game_outcome = 0
game_saved = False

last_enemy_spawn = pg.time.get_ticks()
# Load images
map_image = pg.image.load('setup/Levels/level1.png').convert_alpha()

#Turret sprite sheet
turret_sheet = pg.image.load('setup/Assets/Images/Turrets/turret_sheet.png').convert_alpha()
#Individual  turret image
turret_image = pg.image.load('setup/Assets/Images/Turrets/turret1.png').convert_alpha()

#Enenmies
enemy_images = {
    "basic": pg.image.load('setup/Assets/Images/Enemies/Basic_enemy.png').convert_alpha(),
    "fast": pg.image.load('setup/Assets/Images/Enemies/Basic_enemy2.png').convert_alpha(),
    "strong": pg.image.load('setup/Assets/Images/Enemies/Basic_enemy3.png').convert_alpha(),
    "boss" : pg.image.load('setup/Assets/Images/Enemies/Boss_enemy.png').convert_alpha()

}

#Buttons 
buy_turret_image = pg.image.load('setup/Assets/Images/Buttons/buy_button.png').convert_alpha()
cancel_turret_image = pg.image.load('setup/Assets/Images/Buttons/cancel_button.png').convert_alpha()
start_image = pg.image.load('setup/Assets/Images/Buttons/start_image.png').convert_alpha()
restart_image = pg.image.load('setup/Assets/Images/Buttons/restart_image.png').convert_alpha()



#load font for displaying health and money
test_font = pg.font.SysFont("Consolas", 24, bold=True)
large_font = pg.font.SysFont("Consolas", 36)

#Load player
player_name = get_player_name(screen, large_font)


#function for displaying health and money
def draw_text(text, font, color, x, y):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))



def create_turret(mouse_pos):
    mouse_tile_x = mouse_pos[0] // c.TILE_SIZE
    mouse_tile_y = mouse_pos[1] // c.TILE_SIZE
    turret = Turret(turret_sheet, mouse_tile_x, mouse_tile_y)
    turret_group.add(turret)

    # deduct money and stop placing turrets
    world.money -= c.BUY_COST        

def select_turret(mouse_pos):
    mouse_tile_x = mouse_pos[0] // c.TILE_SIZE
    mouse_tile_y = mouse_pos[1] // c.TILE_SIZE
    for turret in turret_group:
        if turret.tile_x == mouse_tile_x and turret.tile_y == mouse_tile_y:
            return turret



# Create world
world = World(map_image)
world.process_enemies()


# Create sprite group
enemy_group = pg.sprite.Group()
turret_group = pg.sprite.Group()

World.path_tiles = world.get_path_tiles()
occupied_tiles = set()

# Game loop
run = True

#Create buttons
turret_button = Button(c.SCREEN_WIDTH + 100, 230, buy_turret_image)
cancel_button = Button(c.SCREEN_WIDTH + 100, 330, cancel_turret_image)
start_button = Button(c.SCREEN_WIDTH + 100, 450, start_image)
restart_button = Button(300, 220, restart_image)


while run:
    clock.tick(c.FPS)

    #UPDATING 
    if game_over == False:
        # check if player lost
        if world.health <= 0:
            game_over = True
            game_outcome = -1
        # check if player won
        if world.level > c.TOTAL_WAVES:
            game_over = True
            game_outcome = 1

        # Update sprites
        enemy_group.update(world)
        turret_group.update(enemy_group)

        # highlight selected turret
        if selected_turret:
            selected_turret.selected = True
    
    #DRAWING

    screen.fill("grey100")

    # Draw level
    world.draw(screen)


    # Draw sprites
    enemy_group.draw(screen)
    
    if game_over == False:
        # check if level has been started
        if level_started == False:
            if start_button.draw(screen):
                level_started = True
                turret_button.clicked = True
        else:
            #spawn enemies
            if pg.time.get_ticks() - last_enemy_spawn > c.SPAWN_COOLDOWN :
                if world.spawn_enemies < len(world.enemy_list):
                    enemy_type = world.enemy_list[world.spawn_enemies]
                    enemy = Enemy(enemy_type, enemy_images)
                    enemy_group.add(enemy)
                    world.spawn_enemies += 1

                    last_enemy_spawn = pg.time.get_ticks()

        #check if the wave is done
        if level_started and world.check_level_completion():
            world.money += c.LEVEL_REWARD
            level_started = False
            world.level += 1
            last_enemy_spawn = pg.time.get_ticks()
            world.reset_level()
            world.process_enemies()        

        # Draw turrets and highlight selected turret
        for turret in turret_group:
            turret.selected = (turret == selected_turret)
            turret.draw(screen)

        #Draw health and money
        draw_text(f"HP: {world.health}", test_font, "purple", c.SCREEN_WIDTH + 20, 0)
        draw_text(f"$: {world.money}", test_font, "purple", c.SCREEN_WIDTH + 20, 30)
        draw_text(f"Wave: {world.level}", test_font, "purple", c.SCREEN_WIDTH + 20, 60)        # Draw buttons
        if turret_button.draw(screen):
            placing_turrets = True
            #If placing turrets then show cancel button
        if placing_turrets == True:
            #Show cursor turret
            cursor_rect = turret_image.get_rect()
            cursor_pos = pg.mouse.get_pos()
            cursor_rect.center = cursor_pos
            if cursor_pos[0] <= c.SCREEN_WIDTH:
                screen.blit(turret_image, cursor_rect)
            if cancel_button.draw(screen):
                placing_turrets = False
    else:
        pg.draw.rect(screen, "purple", (200, 200, 400, 200), border_radius= 30)
        if not game_saved:
            if game_outcome == -1:
                save_game(player_name, world.level, world.killed_enemies, world.money, "loss")
            elif game_outcome == 1:
                save_game(player_name, world.level, world.killed_enemies, world.money, "win")
            game_saved = True

        if game_outcome == -1:
            draw_text("GAME OVER", large_font, "grey0", 310, 230)
        elif game_outcome == 1:
            draw_text("YOU WIN!", large_font, "grey0", 310, 230)


        #restart level
        if restart_button.draw(screen):
            game_saved = False
            game_over = False
            level_started = False
            placing_turrets = False
            select_turret = None
            last_enemy_spawn = pg.time.get_ticks()
            world = World(map_image)
            world.process_enemies()
            #empy groups
            enemy_group.empty()
            turret_group.empty()
    
    # Draw leaderboard
    draw_text("TOP SCORES", test_font, "purple", c.SCREEN_WIDTH + 100, 90)
    pg.draw.line(screen, "purple", (c.SCREEN_WIDTH + 100, 115), (c.SCREEN_WIDTH + c.SIDE_PANEL - 10, 115), 1)

    top_scores = get_top_scores()

    for i, (name, wave, killed) in enumerate(top_scores):
        draw_text(f"{name[:8]:<8} W{wave} K{killed}", test_font, "grey0", c.SCREEN_WIDTH + 20, 120 + (i * 25))    
        


    # Event handling
    for event in pg.event.get():
        if event.type == pg.QUIT:
            run = False
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pg.mouse.get_pos()
            if 0 <= mouse_pos[0] <= c.SCREEN_WIDTH and 0 <= mouse_pos[1] <= c.SCREEN_HEIGHT:
                tile = (mouse_pos[0] // c.TILE_SIZE, mouse_pos[1] // c.TILE_SIZE)
                # Check if tile is on the path or already occupied
                if tile in World.path_tiles:
                    print("Can't place there — enemy path!")
                elif tile in occupied_tiles:
                    if not placing_turrets:
                        selected_turret = select_turret(mouse_pos)  # select it instead of blocking
                else:
                    occupied_tiles.add(tile)
                    if placing_turrets:
                        #Check if player has enough money to buy turret
                        if world.money >= c.BUY_COST:
                            create_turret(mouse_pos)
                    else:
                        selected_turret = select_turret(mouse_pos)   
    
    # Update display
    pg.display.flip()

pg.quit()