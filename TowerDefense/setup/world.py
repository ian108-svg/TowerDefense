import pygame as pg
from pygame.math import Vector2
import constants as c
from enemy_data import ENEMY_SPAWN_DATA
import random
class World:
    def __init__(self, map_image):
        self.level = 1
        self.health = c.HEALTH
        self.money = c.MONEY
        self.waypoints = []
        self.map_image = map_image

        self.enemy_list = []

        self.spawn_enemies = 0
        self.killed_enemies = 0
        self.missed_enemies = 0

    def draw(self, surface):
        surface.blit(self.map_image, (0, 0))

    def get_path_tiles(self):
        path_tiles = set()

        #Determine which tiles the path occupies by walking along the waypoints
        for i in range(len(c.WAYPOINTS) - 1):
            start = Vector2(c.WAYPOINTS[i])
            end = Vector2(c.WAYPOINTS[i + 1])
            
            # Walk along each path segment and collect tiles it passes through
            direction = end - start
            distance = direction.length()
            if distance == 0:
                continue
            direction = direction.normalize()
            
            steps = int(distance)
            # Walk along the steps to find all tiles it occupies
            for step in range(steps):
                point = start + direction * step
                tile = (int(point.x) // c.TILE_SIZE, int(point.y) // c.TILE_SIZE)
                path_tiles.add(tile)
        return path_tiles
    
    def process_enemies(self):
        if self.level <= c.TOTAL_WAVES:
            enemies = ENEMY_SPAWN_DATA[self.level - 1]
            for enemy_type in enemies:
                enemies_to_spawn = enemies[enemy_type]
                for enemy in range(enemies_to_spawn):
                    self.enemy_list.append(enemy_type)
            random.shuffle(self.enemy_list)
        
    def check_level_completion(self):
        if (self.killed_enemies + self.missed_enemies) == len(self.enemy_list):
            return True
        
    def reset_level(self):
        #reset enemies
        self.enemy_list = []

        self.spawn_enemies = 0
        self.killed_enemies = 0
        self.missed_enemies = 0


