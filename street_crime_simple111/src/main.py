import sys
import pygame
from settings import *
import sound
import draw
import logic
import menus
import intro

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()
draw.setup()
sound.load_sounds()
intro.start()  

clock = pygame.time.Clock()

while True:
    dt = clock.tick(60) / 1000   
    if dt > 0.05:
        dt = 0.05

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.KEYDOWN:
            if game["mode"] == "intro":
                intro.skip()    
                continue
            key = event.scancode
            first_time = key not in game["keys"]
            if first_time:
                game["keys"].append(key)

            if event.key == pygame.K_ESCAPE:
                if game["mode"] == "play":
                    game["mode"] = "pause"
                elif game["mode"] == "pause":
                    game["mode"] = "play"
                elif game["mode"] == "shop":
                    game["mode"] = "play"
            elif key == KEY_M:
                sound.toggle_mute()
                if sound.muted:
                    logic.show_message("Звук выключен")
                else:
                    logic.show_message("Звук включен")
            elif game["mode"] == "play" and first_time:
                logic.key_action(key)

        elif event.type == pygame.KEYUP:
            key = event.scancode
            if key in game["keys"]:
                game["keys"].remove(key)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game["mode"] == "intro":
                intro.skip()
                continue
            clicked = menus.click(event.pos)
            if game["mode"] == "play" and clicked == False:
                game["mouse_down"] = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            game["mouse_down"] = False

    menus.buttons.clear()
    if game["mode"] == "intro":
        intro.update(dt)
        intro.render(draw.screen)
    elif game["mode"] == "menu":
        menus.draw_menu()
    else:
        if game["mode"] == "play":
            logic.update(dt)
        draw.draw_world()
        draw.draw_hud()
        if game["mode"] == "pause":
            menus.draw_pause()
        elif game["mode"] == "dead":
            menus.draw_dead()
        elif game["mode"] == "shop":
            game["message_timer"] = game["message_timer"] - dt
            menus.draw_shop()

    pygame.display.flip()
