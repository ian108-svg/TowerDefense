import pygame as pg
import constants as c
import math

class Turret(pg.sprite.Sprite):
    def __init__(self, sprite_sheet, tile_x, tile_y):
        pg.sprite.Sprite.__init__(self)
        #Turret attributes
        self.range = 90
        self.selected = False
        self.target = None

        self.shoot_cooldown = 1200
        self.last_shot = pg.time.get_ticks()

        #Tile and position
        self.tile_x = tile_x
        self.tile_y = tile_y
        self.center_x = (self.tile_x + 0.5) * c.TILE_SIZE
        self.center_y = (self.tile_y + 0.5) * c.TILE_SIZE

        #Animation attributes
        self.sprite_sheet = sprite_sheet
        self.animation_list = self.load_images()
        self.frame_index = 0
        self.update_time = pg.time.get_ticks()

        #Turret starts facing up
        self.angle = 90
        self.original_image = self.animation_list[self.frame_index]
        self.image = pg.transform.rotate(self.original_image, self.angle)
        self.rect = self.image.get_rect()
        self.rect.center = (self.center_x, self.center_y)


        #Range circle
        self.range_image = pg.Surface((self.range * 2, self.range * 2))
        self.range_image.fill((0, 0, 0))
        self.range_image.set_colorkey((0, 0, 0))
        pg.draw.circle(self.range_image, "grey100", (self.range, self.range), self.range)
        self.range_image.set_alpha(50)
        self.range_rect = self.range_image.get_rect()
        self.range_rect.center = (self.center_x, self.center_y)

    #Turret targeting and shooting
    def pick_target(self, enemy_group):
        self.target = None
        for enemy in enemy_group:
            if enemy.health <= 0:
                continue
            x_dist = enemy.pos[0] - self.center_x
            y_dist = enemy.pos[1] - self.center_y
            dist = math.sqrt(x_dist ** 2 + y_dist ** 2)
            if dist <= self.range:
                self.target = enemy
                self.angle = math.degrees(math.atan2(-y_dist, x_dist))
                current_time = pg.time.get_ticks()
                if current_time - self.last_shot >= self.shoot_cooldown:
                    self.target.health -= c.DAMAGE
                    self.last_shot = current_time
                break
    #Turret animation
    def load_images(self):
        sheet_width = self.sprite_sheet.get_width()
        size = self.sprite_sheet.get_height()
        frame_width = sheet_width // c.ANIMATION_STEPS
        animation_list = []
        for i in range(c.ANIMATION_STEPS):
            temp_image = self.sprite_sheet.subsurface(i * frame_width, 0, frame_width, size).copy()
            temp_image = pg.transform.scale(temp_image, (int(c.TILE_SIZE * 1.25), int(c.TILE_SIZE * 1.25)))
            animation_list.append(temp_image)
        return animation_list
        

    def play_animation(self):
        #update image
        self.image = self.animation_list[self.frame_index]
        #check if enough time has passed since the last update
        if pg.time.get_ticks() - self.update_time > c.ANIMATION_DELAY:
            self.update_time = pg.time.get_ticks()
            self.frame_index += 1
            
            #check when animation has finished
            if self.frame_index >= len(self.animation_list):
                self.frame_index = 0
                

        self.original_image = self.animation_list[self.frame_index]


    def update(self, enemy_group):
        #Search for new target after cooldown
        self.pick_target(enemy_group)
        if self.target:
            self.play_animation()
        else: 
            self.frame_index = 0
            self.original_image = self.animation_list[self.frame_index]


    def draw(self, surface):
        if self.selected:
            surface.blit(self.range_image, self.range_rect)
        rotated_image = pg.transform.rotate(self.image, self.angle - 90)
        self.rect = rotated_image.get_rect(center=(self.center_x, self.center_y))
        surface.blit(rotated_image, self.rect)