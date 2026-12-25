from random import *
from raylib import *
from pyray import *
from math import *

rect_x = 0
rect_y = 0
speed = 250
e_speed = 180
e_x = 500
e_y = 500

init_window(1920, 1800, "test")
set_target_fps(60)

while not window_should_close():
    dt = get_frame_time()

    if is_key_down(KEY_A):
        rect_x = rect_x - speed * dt
    if is_key_down(KEY_S):
        rect_y = rect_y + speed * dt
    if is_key_down(KEY_W):
        rect_y = rect_y - speed * dt
    if is_key_down(KEY_D):
        rect_x = rect_x + speed * dt

    dx = rect_x - e_x
    dy = rect_y - e_y
    old_dist = hypot(dx, dy)
    dist = round(old_dist, 2)

    if old_dist > 1e-5:
        e_x = e_x + (dx / old_dist) * e_speed * dt
        e_y = e_y + (dy / old_dist) * e_speed * dt
    player_rec = Rectangle(rect_x, rect_y, 50, 50)
    enemy_center = Vector2(e_x, e_y)
    is_colliding = check_collision_circle_rec(enemy_center, 50, player_rec)
    begin_drawing()
    clear_background(RAYWHITE)
    draw_rectangle(int(rect_x), int(rect_y), 50, 50, DARKBLUE)
    draw_text(str(dist), 0, 100, 20, BLACK)
    draw_circle(int(e_x), int(e_y), int(50), RED)
    draw_fps(0, 0)
    end_drawing()

close_window()