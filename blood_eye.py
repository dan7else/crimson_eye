import tkinter as tk
import math
import time

# Crimson Eye v6 — larger window, richer shading and animated crimson ambience.
# Built with tkinter only. Static geometry is created once for better performance.

WIDTH, HEIGHT = 1000, 700
CX, CY = WIDTH // 2, HEIGHT // 2 - 5
FPS_MS = 33

root = tk.Tk()
root.title("The Crimson Eye")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(False, False)
root.configure(bg="#090207")

# Pixel-art window icon.
icon = tk.PhotoImage(width=16, height=16)
icon_rows = [
    "................",
    ".....RRRRRR.....",
    "...RRWWWWWWRR...",
    "..RWWWWWWWWWWR..",
    ".RWWWWWWWWWWWWR.",
    "RWWWKKKKKKKWWWR",
    "RWWKKBBBBBKKWWR",
    "RWWKBBBBBBBKKWR",
    "RWWKKBBBBBKKWWR",
    "RWWWKKKKKKKWWWR",
    ".RWWWWWWWWWWWR.",
    "..RWWWWWWWWWR..",
    "...RRWWWWWRR...",
    ".....RRRRR......",
    "................",
    "................",
]
colors = {".": "#090207", "R": "#df405b", "W": "#f0dada",
          "K": "#24050f", "B": "#a91838"}
for y, line in enumerate(icon_rows):
    for x, pixel in enumerate(line):
        if pixel in colors:
            icon.put(colors[pixel], (x, y))
root.iconphoto(True, icon)

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#090207",
                   highlightthickness=0)
canvas.pack()

mouse_x, mouse_y = CX, CY
iris_x, iris_y = float(CX), float(CY)
pupil_scale = 1.0
MIN_PUPIL_SCALE, MAX_PUPIL_SCALE = 0.35, 2.15
flash_strength = 0.0
last_time = time.perf_counter()
start_time = last_time


def almond_points(cx, cy, rx, ry, steps=90):
    top, bottom = [], []
    for i in range(steps + 1):
        u = i / steps
        x = cx - rx + 2 * rx * u
        curve = math.sin(math.pi * u) ** 0.78
        top.append((x, cy - ry * curve))
        bottom.append((x, cy + ry * curve))
    return [v for pair in top + bottom[::-1] for v in pair]


def hex_mix(a, b, amount):
    """Blend two #RRGGBB colors."""
    amount = max(0.0, min(1.0, amount))
    av = tuple(int(a[i:i+2], 16) for i in (1, 3, 5))
    bv = tuple(int(b[i:i+2], 16) for i in (1, 3, 5))
    out = tuple(round(x + (y-x)*amount) for x, y in zip(av, bv))
    return "#%02x%02x%02x" % out


def track_mouse(event):
    global mouse_x, mouse_y
    mouse_x, mouse_y = event.x, event.y


def wheel_up(event=None):
    global pupil_scale
    pupil_scale = min(MAX_PUPIL_SCALE, pupil_scale + 0.10)


def wheel_down(event=None):
    global pupil_scale
    pupil_scale = max(MIN_PUPIL_SCALE, pupil_scale - 0.10)


def wheel_windows(event):
    if event.delta > 0:
        wheel_up()
    elif event.delta < 0:
        wheel_down()


def click_eye(event=None):
    global flash_strength
    flash_strength = 1.0


canvas.bind("<Motion>", track_mouse)
canvas.bind("<Button-1>", click_eye)
canvas.bind("<MouseWheel>", wheel_windows)
canvas.bind("<Button-4>", wheel_up)
canvas.bind("<Button-5>", wheel_down)

# ---- Animated background: persistent rings and soft red atmosphere ----
background_layers = []
for i in range(15, 0, -1):
    r = 95 + i * 36
    item = canvas.create_oval(CX-r, CY-r*0.68, CX+r, CY+r*0.68,
                              outline="#260610", width=2 + (i % 3))
    background_layers.append((item, i))

# Soft radial-looking red haze, built from nested dark-red ovals.
haze_layers = []
for i in range(12, 0, -1):
    rx = 110 + i * 43
    ry = 75 + i * 27
    item = canvas.create_oval(CX-rx, CY-ry, CX+rx, CY+ry,
                              fill="", outline="#21050d", width=18)
    haze_layers.append((item, i))

# ---- Eye shell ----
EYE_RX, EYE_RY = 315, 178
canvas.create_polygon(almond_points(CX, CY, EYE_RX+13, EYE_RY+13),
                      fill="#360713", outline="#e34a65", width=9, smooth=True)
canvas.create_polygon(almond_points(CX, CY, EYE_RX, EYE_RY),
                      fill="#e9d8d8", outline="#68182b", width=4, smooth=True)

# Subtle shading along the sclera edges.
for inset, color, width in [(9, "#d5a1a8", 5), (18, "#e1b9bd", 3)]:
    canvas.create_polygon(almond_points(CX, CY, EYE_RX-inset, EYE_RY-inset*.55),
                          fill="", outline=color, width=width, smooth=True)

# Fine branching red vessels, placed near the corners.
veins = [
    (-.94,-.08,-.73,-.22), (-.88,.10,-.66,.19), (-.78,-.01,-.61,-.12),
    (-.83,.24,-.62,.29), (-.70,.29,-.55,.34), (-.68,-.25,-.53,-.31),
    (.94,-.08,.73,-.22), (.88,.10,.66,.19), (.78,-.01,.61,-.12),
    (.83,.24,.62,.29), (.70,.29,.55,.34), (.68,-.25,.53,-.31),
]
for ax, ay, bx, by in veins:
    x1, y1 = CX+ax*EYE_RX, CY+ay*EYE_RY
    x2, y2 = CX+bx*EYE_RX, CY+by*EYE_RY
    canvas.create_line(x1, y1, x2, y2, fill="#b54a5c", width=3,
                       smooth=True, capstyle=tk.ROUND)
    mx, my = (x1+x2)/2, (y1+y2)/2
    canvas.create_line(mx, my, mx+(x2-x1)*.25, my+(y2-y1)*.7,
                       fill="#ca6875", width=2, smooth=True)

# Small glossy tear-duct accents.
canvas.create_oval(CX-EYE_RX-5, CY-13, CX-EYE_RX+23, CY+13,
                   fill="#b52b48", outline="#6b1027", width=2)
canvas.create_oval(CX+EYE_RX-23, CY-13, CX+EYE_RX+5, CY+13,
                   fill="#b52b48", outline="#6b1027", width=2)

# Eyelid highlight curves.
upper, lower = [], []
for i in range(100):
    u = i/99
    x = CX-EYE_RX + 2*EYE_RX*u
    curve = math.sin(math.pi*u)**.78
    upper.extend((x, CY-EYE_RY*curve))
    lower.extend((x, CY+EYE_RY*curve))
canvas.create_line(*upper, fill="#f06a7d", width=7, smooth=True)
canvas.create_line(*lower, fill="#8e2038", width=6, smooth=True)

# ---- Dynamic iris and pupil objects (created once) ----
iris_shadow = canvas.create_oval(0,0,0,0, fill="#430817",
                                 outline="#24040d", width=7)
iris_base = canvas.create_oval(0,0,0,0, fill="#a91637",
                               outline="#5b0a20", width=4)
iris_glow = canvas.create_oval(0,0,0,0, fill="", outline="#ed536d", width=4)

rays = []
for angle in range(0, 360, 8):
    item = canvas.create_line(0,0,0,0, fill="#df5268", width=2)
    rays.append((angle, item))

pupil_rim = canvas.create_oval(0,0,0,0, fill="#300510",
                               outline="#bd2b4a", width=4)
pupil = canvas.create_oval(0,0,0,0, fill="#080308",
                            outline="#16030a", width=2)
shine_big = canvas.create_oval(0,0,0,0, fill="#fff5f1", outline="")
shine_small = canvas.create_oval(0,0,0,0, fill="#efb6c0", outline="")

# Flash is a stippled overlay to simulate transparency in Tkinter.
flash_overlay = canvas.create_rectangle(0,0,WIDTH,HEIGHT,
    fill="#e91b38", stipple="gray50", outline="", state="hidden")
canvas.create_text(WIDTH//2, HEIGHT-27,
    text="WHEEL: pupil size     LEFT CLICK: crimson flash",
    fill="#9d4055", font=("Segoe UI", 10))

def oval(item, x, y, rx, ry=None):
    if ry is None:
        ry = rx
    canvas.coords(item, x-rx, y-ry, x+rx, y+ry)


def animate():
    global iris_x, iris_y, flash_strength, last_time

    now = time.perf_counter()
    dt = min(now-last_time, 0.06)
    last_time = now
    elapsed = now-start_time

    # Background breathes between deep burgundy and brighter crimson.
    beat = (math.sin(elapsed*1.65) + 1) / 2
    for item, layer in background_layers:
        color = hex_mix("#21040c", "#681027", beat * (0.25 + layer/24))
        canvas.itemconfigure(item, outline=color)
    for item, layer in haze_layers:
        color = hex_mix("#21040c", "#7d102b", beat * (0.12 + layer/30))
        canvas.itemconfigure(item, outline=color)

    # Smooth cursor following using frame-rate-independent easing.
    dx, dy = mouse_x-CX, mouse_y-CY
    distance = math.hypot(dx, dy) or 1.0
    target_x = CX + dx/distance * min(distance*.12, 65)
    target_y = CY + dy/distance * min(distance*.12, 42)
    ease = 1 - math.exp(-dt*12)
    iris_x += (target_x-iris_x)*ease
    iris_y += (target_y-iris_y)*ease

    pulse = 1 + .018*math.sin(elapsed*2.7) + .006*math.sin(elapsed*5.4)
    ir = 86*pulse
    pr = min(31*pulse*pupil_scale, ir*.88)

    oval(iris_shadow, iris_x, iris_y, ir+7)
    oval(iris_base, iris_x, iris_y, ir)
    oval(iris_glow, iris_x, iris_y, ir-7)

    for angle, item in rays:
        a = math.radians(angle)
        inner = ir*.54
        outer = ir*.91
        canvas.coords(item,
            iris_x+math.cos(a)*inner, iris_y+math.sin(a)*inner,
            iris_x+math.cos(a)*outer, iris_y+math.sin(a)*outer)

    oval(pupil_rim, iris_x, iris_y, pr+5)
    oval(pupil, iris_x, iris_y, pr)
    canvas.coords(shine_big, iris_x-23, iris_y-30, iris_x-7, iris_y-14)
    canvas.coords(shine_small, iris_x+13, iris_y+13, iris_x+21, iris_y+21)

    flash_strength = max(0, flash_strength-dt*1.55)
    if flash_strength > 0:
        canvas.itemconfigure(flash_overlay, state="normal",
                             stipple="gray25" if flash_strength > .6 else "gray50")
    else:
        canvas.itemconfigure(flash_overlay, state="hidden")

    root.after(FPS_MS, animate)


animate()
root.mainloop()
