from raylib import *
from pyray import *


# menu selection and page tracking
def title_screen():
    gun = "pistol"
    star = load_texture("game/assets/cyanstar.png")
    choice = 1
    page = 1  
    quit_game = 0
    start_game = 0
    star_title = [100, 400]
    title_box = Rectangle(90, 390, 430, 410)

    # title screen loop
    while not window_should_close():
        begin_drawing()
        clear_background(RAYWHITE)
        if is_key_pressed(KEY_ONE):
            gun="pistol"
        if is_key_pressed(KEY_TWO):
            gun="shotgun"
        if is_key_pressed(KEY_THREE):
            gun="minigun"
        if is_key_pressed(KEY_FOUR):
            gun="sniper"
        if page == 1:
            draw_rectangle(0, 0, 1920, 220, (0, 240, 255, 255))
            draw_texture_ex(star, star_title, 0, 0.3, WHITE)
            draw_rectangle_lines_ex(title_box, 5, BLACK)
            draw_text("Gun: " + gun, 180, 850, 50, BLACK)
            draw_text("Cyan Star: A 2D Shooter", 480, 65, 85, WHITE)
            draw_text("Version: Alpha (meaning its very unfinished)", 760, 160, 28, WHITE)

            m = get_mouse_position()

            menu_items = [
                "PLAY", "CREDITS", "CONTROLS", "WAVE SELECT", "QUIT"
            ]
            for i in range(5):
                box_y = 330 + i * 115
                box_rect = Rectangle(660, box_y, 600, 85)
                if check_collision_point_rec(m, box_rect):
                    choice = i + 1
                is_selected = (choice == i + 1)
                box_color = (0, 240, 255, 255) if is_selected else LIGHTGRAY
                border_color = DARKBLUE if is_selected else GRAY
                text_color = DARKBLUE if is_selected else BLACK

                draw_rectangle(660, box_y, 600, 85, box_color)
                draw_rectangle_lines(660, box_y, 600, 85, border_color)
                draw_text(menu_items[i], 700, box_y + 18, 48, text_color)

                if check_collision_point_rec(m, box_rect) and is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
                    if i + 1 == 1:
                        start_game = 1
                        end_drawing()
                        break
                    elif i + 1 == 2:
                        page = 2
                    elif i + 1 == 3:
                        page = 3
                    elif i + 1 == 4:
                        wave_input = ""
                        page = 4
                    elif i + 1 == 5:
                        quit_game = 1
                        end_drawing()
                        break

            if start_game == 1:
                break
            if choice == 1 and page != 1:
                break
            if quit_game == 1:
                break

            if is_key_pressed(264):
                choice = 1 if choice == 5 else choice + 1
            if is_key_pressed(265):
                choice = 5 if choice == 1 else choice - 1
            if is_key_pressed(257):
                if choice == 1:
                    start_game = 1
                    end_drawing()
                    break
                elif choice == 2:
                    page = 2
                elif choice == 3:
                    page = 3
                elif choice == 4:
                    wave_input = ""
                    page = 4
                elif choice == 5:
                    quit_game = 1
                    end_drawing()
                    break

        elif page == 2:
            draw_text("CREDITS PAGE - THANK YOU TO EVERYONE HERE!!!", 80, 120, 45, BLACK)
            draw_text("RAYLIB STARTUP INTRO WAS TAKEN FROM RAYLIB'S GITHUB", 80, 120 + 60, 30, DARKGRAY)
            draw_text("Press BACKSPACE to go back", 80, 120 + 45 + 45, 30, DARKGRAY)
            if is_key_pressed(259):
                page = 1

        elif page == 3:
            draw_text("CONTROLS PAGE", 80, 120, 50, BLACK)
            draw_text("WASD = MOVE  |   MOUSE BUTTON 1   |   1/2/3 = GUNS", 80, 210, 32, DARKGRAY)
            draw_text("OR (IF YOU DON'T HAVE A MOUSE FOR SOME REASON)", 80, 340, 30, DARKGRAY)
            draw_text("ARROWS = MOVE  |   SPACE BAR   |   1/2/3 = GUNS", 80, 340 + 130, 32, DARKGRAY)
            draw_text("Press BACKSPACE to go back", 80, 340 + 130 + 130, 30, DARKGRAY)
            if is_key_pressed(259):
                page = 1

        elif page == 4:
            draw_text("WAVE SELECT", 680, 220, 75, BLACK)
            if is_key_pressed(259):
                page = 1

        end_drawing()

        if quit_game == 1 or start_game == 1 or window_should_close():
            break

    unload_texture(star)
    return quit_game, start_game