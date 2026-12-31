# -*- coding: utf-8 -*-
"""
大米虫 · 桌面宠物（Windows）
   - 透明置顶的小米虫，在桌面上乱爬，会慢慢长大
   - 鼠标变成苍蝇拍（系统光标）
   - 鼠标靠近会加速逃跑；点它一下会把它吓到狂逃；按住左键可以拎着走
   - 右键菜单：暂停 / 继续、退出

2027 新年第一抽象
"""
import tkinter as tk
import math, random, os, ctypes, atexit

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CUR_PATH = os.path.join(BASE_DIR, "swatter.cur")

KEY = "#010101"          # 透明色键（Windows 会把这个颜色当透明 + 点穿）
W, H = 128, 88
CX, CY = W / 2.0, H / 2.0
CRUISE = 0.85            # 正常爬行速度
FLEE = 4.6               # 逃命速度
FLEE_DIST = 170          # 鼠标进到多远就开始逃
BASE_SCALE = 0.62        # 刚出生时的大小（小小一只）
MAX_SCALE = 1.9          # 最大能长到多大

BODY = "#6b3f1d"
BODY_D = "#3a2110"
HEAD = "#56301a"
SHINE = "#8f5a2c"
LEG = "#2c180b"
EYE = "#1a0d05"

# ---------- 系统光标：苍蝇拍 ----------
user32 = ctypes.windll.user32
user32.LoadCursorFromFileW.restype = ctypes.c_void_p
user32.LoadCursorFromFileW.argtypes = [ctypes.c_wchar_p]
user32.SetSystemCursor.restype = ctypes.c_bool
user32.SetSystemCursor.argtypes = [ctypes.c_void_p, ctypes.c_uint]
SPI_SETCURSORS = 0x0057
# 正常箭头 / 文本I型 / 手型 / 十字 —— 全都换成苍蝇拍（输入框里也是苍蝇拍）
CURSOR_IDS = [32512, 32513, 32649, 32515]
_cursor_changed = False


def set_swatter_cursor():
    global _cursor_changed
    ok = False
    try:
        for cid in CURSOR_IDS:
            h = user32.LoadCursorFromFileW(CUR_PATH)
            if h and user32.SetSystemCursor(h, cid):
                ok = True
                _cursor_changed = True
    except Exception:
        pass
    return ok


def restore_cursor():
    global _cursor_changed
    if _cursor_changed:
        try:
            user32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, 0)
        except Exception:
            pass
        _cursor_changed = False


atexit.register(restore_cursor)


class RiceBug:
    def __init__(self):
        self.root = tk.Tk()
        r = self.root
        r.overrideredirect(True)
        r.wm_attributes("-topmost", True)
        try:
            r.wm_attributes("-transparentcolor", KEY)
        except Exception:
            pass
        r.configure(bg=KEY)
        self.sw = r.winfo_screenwidth()
        self.sh = r.winfo_screenheight()
        self.canvas = tk.Canvas(r, width=W, height=H, bg=KEY, highlightthickness=0, bd=0)
        self.canvas.pack()

        # 状态
        self.cx = random.uniform(self.sw * 0.35, self.sw * 0.65)
        self.cy = random.uniform(self.sh * 0.35, self.sh * 0.65)
        self.heading = random.uniform(0, math.tau)
        self.target = self.heading
        self.speed = 0.0
        self.phase = random.uniform(0, 10)
        self.pause = 0
        self.dragging = False
        self.paused = False
        self.age = 0.0            # 秒，决定大小
        self.scale = BASE_SCALE
        self.wander = 25
        self.boost = 0
        self.moved = False
        self.press_xy = (0, 0)
        self.drag_off = (CX, CY)

        self.menu = tk.Menu(r, tearoff=0)
        self.menu.add_command(label="暂停 / 继续", command=self.toggle_pause)
        self.menu.add_command(label="退出", command=self.quit_game)

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_menu)

        set_swatter_cursor()
        self.tick()

    # ---------- 交互 ----------
    def toggle_pause(self):
        self.paused = not self.paused

    def quit_game(self):
        try:
            restore_cursor()
        finally:
            self.root.destroy()

    def on_press(self, e):
        self.press_xy = (e.x_root, e.y_root)
        self.drag_off = (e.x - CX, e.y - CY)
        self.moved = False
        self.pause = 0

    def on_drag(self, e):
        if not self.moved:
            dx = e.x_root - self.press_xy[0]
            dy = e.y_root - self.press_xy[1]
            if dx * dx + dy * dy > 36:
                self.moved = True
        if self.moved:
            self.dragging = True
            self.cx = e.x_root - self.drag_off[0]
            self.cy = e.y_root - self.drag_off[1]
            self.draw()

    def on_release(self, e):
        was_drag = getattr(self, "moved", False)
        self.dragging = False
        if not was_drag:
            # 点它一下 → 吓到，掉头狂逃
            mx, my = self.root.winfo_pointerx(), self.root.winfo_pointery()
            self.target = math.atan2(self.cy - my, self.cx - mx) + random.uniform(-0.3, 0.3)
            self.boost = 40
        else:
            self.target = random.uniform(0, math.tau)

    def on_menu(self, e):
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    # ---------- 运动 ----------
    def update_move(self):
        self.age += 0.033
        self.scale = min(BASE_SCALE * (1.0 + self.age * 0.006), MAX_SCALE)

        r = self.root
        mx, my = r.winfo_pointerx(), r.winfo_pointery()
        dx, dy = self.cx - mx, self.cy - my
        dist = math.hypot(dx, dy)

        if self.boost > 0:
            self.boost -= 1
            self.target = math.atan2(dy, dx) + random.uniform(-0.2, 0.2)
            want = FLEE * 1.35
            self.pause = 0
        elif dist < FLEE_DIST and dist > 1:
            self.target = math.atan2(dy, dx) + random.uniform(-0.25, 0.25)
            want = FLEE
            self.pause = 0
        elif self.pause > 0:
            self.pause -= 1
            want = 0.0
        else:
            want = CRUISE * random.uniform(0.7, 1.5)
            self.wander -= 1
            if self.wander <= 0:
                rnd = random.random()
                if rnd < 0.50:
                    # 乱爬：猛地拐个大弯
                    self.target = self.heading + random.uniform(-2.6, 2.6)
                elif rnd < 0.80:
                    self.target = self.heading + random.uniform(-1.0, 1.0)
                else:
                    self.pause = random.randint(6, 34)
                self.wander = random.randint(14, 46)

        d = (self.target - self.heading + math.pi) % (2 * math.pi) - math.pi
        turn = 0.09 if want < 1.2 else 0.2
        self.heading += max(-turn, min(turn, d))

        self.speed += (want - self.speed) * 0.25
        self.cx += math.cos(self.heading) * self.speed
        self.cy += math.sin(self.heading) * self.speed

        m = 30 * self.scale
        if self.cx < m:
            self.cx = m
            self.heading = math.pi - self.heading
            self.target = math.pi - self.target
        elif self.cx > self.sw - m:
            self.cx = self.sw - m
            self.heading = math.pi - self.heading
            self.target = math.pi - self.target
        if self.cy < m:
            self.cy = m
            self.heading = -self.heading
            self.target = -self.target
        elif self.cy > self.sh - m:
            self.cy = self.sh - m
            self.heading = -self.heading
            self.target = -self.target

        self.phase += 0.5 + self.speed * 0.7

    # ---------- 画面 ----------
    def draw(self):
        c = self.canvas
        c.delete("all")
        r = self.root
        x0 = int(self.cx - CX)
        y0 = int(self.cy - CY)
        r.geometry(f"{W}x{H}+{x0}+{y0}")

        s = self.scale
        hd = self.heading
        ch, sh_ = math.cos(hd), math.sin(hd)

        def T(lx, ly):
            return (CX + (lx * ch - ly * sh_) * s, CY + (lx * sh_ + ly * ch) * s)

        def oval(ox, oy, rx, ry, n=26):
            pts = []
            for i in range(n):
                a = i * math.tau / n
                pts.append(T(ox + rx * math.cos(a), oy + ry * math.sin(a)))
            return [v for p in pts for v in p]

        moving = self.speed > 0.08
        amp = 1.8 if moving else 0.35
        lw = max(1, round(1.6 * s))
        lw2 = max(1, round(1.2 * s))
        lw3 = max(1, round(1.8 * s))

        # 六条腿
        for i, lx in enumerate((4.5, -1.0, -6.5)):
            for side in (-1, 1):
                swing = math.sin(self.phase + i * 2.0 + (0 if side < 0 else math.pi)) * amp
                p0 = T(lx, side * 4.2)
                p1 = T(lx + swing * 0.5, side * 8.8)
                p2 = T(lx + swing * 1.2, side * 12.8)
                c.create_line(*p0, *p1, *p2, fill=LEG, width=lw,
                              capstyle=tk.ROUND, joinstyle=tk.ROUND)

        # 身体
        c.create_polygon(*oval(-1.5, 0, 13.5, 8.6), fill=BODY, outline=BODY_D, width=1)
        # 前胸
        c.create_polygon(*oval(8.0, 0, 5.6, 5.8), fill=HEAD, outline=BODY_D, width=1)
        # 高光
        c.create_polygon(*oval(-4.5, -2.8, 5.2, 2.0), fill=SHINE, outline="")
        # 鞘翅中缝
        c.create_line(*T(-13.5, 0), *T(2.5, 0), fill=BODY_D, width=1)
        # 长嘴
        c.create_line(*T(12.5, 0), *T(22.5, 0), fill=BODY_D, width=lw3, capstyle=tk.ROUND)
        # 触角
        wig = (1.2 if moving else 2.4) * math.sin(self.phase * 0.9)
        for side in (-1, 1):
            p1 = T(17.5, side * 1.0)
            p2 = T(21.0, side * (3.0 + wig * 0.4))
            c.create_line(*p1, *p2, fill=LEG, width=lw2, capstyle=tk.ROUND)
        # 眼点
        for side in (-1, 1):
            ex, ey = T(12.8, side * 1.9)
            rr = max(1.0, 0.9 * s)
            c.create_oval(ex - rr, ey - rr, ex + rr, ey + rr, fill=EYE, outline="")

    def tick(self):
        if not self.paused and not self.dragging:
            self.update_move()
        self.draw()
        self.root.after(30, self.tick)

    def run(self):
        try:
            self.root.mainloop()
        finally:
            restore_cursor()


if __name__ == "__main__":
    RiceBug().run()
