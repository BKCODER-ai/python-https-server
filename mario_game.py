# ============================================
# ADVANCED MARIO-LIKE PLATFORMER (TKINTER)
# Multiple Stages + Lucky Blocks + Enemies
# ============================================

import tkinter as tk
import random

WIDTH = 1000
HEIGHT = 600

PLAYER_SPEED = 6
GRAVITY = 0.7
JUMP_POWER = -15

root = tk.Tk()
root.title("Advanced Tkinter Mario Game")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="skyblue")
canvas.pack()

# ============================================
# GAME DATA
# ============================================

keys = set()

score = 0
lives = 3
stage = 0

platforms = []
blocks = []
coins = []
enemies = []
goal_flag = None

camera_x = 0

# ============================================
# STAGES
# ============================================

STAGES = [

    # STAGE 1
    {
        "platforms": [
            (0, 550, 2000, 600),
            (250, 450, 420, 480),
            (550, 380, 720, 410),
            (900, 320, 1100, 350),
            (1300, 450, 1500, 480),
        ],

        "blocks": [
            (300, 350, 340, 390),
            (620, 280, 660, 320),
            (980, 220, 1020, 260),
        ],

        "enemies": [
            (700, 510),
            (1450, 510),
        ],

        "goal": 1850
    },

    # STAGE 2
    {
        "platforms": [
            (0, 550, 2400, 600),
            (300, 450, 500, 480),
            (700, 370, 850, 400),
            (1050, 300, 1250, 330),
            (1500, 420, 1700, 450),
            (1900, 350, 2150, 380),
        ],

        "blocks": [
            (360, 350, 400, 390),
            (760, 270, 800, 310),
            (1120, 200, 1160, 240),
            (1600, 320, 1640, 360),
        ],

        "enemies": [
            (850, 510),
            (1400, 510),
            (2000, 510),
        ],

        "goal": 2250
    }
]

# ============================================
# UI
# ============================================

hud = canvas.create_text(
    150,
    30,
    text="",
    font=("Arial", 20, "bold"),
    fill="white"
)

# ============================================
# PLAYER
# ============================================

player = canvas.create_rectangle(
    100, 450, 140, 500,
    fill="red",
    outline="black"
)

vx = 0
vy = 0
on_ground = False

# ============================================
# CONTROLS
# ============================================

def key_press(event):
    keys.add(event.keysym)

def key_release(event):
    if event.keysym in keys:
        keys.remove(event.keysym)

root.bind("<KeyPress>", key_press)
root.bind("<KeyRelease>", key_release)

# ============================================
# HELPERS
# ============================================

def update_hud():
    canvas.itemconfig(
        hud,
        text=f"Coins: {score}    Lives: {lives}    Stage: {stage+1}"
    )

def overlap(a, b):
    ax1, ay1, ax2, ay2 = canvas.coords(a)
    bx1, by1, bx2, by2 = canvas.coords(b)

    return (
        ax1 < bx2 and
        ax2 > bx1 and
        ay1 < by2 and
        ay2 > by1
    )

# ============================================
# LOAD STAGE
# ============================================

def clear_stage():
    global platforms, blocks, coins, enemies, goal_flag

    for obj in platforms:
        canvas.delete(obj)

    for b in blocks:
        canvas.delete(b["rect"])
        canvas.delete(b["text"])

    for c in coins:
        canvas.delete(c)

    for e in enemies:
        canvas.delete(e["id"])

    if goal_flag:
        canvas.delete(goal_flag)

    platforms = []
    blocks = []
    coins = []
    enemies = []

def load_stage(index):
    global goal_flag
    global camera_x

    clear_stage()

    camera_x = 0

    data = STAGES[index]

    # Platforms
    for p in data["platforms"]:
        plat = canvas.create_rectangle(
            *p,
            fill="#6b3f1d",
            outline="black"
        )
        platforms.append(plat)

    # Lucky blocks
    for b in data["blocks"]:

        rect = canvas.create_rectangle(
            *b,
            fill="gold",
            width=3
        )

        txt = canvas.create_text(
            (b[0] + b[2]) / 2,
            (b[1] + b[3]) / 2,
            text="?",
            font=("Arial", 20, "bold")
        )

        blocks.append({
            "rect": rect,
            "text": txt,
            "used": False
        })

    # Enemies
    for ex, ey in data["enemies"]:

        enemy = canvas.create_rectangle(
            ex, ey,
            ex + 40, ey + 40,
            fill="brown"
        )

        enemies.append({
            "id": enemy,
            "dir": random.choice([-2, 2])
        })

    # Goal Flag
    gx = data["goal"]

    goal_flag = canvas.create_rectangle(
        gx, 350,
        gx + 20, 550,
        fill="green"
    )

    # Reset player
    canvas.coords(player, 100, 450, 140, 500)

    update_hud()

load_stage(stage)

# ============================================
# COINS
# ============================================

def spawn_coin(x, y):

    coin = canvas.create_oval(
        x, y,
        x + 20, y + 20,
        fill="yellow",
        outline="orange",
        width=2
    )

    coins.append(coin)

# ============================================
# PLAYER DEATH
# ============================================

def lose_life():
    global lives

    lives -= 1

    if lives <= 0:
        canvas.create_text(
            WIDTH // 2,
            HEIGHT // 2,
            text="GAME OVER",
            font=("Arial", 50, "bold"),
            fill="red"
        )
        return False

    canvas.coords(player, 100, 450, 140, 500)

    return True

# ============================================
# GAME LOOP
# ============================================

def game_loop():

    global vx, vy, on_ground
    global score, stage, camera_x

    update_hud()

    px1, py1, px2, py2 = canvas.coords(player)

    # ---------------- MOVEMENT ----------------

    vx = 0

    if "Left" in keys:
        vx = -PLAYER_SPEED

    if "Right" in keys:
        vx = PLAYER_SPEED

    if "space" in keys and on_ground:
        vy = JUMP_POWER
        on_ground = False

    vy += GRAVITY

    canvas.move(player, vx, 0)
    canvas.move(player, 0, vy)

    on_ground = False

    px1, py1, px2, py2 = canvas.coords(player)

    # ---------------- PLATFORM COLLISION ----------------

    for plat in platforms:

        if overlap(player, plat):

            x1, y1, x2, y2 = canvas.coords(plat)

            if vy >= 0 and py2 > y1 and py1 < y1:

                height = py2 - py1

                canvas.coords(
                    player,
                    px1,
                    y1 - height,
                    px2,
                    y1
                )

                vy = 0
                on_ground = True

    # ---------------- LUCKY BLOCKS ----------------

    for b in blocks:

        rect = b["rect"]

        if overlap(player, rect):

            bx1, by1, bx2, by2 = canvas.coords(rect)

            # Hit from below
            if vy < 0 and py1 < by2 and py2 > by2:

                vy = 2

                if not b["used"]:

                    b["used"] = True

                    canvas.itemconfig(rect, fill="gray")

                    spawn_coin(
                        (bx1 + bx2) / 2 - 10,
                        by1 - 35
                    )

    # ---------------- COLLECT COINS ----------------

    for coin in coins[:]:

        if overlap(player, coin):

            canvas.delete(coin)
            coins.remove(coin)

            score += 1

    # ---------------- ENEMIES ----------------

    for enemy_data in enemies[:]:

        eid = enemy_data["id"]

        canvas.move(eid, enemy_data["dir"], 0)

        ex1, ey1, ex2, ey2 = canvas.coords(eid)

        # Reverse movement
        if ex1 < 0 or ex2 > 2500:
            enemy_data["dir"] *= -1

        if overlap(player, eid):

            # Jump kill
            if py2 - 15 < ey1:

                canvas.delete(eid)
                enemies.remove(enemy_data)

                vy = -10

            else:

                alive = lose_life()

                if not alive:
                    return

    # ---------------- CAMERA ----------------

    px1, py1, px2, py2 = canvas.coords(player)

    center = WIDTH / 2

    if px2 - camera_x > center:

        move_x = (px2 - camera_x) - center

        camera_x += move_x

        for obj in platforms:
            canvas.move(obj, -move_x, 0)

        for b in blocks:
            canvas.move(b["rect"], -move_x, 0)
            canvas.move(b["text"], -move_x, 0)

        for c in coins:
            canvas.move(c, -move_x, 0)

        for e in enemies:
            canvas.move(e["id"], -move_x, 0)

        canvas.move(goal_flag, -move_x, 0)
        canvas.move(player, -move_x, 0)

    # ---------------- FALL OFF MAP ----------------

    if py2 > HEIGHT:

        alive = lose_life()

        if not alive:
            return

    # ---------------- GOAL ----------------

    if overlap(player, goal_flag):

        stage += 1

        if stage >= len(STAGES):

            canvas.create_text(
                WIDTH // 2,
                HEIGHT // 2,
                text="YOU WIN!",
                font=("Arial", 50, "bold"),
                fill="gold"
            )
            return

        load_stage(stage)

    root.after(16, game_loop)

# ============================================
# START GAME
# ============================================

game_loop()

root.mainloop()
