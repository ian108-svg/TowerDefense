import pygame as pg 


class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.clicked = False

    def draw(self, surface):
        action = False
        #Get mouse position
        mouse_pos = pg.mouse.get_pos()

        #Check if mouseover and clicked conditions
        if self.rect.collidepoint(mouse_pos):
            if pg.mouse.get_pressed()[0] == 1 and not self.clicked:  # Left mouse button
                action = True
                self.clicked = True

         # Reset when mouse button is released
        if pg.mouse.get_pressed()[0] == 0:
            self.clicked = False


        #Draw button on screen
        surface.blit(self.image, self.rect)
        return action