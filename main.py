from random import randint, uniform
from raylib import *
from pyray import *
from math import hypot, radians, degrees, cos, sin, atan2
from intro import play_intro
from menu import title_screen

# made by: @gamer.soild63 (youtube)
# display user:6TheEpicGamer9
# took animation code from raylib github
# cyan star has rbg(0,240,255) roughly

# screen size
screen_w = 1920
screen_h = 1080
bullet_speed = 900
swap_bonus = 10

# gun settings
guns = {
    "pistol": {
        "max_ammo": None,
        "refill_rate": 0,
        "cooldown": 0.25,
        "speed_mult": 1.0,
        "shake": 0,
    },
    "shotgun": {
        "max_ammo": 20,
        "refill_rate": 10,
        "cooldown": 0.65,
        "speed_mult": 0.9,
        "shake": 8,
    },
    "minigun": {
        "max_ammo": 100,
        "refill_rate": 40,
        "cooldown": 0.06,
        "speed_mult": 1.15,
        "shake": 3,
    },
    "sniper": {
        "max_ammo": 5,
        "refill_rate": 3,
        "cooldown": 1.2,
        "speed_mult": 2.5,
        "shake": 12,
    },
}

# ammo tracking
ammo_state = {
    "shotgun": {"ammo": 20, "reloading": False, "refill": 0.0},
    "minigun": {"ammo": 100, "reloading": False, "refill": 0.0},
    "sniper": {"ammo": 5, "reloading": False, "refill": 0.0},
}


# check if a normal box hits a rotated crate
def hit(p, c, deg):
    r = radians(deg)
    ca = cos(r)
    sa = sin(r)

    c1x = c.x
    c1y = c.y
    c2x = c.x + c.width * ca
    c2y = c.y + c.width * sa
    c3x = c.x + c.width * ca - c.height * sa
    c3y = c.y + c.width * sa + c.height * ca
    c4x = c.x - c.height * sa
    c4y = c.y + c.height * ca

    p1x = p.x
    p1y = p.y
    p2x = p.x + p.width
    p2y = p.y
    p3x = p.x + p.width
    p3y = p.y + p.height
    p4x = p.x
    p4y = p.y + p.height

    min_cx = min(c1x, c2x, c3x, c4x)
    max_cx = max(c1x, c2x, c3x, c4x)
    min_px = min(p1x, p2x, p3x, p4x)
    max_px = max(p1x, p2x, p3x, p4x)
    if max_px < min_cx or max_cx < min_px:
        return False

    min_cy = min(c1y, c2y, c3y, c4y)
    max_cy = max(c1y, c2y, c3y, c4y)
    min_py = min(p1y, p2y, p3y, p4y)
    max_py = max(p1y, p2y, p3y, p4y)
    if max_py < min_cy or max_cy < min_py:
        return False

    p_a3 = [p1x * ca + p1y * sa, p2x * ca + p2y * sa, p3x * ca + p3y * sa, p4x * ca + p4y * sa]
    c_a3 = [c1x * ca + c1y * sa, c2x * ca + c2y * sa, c3x * ca + c3y * sa, c4x * ca + c4y * sa]
    if max(p_a3) < min(c_a3) or max(c_a3) < min(p_a3):
        return False

    p_a4 = [p1x * (-sa) + p1y * ca, p2x * (-sa) + p2y * ca, p3x * (-sa) + p3y * ca, p4x * (-sa) + p4y * ca]
    c_a4 = [c1x * (-sa) + c1y * ca, c2x * (-sa) + c2y * ca, c3x * (-sa) + c3y * ca, c4x * (-sa) + c4y * ca]
    if max(p_a4) < min(c_a4) or max(c_a4) < min(p_a4):
        return False

    return True


# pick a random crate spot that doesn't touch the player safe zone
def spawn_crate(x_min, x_max, y_min, y_max, safe_zone):
    while True:
        angle = randint(0, 360)
        rect = Rectangle(randint(x_min, x_max), randint(y_min, y_max), 500, 100)
        if not hit(safe_zone, rect, angle):
            return rect, angle


# refill guns you aren't holding
def refill_other_guns(current_gun, dt):
    for name in guns:
        max_ammo = guns[name]["max_ammo"]
        if max_ammo is None:
            continue

        st = ammo_state[name]
        if name != current_gun and st["ammo"] < max_ammo:
            st["reloading"] = True
            st["refill"] = st["refill"] + guns[name]["refill_rate"] * dt
            while st["refill"] >= 1 and st["ammo"] < max_ammo:
                st["ammo"] = st["ammo"] + 1
                st["refill"] = st["refill"] - 1
            if st["ammo"] >= max_ammo:
                st["ammo"] = max_ammo
                st["reloading"] = False
                st["refill"] = 0.0
        else:
            st["reloading"] = False
            st["refill"] = 0.0


# figure out rank letter, color, and point drain
def get_rank(pts):
    if pts >= 1000:
        return "S", RED, 35
    elif pts >= 750:
        return "A", ORANGE, 25
    elif pts >= 500:
        return "B", (175, 155, 96, 255), 16
    elif pts >= 250:
        return "C", LIME, 10
    else:
        return "D", DARKBLUE, 5


# start window and load images
init_window(screen_w, screen_h, "Base")
set_target_fps(60)
toggle_fullscreen()

green_crate = load_texture("game/assets/crate1.png")
blue_crate = load_texture("game/assets/crate2.png")
star = load_texture("game/assets/cyanstar.png")
font = load_font("game/assets/rustyattackfont.otf")

# player variables
turn_speed = 200
move_speed = 250
size = 0.1
w = star.width * size
h = star.height * size
x = screen_w / 2 - w / 2
y = screen_h / 2 - h / 2
rot = 0
mouse_on = True
gun = "pistol"
prev_gun = gun
points = 0
cooldown = 0
shake = 0
bullets = []

# dash variables
dash_max = 3
dash_charges = dash_max
dash_refill_time = 2.0
dash_refill = 0.0
dash_speed = 750
dash_duration = 0.16
dash_timer = 0.0
dash_vx = 0
dash_vy = 0

# enemy variables
e_speed = 180
e_x = 500
e_y = 500
e_radius = 50
e_max_hp = 3
e_hp = e_max_hp

# make crates away from the player
safe = Rectangle(x - 25, y - 25, w + 50, h + 50)
crate1, r1 = spawn_crate(0, screen_w // 2 - 500, 0, screen_h // 2 - 100, safe)
crate2, r2 = spawn_crate(screen_w // 2, screen_w - 500, 100, screen_h - 200, safe)

play_intro()
title_screen()

# main game loop
while not window_should_close():
    # toggle mouse aiming
    if is_key_pressed(KEY_M):
        mouse_on = not mouse_on
        if mouse_on:
            enable_cursor()
            show_cursor()
        else:
            disable_cursor()
            hide_cursor()

    dt = get_frame_time()
    w = star.width * size
    h = star.height * size
    cx = x + w / 2
    cy = y + h / 2

    if shake > 0:
        shake = shake - 30 * dt
        if shake < 0:
            shake = 0

    # enemy chases player and slides on crates
    dx = cx - e_x
    dy = cy - e_y
    dist = hypot(dx, dy)
    if dist > 0.001:
        step_x = (dx / dist) * e_speed * dt
        step_y = (dy / dist) * e_speed * dt

        old_ex = e_x
        e_x = e_x + step_x
        e_box = Rectangle(e_x - e_radius, e_y - e_radius, e_radius * 2, e_radius * 2)
        if hit(e_box, crate1, r1) or hit(e_box, crate2, r2):
            e_x = old_ex

        old_ey = e_y
        e_y = e_y + step_y
        e_box = Rectangle(e_x - e_radius, e_y - e_radius, e_radius * 2, e_radius * 2)
        if hit(e_box, crate1, r1) or hit(e_box, crate2, r2):
            e_y = old_ey

    # switch guns
    if is_key_pressed(KEY_ONE):
        gun = "pistol"
    elif is_key_pressed(KEY_TWO):
        gun = "shotgun"
    elif is_key_pressed(KEY_THREE):
        gun = "minigun"
    elif is_key_pressed(KEY_FOUR):
        gun = "sniper"

    if gun != prev_gun:
        points = points + swap_bonus
        cooldown = 0
        prev_gun = gun

    # press R to reload
    if is_key_pressed(KEY_R) and gun in ammo_state:
        st = ammo_state[gun]
        if st["ammo"] < guns[gun]["max_ammo"]:
            st["reloading"] = True

    refill_other_guns(gun, dt)

    # slowly refill dash charges
    if dash_charges < dash_max:
        dash_refill = dash_refill + dt
        if dash_refill >= dash_refill_time:
            dash_refill = dash_refill - dash_refill_time
            dash_charges = dash_charges + 1

    # lose points if pressing opposite keys
    if is_key_down(KEY_W) and is_key_down(KEY_S):
        points = points - 12 * dt
    if is_key_down(KEY_A) and is_key_down(KEY_D):
        points = points - 12 * dt

    # aiming (needed before dash so standing-still dash can use aim angle)
    cx = x + w / 2
    cy = y + h / 2
    if mouse_on:
        m = get_mouse_position()
        rot = degrees(atan2(m.y - cy, m.x - cx))
    else:
        if is_key_down(KEY_LEFT):
            rot = rot - turn_speed * dt
        if is_key_down(KEY_RIGHT):
            rot = rot + turn_speed * dt

    angle = radians(rot)

    # press left shift to start a dash
    if is_key_pressed(KEY_LEFT_SHIFT) and dash_charges > 0 and dash_timer <= 0:
        move_x = 0
        move_y = 0
        if is_key_down(KEY_A):
            move_x = move_x - 1
        if is_key_down(KEY_D):
            move_x = move_x + 1
        if is_key_down(KEY_W):
            move_y = move_y - 1
        if is_key_down(KEY_S):
            move_y = move_y + 1

        move_len = hypot(move_x, move_y)
        if move_len > 0.001:
            dash_vx = (move_x / move_len) * dash_speed
            dash_vy = (move_y / move_len) * dash_speed
        else:
            dash_vx = cos(angle) * dash_speed
            dash_vy = sin(angle) * dash_speed

        dash_charges = dash_charges - 1
        dash_timer = dash_duration
        if 5 > shake:
            shake = 5

    # apply active dash movement with crate sliding
    if dash_timer > 0:
        dash_timer = dash_timer - dt

        old_x = x
        x = x + dash_vx * dt
        if hit(Rectangle(x, y, w, h), crate1, r1) or hit(Rectangle(x, y, w, h), crate2, r2):
            x = old_x

        old_y = y
        y = y + dash_vy * dt
        if hit(Rectangle(x, y, w, h), crate1, r1) or hit(Rectangle(x, y, w, h), crate2, r2):
            y = old_y

    # move left and right
    old_x = x
    if is_key_down(KEY_A):
        x = x - move_speed * dt
        points = points + 6 * dt
    if is_key_down(KEY_D):
        x = x + move_speed * dt
        points = points + 6 * dt
    if hit(Rectangle(x, y, w, h), crate1, r1) or hit(Rectangle(x, y, w, h), crate2, r2):
        x = old_x

    # move up and down
    old_y = y
    if is_key_down(KEY_W):
        y = y - move_speed * dt
        points = points + 6 * dt
    if is_key_down(KEY_S):
        y = y + move_speed * dt
        points = points + 6 * dt
    if hit(Rectangle(x, y, w, h), crate1, r1) or hit(Rectangle(x, y, w, h), crate2, r2):
        y = old_y

    # update center and gun tip after all movement
    cx = x + w / 2
    cy = y + h / 2
    if cooldown > 0:
        cooldown = cooldown - dt

    tip_x = cx + cos(angle) * (w / 2)
    tip_y = cy + sin(angle) * (w / 2)

    # shooting
    if (is_mouse_button_down(MOUSE_BUTTON_LEFT) or is_key_pressed(KEY_SPACE)) and cooldown <= 0:
        cfg = guns[gun]
        shot_speed = bullet_speed * cfg["speed_mult"]

        if gun == "pistol":
            cooldown = cfg["cooldown"]
            bullets.append({
                "x": tip_x,
                "y": tip_y,
                "vx": cos(angle) * shot_speed,
                "vy": sin(angle) * shot_speed,
            })
        else:
            st = ammo_state[gun]
            if not st["reloading"] and st["ammo"] > 0:
                cooldown = cfg["cooldown"]
                if cfg["shake"] > shake:
                    shake = cfg["shake"]

                if gun == "shotgun":
                    for offset in [-10, 0, 10]:
                        shot_angle = angle + radians(offset)
                        bullets.append({
                            "x": tip_x,
                            "y": tip_y,
                            "vx": cos(shot_angle) * shot_speed,
                            "vy": sin(shot_angle) * shot_speed,
                        })
                elif gun == "minigun":
                    shot_angle = angle + radians(uniform(-5, 5))
                    bullets.append({
                        "x": tip_x,
                        "y": tip_y,
                        "vx": cos(shot_angle) * shot_speed,
                        "vy": sin(shot_angle) * shot_speed,
                    })
                elif gun == "sniper":
                    bullets.append({
                        "x": tip_x,
                        "y": tip_y,
                        "vx": cos(angle) * shot_speed,
                        "vy": sin(angle) * shot_speed,
                    })

                st["ammo"] = st["ammo"] - 1
                if st["ammo"] <= 0:
                    st["ammo"] = 0
                    st["reloading"] = True

    # keep player on screen
    if x < 0:
        x = 0
    if x > screen_w - w:
        x = screen_w - w
    if y < 0:
        y = 0
    if y > screen_h - h:
        y = screen_h - h

    # move bullets and check hits
    i = 0
    while i < len(bullets):
        b = bullets[i]
        b["x"] = b["x"] + b["vx"] * dt
        b["y"] = b["y"] + b["vy"] * dt

        bullet_box = Rectangle(b["x"] - 5, b["y"] - 5, 10, 10)
        off_screen = b["x"] < 0 or b["x"] > screen_w or b["y"] < 0 or b["y"] > screen_h
        hit_crate = hit(bullet_box, crate1, r1) or hit(bullet_box, crate2, r2)

        enemy_box = Rectangle(e_x - e_radius, e_y - e_radius, e_radius * 2, e_radius * 2)
        hit_enemy = check_collision_circle_rec(Vector2(b["x"], b["y"]), 5, enemy_box)

        if off_screen or hit_crate:
            bullets.pop(i)
        elif hit_enemy:
            bullets.pop(i)
            e_hp = e_hp - 1
            if 4 > shake:
                shake = 4
            if e_hp <= 0:
                points = points + 100
                e_hp = e_max_hp
                # respawn enemy somewhere safe
                while True:
                    e_x = randint(e_radius, screen_w - e_radius)
                    e_y = randint(e_radius, screen_h - e_radius)
                    e_box = Rectangle(e_x - e_radius, e_y - e_radius, e_radius * 2, e_radius * 2)
                    p_zone = Rectangle(x - 100, y - 100, w + 200, h + 200)
                    if not hit(e_box, p_zone, 0) and not hit(e_box, crate1, r1) and not hit(e_box, crate2, r2):
                        break
        else:
            i = i + 1

    sx = uniform(-shake, shake)
    sy = uniform(-shake, shake)

    # debug key for points
    if is_key_pressed(KEY_F):
        points = points + 50

    rank, rank_color, decay_rate = get_rank(points)

    # draw everything
    begin_drawing()
    clear_background(RAYWHITE)

    draw_texture_pro(
        green_crate,
        Rectangle(0, 0, green_crate.width, green_crate.height),
        Rectangle(crate1.x + sx, crate1.y + sy, crate1.width, crate1.height),
        Vector2(0, 0),
        r1,
        GREEN,
    )
    draw_texture_pro(
        star,
        Rectangle(0, 0, star.width, star.height),
        Rectangle(cx + sx, cy + sy, w, h),
        Vector2(w / 2, h / 2),
        rot,
        WHITE,
    )
    draw_texture_pro(
        blue_crate,
        Rectangle(0, 0, blue_crate.width, blue_crate.height),
        Rectangle(crate2.x + sx, crate2.y + sy, crate2.width, crate2.height),
        Vector2(0, 0),
        r2,
        WHITE,
    )

    for b in bullets:
        draw_circle(int(b["x"] + sx), int(b["y"] + sy), 5, (175, 155, 96, 255))

    draw_text("x: " + str(round(x, 2)), int(0 + sx), int(0 + sy), 30, BLACK)
    draw_text("y: " + str(round(y, 2)), int(0 + sx), int(30 + sy), 30, BLACK)
    draw_text("Gun: " + gun, int(0 + sx), int(60 + sy), 30, BLACK)

    reload_left = max(0, cooldown)
    if cooldown <= 0.01:
        reload_color = BLACK
    else:
        reload_color = RED
    draw_text("Reload: " + str(round(reload_left, 2)) + "s", int(0 + sx), int(90 + sy), 30, reload_color)

    if gun == "pistol":
        draw_text("Ammo: INF", int(0 + sx), int(120 + sy), 30, BLACK)
    else:
        st = ammo_state[gun]
        max_ammo = guns[gun]["max_ammo"]
        if st["reloading"]:
            ammo_text = "Ammo: " + str(st["ammo"]) + "/" + str(max_ammo) + " (REFILLING)"
            ammo_color = RED
        else:
            ammo_text = "Ammo: " + str(st["ammo"]) + "/" + str(max_ammo)
            ammo_color = BLACK
        draw_text(ammo_text, int(0 + sx), int(120 + sy), 30, ammo_color)

    draw_text("Dash: " + str(dash_charges) + "/" + str(dash_max), int(0 + sx), int(150 + sy), 30, BLACK)

    draw_fps(int(1845 + sx), int(0 + sy))
    draw_text("Points: " + str(round(points)), int(1800 + sx), int(70 + sy), 20, BLACK)
    draw_text(rank, int(1880 + sx), int(20 + sy), 50, rank_color)
    draw_circle(int(e_x + sx), int(e_y + sy), e_radius, RED)

    end_drawing()

    if points > 0:
        points = points - decay_rate * dt
        if points < 0:
            points = 0

unload_texture(star)
unload_texture(green_crate)
unload_texture(blue_crate)
unload_font(font)
close_window()