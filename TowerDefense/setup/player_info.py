import pygame as pg

def get_player_name(screen, large_font):
    name = ""
    input_active = True
    clock = pg.time.Clock()

    while input_active:
        clock.tick(60)
        screen.fill("grey100")

        # Draw prompt
        prompt = large_font.render("Enter your name:", True, "purple")
        screen.blit(prompt, (250, 180))

        # Draw input box
        pg.draw.rect(screen, "white", (250, 230, 300, 50), border_radius=5)
        pg.draw.rect(screen, "purple", (250, 230, 300, 50), 2, border_radius=5)
        name_text = large_font.render(name, True, "grey0")
        screen.blit(name_text, (260, 235))

        pg.display.flip()

        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RETURN and name != "":
                    input_active = False
                elif event.key == pg.K_BACKSPACE:
                    name = name[:-1]
                else:
                    if len(name) < 12:
                        name += event.unicode
    return name