from raylib import *
from pyray import *


def play_intro():
    logoPositionX = 1920 // 2 - 128
    logoPositionY = 1080 // 2 - 128
    framesCounter = 0
    lettersCount = 0
    topSideRecWidth = 16
    leftSideRecHeight = 16
    bottomSideRecWidth = 16
    rightSideRecHeight = 16
    state = 0
    alpha = 1.0
    animation_yes = 1

    while not window_should_close() and state < 4 and animation_yes == 1:
        if (is_key_pressed(261) or is_key_pressed(259)) and animation_yes == 1:
            animation_yes = 0
            state = 4
            break
        if state == 0:
            framesCounter += 1
            if framesCounter == 120:
                state = 1
                framesCounter = 0
        elif state == 1:
            topSideRecWidth += 4
            leftSideRecHeight += 4
            if topSideRecWidth == 256:
                state = 2
        elif state == 2:
            bottomSideRecWidth += 4
            rightSideRecHeight += 4
            if bottomSideRecWidth == 256:
                state = 3
        elif state == 3:
            framesCounter += 1
            if framesCounter // 12:
                lettersCount += 1
                framesCounter = 0
            if lettersCount >= 10:
                alpha -= 0.02
                if alpha <= 0.0:
                    alpha = 0.0
                    state = 4
        begin_drawing()
        clear_background(RAYWHITE)
        draw_text("Press delete/backspace to skip", 0, 0, 20, BLACK)
        if state == 0:
            if (framesCounter // 15) % 2:
                draw_rectangle(logoPositionX, logoPositionY, 16, 16, BLACK)
        elif state == 1:
            draw_rectangle(logoPositionX, logoPositionY, topSideRecWidth, 16, BLACK)
            draw_rectangle(logoPositionX, logoPositionY, 16, leftSideRecHeight, BLACK)
        elif state == 2:
            draw_rectangle(logoPositionX, logoPositionY, topSideRecWidth, 16, BLACK)
            draw_rectangle(logoPositionX, logoPositionY, 16, leftSideRecHeight, BLACK)
            draw_rectangle(logoPositionX + 240, logoPositionY, 16, rightSideRecHeight, BLACK)
            draw_rectangle(logoPositionX, logoPositionY + 240, bottomSideRecWidth, 16, BLACK)
        elif state == 3:
            draw_rectangle(logoPositionX, logoPositionY, topSideRecWidth, 16, fade(BLACK, alpha))
            draw_rectangle(logoPositionX, logoPositionY + 16, 16, leftSideRecHeight - 32, fade(BLACK, alpha))
            draw_rectangle(logoPositionX + 240, logoPositionY + 16, 16, rightSideRecHeight - 32, fade(BLACK, alpha))
            draw_rectangle(logoPositionX, logoPositionY + 240, bottomSideRecWidth, 16, fade(BLACK, alpha))
            draw_rectangle(1920 // 2 - 112, 1080 // 2 - 112, 224, 224, fade(RAYWHITE, alpha))
            draw_text("raylib"[:lettersCount], 1920 // 2 - 44, 1080 // 2 + 48, 50, fade(BLACK, alpha))
        end_drawing()