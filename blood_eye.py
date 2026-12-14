

import math
import time
import tkinter as tk


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

WIDTH = 1100
HEIGHT = 760
FPS = 60
FRAME_MS = round(1000 / FPS)

BG = "#080207"
CENTER_X = WIDTH / 2
CENTER_Y = HEIGHT / 2 - 12

EYE_RX = 340
EYE_RY = 192

MIN_PUPIL_SCALE = 0.34
MAX_PUPIL_SCALE = 2.15
PUPIL_STEP = 0.10

TAU = math.tau


def clamp(value, low, high):
    return max(low, min(high, value))


def mix_color(first, second, amount):
    """Interpolate between two #RRGGBB colors."""
    amount = clamp(amount, 0.0, 1.0)
    a = tuple(int(first[i:i + 2], 16) for i in (1, 3, 5))
    b = tuple(int(second[i:i + 2], 16) for i in (1, 3, 5))
    rgb = tuple(round(x + (y - x) * amount) for x, y in zip(a, b))
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def almond_outline(cx, cy, rx, ry, steps=100):
    """Return a smooth, closed almond-shaped polygon."""
    upper = []
    lower = []

    for index in range(steps + 1):
        u = index / steps
        x = cx - rx + 2 * rx * u
        curve = math.sin(math.pi * u) ** 0.78
        upper.append((x, cy - ry * curve))
        lower.append((x, cy + ry * curve))

    return [coordinate for point in upper + lower[::-1]
            for coordinate in point]


def pixel_icon():
    """Create a tiny pixel-art eye icon without external image assets."""
    rows = [
        "................",
        ".....RRRRRR.....",
        "...RRWWWWWWRR...",
        "..RWWWWWWWWWWR..",
        ".RWWWWWWWWWWWWR.",
        "RWWWKKKKKKKKWWWR",
        "RWWKKBBBBBBKKWWR",
        "RWWKBBBBBBBBKWWR",
        "RWWKKBBBBBBKKWWR",
        "RWWWKKKKKKKKWWWR",
        ".RWWWWWWWWWWWWR.",
        "..RWWWWWWWWWWR..",
        "...RRWWWWWWRR...",
        ".....RRRRRR......",
        "................",
        "................",
    ]
    palette = {
        ".": BG,
        "R": "#df405b",
        "W": "#f1dada",
        "K": "#260510",
        "B": "#a91537",
    }

    image = tk.PhotoImage(width=16, height=16)
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            if char in palette:
                image.put(palette[char], (x, y))
    return image


class CrimsonEye:
    def __init__(self, root):
        self.root = root
        self.root.title("THE CRIMSON EYE")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)

        self.icon = pixel_icon()
        self.root.iconphoto(True, self.icon)

        self.canvas = tk.Canvas(
            root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

        self.mouse_x = CENTER_X
        self.mouse_y = CENTER_Y
        self.iris_x = CENTER_X
        self.iris_y = CENTER_Y
        self.pupil_scale = 1.0
        self.click_energy = 0.0

        self.start_time = time.perf_counter()
        self.previous_time = self.start_time

        self._bind_events()
        self._build_scene()

        self.animate()

    # ------------------------------------------------------------------
    # Input
    # ------------------------------------------------------------------

    def _bind_events(self):
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        self.canvas.bind("<Button-4>", lambda event: self.change_pupil(1))
        self.canvas.bind("<Button-5>", lambda event: self.change_pupil(-1))

    def on_mouse_move(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y

    def on_click(self, _event=None):
        self.click_energy = 1.0

    def on_mouse_wheel(self, event):
        self.change_pupil(1 if event.delta > 0 else -1)

    def change_pupil(self, direction):
        self.pupil_scale = clamp(
            self.pupil_scale + direction * PUPIL_STEP,
            MIN_PUPIL_SCALE,
            MAX_PUPIL_SCALE,
        )

    # ------------------------------------------------------------------
    # Scene construction: all Canvas objects are created once.
    # ------------------------------------------------------------------

    def _build_scene(self):
        c = self.canvas
        cx, cy = CENTER_X, CENTER_Y

        # Atmospheric concentric rings.
        self.background_rings = []
        for index in range(13):
            radius = 130 + index * 43
            item = c.create_oval(
                cx - radius,
                cy - radius * 0.70,
                cx + radius,
                cy + radius * 0.70,
                outline="#26050e",
                width=2 if index % 3 else 3,
            )
            self.background_rings.append((item, index))

        # Decorative radial rays in the background.
        self.background_rays = []
        for angle in range(0, 360, 12):
            a = math.radians(angle)
            inner = 365
            outer = 520
            item = c.create_line(
                cx + math.cos(a) * inner,
                cy + math.sin(a) * inner * 0.72,
                cx + math.cos(a) * outer,
                cy + math.sin(a) * outer * 0.72,
                fill="#21050c",
                width=2,
            )
            self.background_rays.append((item, angle))

        # Outer eye socket and sclera.
        c.create_polygon(
            almond_outline(cx, cy, EYE_RX + 15, EYE_RY + 15),
            fill="#310610",
            outline="#a92542",
            width=12,
            smooth=True,
        )
        c.create_polygon(
            almond_outline(cx, cy, EYE_RX, EYE_RY),
            fill="#ead9d9",
            outline="#631629",
            width=4,
            smooth=True,
        )

        # Subtle edge shading on the sclera.
        c.create_polygon(
            almond_outline(cx, cy, EYE_RX - 11, EYE_RY - 7),
            fill="",
            outline="#d4a0a8",
            width=5,
            smooth=True,
        )

        # Branching vessels, concentrated toward the eye corners.
        vessel_paths = [
            (-.96, -.10, -.76, -.22),
            (-.91, .12, -.69, .23),
            (-.84, -.02, -.66, -.12),
            (-.82, .27, -.61, .32),
            (-.73, -.29, -.58, -.35),
            (-.70, .34, -.55, .38),
            (.96, -.10, .76, -.22),
            (.91, .12, .69, .23),
            (.84, -.02, .66, -.12),
            (.82, .27, .61, .32),
            (.73, -.29, .58, -.35),
            (.70, .34, .55, .38),
        ]
        for ax, ay, bx, by in vessel_paths:
            x1, y1 = cx + ax * EYE_RX, cy + ay * EYE_RY
            x2, y2 = cx + bx * EYE_RX, cy + by * EYE_RY
            c.create_line(
                x1, y1, x2, y2,
                fill="#b84a5b",
                width=3,
                smooth=True,
                capstyle=tk.ROUND,
            )
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            c.create_line(
                mx, my,
                mx + (x2 - x1) * .28,
                my + (y2 - y1) * .65,
                fill="#cf6b78",
                width=2,
                smooth=True,
            )

        # Tiny vessels around the lower corners.
        for side in (-1, 1):
            for offset in range(3):
                x = cx + side * (EYE_RX * (.70 + offset * .055))
                y = cy + EYE_RY * (.28 + offset * .035)
                c.create_line(
                    x, y, x + side * 27, y + 15,
                    fill="#c15a69",
                    width=1,
                    smooth=True,
                )

        # Eyelid contour highlights.
        upper, lower = [], []
        for index in range(101):
            u = index / 100
            x = cx - EYE_RX + 2 * EYE_RX * u
            curve = math.sin(math.pi * u) ** .78
            upper.extend((x, cy - EYE_RY * curve))
            lower.extend((x, cy + EYE_RY * curve))

        c.create_line(*upper, fill="#f16b7e", width=8, smooth=True)
        c.create_line(*lower, fill="#8a1b35", width=6, smooth=True)

        # Dynamic iris and pupil objects.
        self.iris_shadow = c.create_oval(
            0, 0, 0, 0, fill="#430817", outline="#21030b", width=8
        )
        self.iris_base = c.create_oval(
            0, 0, 0, 0, fill="#a91637", outline="#5b0a20", width=4
        )
        self.iris_inner_ring = c.create_oval(
            0, 0, 0, 0, fill="", outline="#e34d68", width=3
        )

        self.iris_rays = []
        for angle in range(0, 360, 7):
            item = c.create_line(
                0, 0, 0, 0,
                fill="#df5268",
                width=2,
                capstyle=tk.ROUND,
            )
            self.iris_rays.append((angle, item))

        self.pupil_rim = c.create_oval(
            0, 0, 0, 0, fill="#310510", outline="#bd2b4a", width=4
        )
        self.pupil = c.create_oval(
            0, 0, 0, 0, fill="#080308", outline="#16030a", width=2
        )

        # Reflections.
        self.reflection_large = c.create_oval(
            0, 0, 0, 0, fill="#fff5f1", outline=""
        )
        self.reflection_small = c.create_oval(
            0, 0, 0, 0, fill="#efb6c0", outline=""
        )

        # Click flash overlay.
        self.flash = c.create_rectangle(
            0, 0, WIDTH, HEIGHT,
            fill="#e91b38",
            stipple="gray50",
            outline="",
            state="hidden",
        )

        c.create_text(
            WIDTH / 2,
            HEIGHT - 25,
            text="SCROLL  •  CHANGE PUPIL SIZE       LEFT CLICK  •  CRIMSON PULSE",
            fill="#a64a5e",
            font=("Segoe UI", 10),
        )

    # ------------------------------------------------------------------
    # Animation helpers
    # ------------------------------------------------------------------

    def _set_oval(self, item, x, y, radius_x, radius_y=None):
        if radius_y is None:
            radius_y = radius_x
        self.canvas.coords(
            item,
            x - radius_x,
            y - radius_y,
            x + radius_x,
            y + radius_y,
        )

    def _animate_background(self, elapsed, beat):
        c = self.canvas

        for item, layer in self.background_rings:
            intensity = beat * (0.18 + layer * 0.045)
            c.itemconfigure(
                item,
                outline=mix_color("#21040b", "#85132f", intensity),
            )

        # The rays breathe in a slower, offset rhythm.
        ray_beat = (math.sin(elapsed * 1.1 + .7) + 1) / 2
        ray_color = mix_color("#18040a", "#511022", ray_beat * .65)
        for item, _angle in self.background_rays:
            c.itemconfigure(item, fill=ray_color)

    def _animate_iris(self, elapsed, dt):
        c = self.canvas

        dx = self.mouse_x - CENTER_X
        dy = self.mouse_y - CENTER_Y
        distance = math.hypot(dx, dy) or 1.0

        target_x = CENTER_X + dx / distance * min(distance * .12, 72)
        target_y = CENTER_Y + dy / distance * min(distance * .12, 48)

        # Frame-rate independent smooth following.
        easing = 1 - math.exp(-dt * 13)
        self.iris_x += (target_x - self.iris_x) * easing
        self.iris_y += (target_y - self.iris_y) * easing

        pulse = 1 + .018 * math.sin(elapsed * 2.5)
        iris_radius = 91 * pulse
        pupil_radius = min(
            32 * pulse * self.pupil_scale,
            iris_radius * .87,
        )

        x, y = self.iris_x, self.iris_y

        self._set_oval(self.iris_shadow, x, y, iris_radius + 8)
        self._set_oval(self.iris_base, x, y, iris_radius)
        self._set_oval(self.iris_inner_ring, x, y, iris_radius - 9)

        # Detailed radial fibers.
        for angle, item in self.iris_rays:
            a = math.radians(angle)
            inner = iris_radius * (.48 if angle % 3 else .42)
            outer = iris_radius * (.91 if angle % 2 else .84)
            c.coords(
                item,
                x + math.cos(a) * inner,
                y + math.sin(a) * inner,
                x + math.cos(a) * outer,
                y + math.sin(a) * outer,
            )
            c.itemconfigure(
                item,
                fill="#e65a70" if angle % 2 else "#690d25",
            )

        self._set_oval(self.pupil_rim, x, y, pupil_radius + 5)
        self._set_oval(self.pupil, x, y, pupil_radius)

        c.coords(
            self.reflection_large,
            x - 25, y - 32, x - 7, y - 14
        )
        c.coords(
            self.reflection_small,
            x + 14, y + 13, x + 22, y + 21
        )

    def _animate_flash(self, dt):
        self.click_energy = max(0.0, self.click_energy - dt * 1.45)

        if self.click_energy > 0:
            self.canvas.itemconfigure(
                self.flash,
                state="normal",
                stipple="gray25" if self.click_energy > .62 else "gray50",
            )
        else:
            self.canvas.itemconfigure(self.flash, state="hidden")

    def animate(self):
        now = time.perf_counter()
        dt = clamp(now - self.previous_time, 0.001, 0.08)
        self.previous_time = now
        elapsed = now - self.start_time

        beat = (math.sin(elapsed * 1.45) + 1) / 2

        self._animate_background(elapsed, beat)
        self._animate_iris(elapsed, dt)
        self._animate_flash(dt)

        self.root.after(FRAME_MS, self.animate)


def main():
    root = tk.Tk()
    CrimsonEye(root)
    root.mainloop()


if __name__ == "__main__":
    main()
