"""
ScreenPen for Windows v2 - draw, write and add shapes on top of anything on screen.

Run: double-click this file, or in Command Prompt:
    cd path\to\folder
    python screenpen_windows.py
(Install Python from python.org and tick "Add Python to PATH".)

Toolbar (drag it by the ⠿ handle):
  Mouse/Draw   switch between drawing and using your apps normally
  Pen  Line  Arrow  Box  Circle  Text  Eraser
  Fill         fill boxes/circles with colour
  colours, 3 sizes, Undo, Clear, Hide, ✕ quit

Hold Shift while drawing Box/Circle for a perfect square/circle.
Right-click (two-finger click) and drag also erases.
The eraser removes any stroke or shape it touches.
"""
import tkinter as tk

try:  # keep strokes lined up with the mouse on scaled (high-DPI) screens
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

KEY = "#010203"  # this exact colour is made fully see-through and click-through

COLORS = ["#ff2d2d", "#ff8a00", "#ffd400", "#22c55e", "#3b82f6",
          "#a855f7", "#ffffff", "#111111"]
SIZES = [3, 6, 12]
TOOLS = [("pen", "✏ Pen"), ("line", "╱ Line"), ("arrow", "➜ Arrow"),
         ("rect", "▭ Box"), ("oval", "◯ Circle"), ("text", "T Text"),
         ("eraser", "⌫ Eraser")]

BAR_BG = "#1f1f1f"
BTN_BG = "#333333"
BTN_SEL = "#5b5b5b"
BTN_ON = "#2563eb"
FG = "#ffffff"


class ScreenPen:
    def __init__(self):
        self.color = COLORS[0]
        self.size = SIZES[1]
        self.tool = "pen"
        self.fill = False
        self.drawing = False
        self.ink_hidden = False
        self.history = []
        self.count = 0
        self.cur = None
        self.start = None
        self.last = None
        self.preview = None
        self.temp_tool = None

        # ---- Ink window: transparent, shows strokes + the toolbar ----
        self.root = tk.Tk()
        self.root.title("ScreenPen")
        self.root.overrideredirect(True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.sw, self.sh = sw, sh
        geo = f"{sw}x{sh}+0+0"
        self.root.geometry(geo)
        self.root.attributes("-topmost", True)
        self.root.config(bg=KEY)
        self.root.attributes("-transparentcolor", KEY)
        self.cv = tk.Canvas(self.root, bg=KEY, highlightthickness=0,
                            width=sw, height=sh)
        self.cv.place(x=0, y=0)

        # ---- Capture window: nearly invisible, only shown in Draw mode ----
        # It sits just under the ink window and catches the mouse so your
        # clicks draw instead of reaching the app below.
        self.cap = tk.Toplevel(self.root)
        self.cap.overrideredirect(True)
        self.cap.geometry(geo)
        self.cap.config(bg="black", cursor="pencil")
        self.cap.attributes("-topmost", True)
        self.cap.attributes("-alpha", 0.02)
        self.cap.withdraw()

        # Mouse events on both windows (clicks on an existing stroke land on
        # the ink canvas, clicks on empty space land on the capture window).
        for w in (self.cap, self.cv):
            w.bind("<ButtonPress-1>", self.press)
            w.bind("<B1-Motion>", self.move)
            w.bind("<ButtonRelease-1>", self.release)
            for b in ("2", "3"):  # right / two-finger click = erase
                w.bind(f"<ButtonPress-{b}>", self.rpress)
                w.bind(f"<B{b}-Motion>", self.move)
                w.bind(f"<ButtonRelease-{b}>", self.rrelease)

        # Keyboard shortcuts
        for w in (self.root, self.cap):
            w.bind("<Escape>", lambda e: self.set_draw(False))
            w.bind("<Control-z>", lambda e: self.undo())

        self.build_toolbar()
        self.refresh()

    # ================= toolbar =================
    def btn(self, parent, text, cmd, **kw):
        opts = dict(bg=BTN_BG, fg=FG, padx=7, pady=4,
                    font=("Segoe UI", 12), cursor="hand2")
        opts.update(kw)
        lb = tk.Label(parent, text=text, **opts)
        lb.bind("<Button-1>", lambda e: cmd())
        return lb

    def build_toolbar(self):
        self.bar = tk.Frame(self.root, bg=BAR_BG, padx=6, pady=6)
        self.bar.place(x=20, y=40)

        row1 = tk.Frame(self.bar, bg=BAR_BG)
        row1.pack(anchor="w")
        row2 = tk.Frame(self.bar, bg=BAR_BG)
        row2.pack(anchor="w", pady=(6, 0))

        handle = tk.Label(row1, text="⠿", bg=BAR_BG, fg="#aaaaaa",
                          font=("Segoe UI", 16), cursor="fleur", padx=4)
        handle.pack(side="left")
        handle.bind("<ButtonPress-1>", self.drag_start)
        handle.bind("<B1-Motion>", self.drag_move)

        self.draw_btn = self.btn(row1, "", lambda: self.set_draw(not self.drawing), width=9)
        self.draw_btn.pack(side="left", padx=(2, 8))

        self.tool_btns = {}
        for key, label in TOOLS:
            b = self.btn(row1, label, lambda k=key: self.set_tool(k))
            b.pack(side="left", padx=2)
            self.tool_btns[key] = b

        self.fill_btn = self.btn(row1, "Fill", self.toggle_fill)
        self.fill_btn.pack(side="left", padx=(8, 2))

        self.swatches = []
        for c in COLORS:
            f = tk.Frame(row2, bg=BAR_BG, padx=2, pady=2)
            f.pack(side="left", padx=1)
            s = tk.Label(f, bg=c, width=2, height=1, cursor="hand2")
            s.pack()
            s.bind("<Button-1>", lambda e, c=c: self.set_color(c))
            self.swatches.append((c, f))

        self.size_btns = []
        for s in SIZES:
            b = self.btn(row2, "●", lambda s=s: self.set_size(s), font=("Segoe UI", 7 + s))
            b.pack(side="left", padx=2)
            self.size_btns.append((s, b))

        self.btn(row2, "↶ Undo", self.undo).pack(side="left", padx=(10, 2))
        self.btn(row2, "Clear", self.clear).pack(side="left", padx=2)
        self.hide_btn = self.btn(row2, "Hide", self.toggle_ink)
        self.hide_btn.pack(side="left", padx=2)
        self.btn(row2, "✕ Quit", self.quit, bg="#7f1d1d").pack(side="left", padx=(10, 0))

    def drag_start(self, e):
        self._dx = e.x_root - self.bar.winfo_x()
        self._dy = e.y_root - self.bar.winfo_y()

    def drag_move(self, e):
        x = max(0, min(e.x_root - self._dx, self.sw - 60))
        y = max(0, min(e.y_root - self._dy, self.sh - 40))
        self.bar.place(x=x, y=y)

    def refresh(self):
        self.draw_btn.config(text="✏ Drawing" if self.drawing else "🖱 Mouse",
                             bg=BTN_ON if self.drawing else BTN_BG)
        for k, b in self.tool_btns.items():
            b.config(bg=BTN_SEL if k == self.tool else BTN_BG)
        self.fill_btn.config(bg=BTN_SEL if self.fill else BTN_BG,
                             text="■ Fill" if self.fill else "□ Fill")
        for c, f in self.swatches:
            f.config(bg="#ffffff" if c == self.color else BAR_BG)
        for s, b in self.size_btns:
            b.config(bg=BTN_SEL if s == self.size else BTN_BG)
        self.hide_btn.config(text="Show" if self.ink_hidden else "Hide")
        cur = {"eraser": "dotbox", "text": "xterm"}.get(self.tool, "pencil" if self.tool == "pen" else "crosshair")
        self.cap.config(cursor=cur)

    # ================= modes =================
    def set_draw(self, on):
        self.drawing = on
        if on:
            if self.ink_hidden:
                self.toggle_ink()
            self.cap.deiconify()
            self.cap.lift()
            self.root.lift()          # ink + toolbar stay above capture layer
            self.root.after(50, self.root.lift)
            self.cap.focus_force()    # so Esc / Ctrl+Z work
        else:
            self.cap.withdraw()
        self.refresh()

    def set_tool(self, t):
        self.tool = t
        if not self.drawing:
            self.set_draw(True)       # picking a tool starts drawing
        self.refresh()

    def set_color(self, c):
        self.color = c
        if self.tool == "eraser":
            self.tool = "pen"
        if not self.drawing:
            self.set_draw(True)
        self.refresh()

    def set_size(self, s):
        self.size = s
        self.refresh()

    def toggle_fill(self):
        self.fill = not self.fill
        self.refresh()

    def toggle_ink(self):
        self.ink_hidden = not self.ink_hidden
        self.cv.itemconfigure("ink", state="hidden" if self.ink_hidden else "normal")
        self.refresh()

    # ================= drawing =================
    def new_tag(self):
        self.count += 1
        tag = f"s{self.count}"
        self.history.append(tag)
        return tag

    def rpress(self, e):
        if not self.drawing:
            return
        self.temp_tool = self.tool
        self.tool = "eraser"
        self.erase(*self.pos(e))

    def rrelease(self, e):
        if self.temp_tool:
            self.tool = self.temp_tool
            self.temp_tool = None

    def pos(self, e):
        # windows are full-screen at 0,0, so screen coords = canvas coords
        return e.x_root - self.root.winfo_rootx(), e.y_root - self.root.winfo_rooty()

    def press(self, e):
        if not self.drawing:
            return
        x, y = self.pos(e)
        if self.tool == "eraser":
            self.erase(x, y)
            return
        if self.tool == "text":
            self.ask_text(x, y)
            return
        self.start = (x, y)
        self.cur = self.new_tag()
        if self.tool == "pen":
            r = self.size / 2
            self.cv.create_oval(x - r, y - r, x + r, y + r, fill=self.color,
                                outline=self.color, tags=(self.cur, "ink"))
            self.last = (x, y)

    def move(self, e):
        if not self.drawing:
            return
        x, y = self.pos(e)
        if self.tool == "eraser":
            self.erase(x, y)
            return
        if not self.start:
            return
        if self.tool == "pen":
            self.cv.create_line(*self.last, x, y, fill=self.color, width=self.size,
                                capstyle="round", joinstyle="round",
                                tags=(self.cur, "ink"))
            self.last = (x, y)
            return
        # shapes: redraw a live preview
        if self.preview:
            self.cv.delete(self.preview)
        x0, y0 = self.start
        shift = bool(e.state & 0x1)
        if self.tool in ("rect", "oval") and shift:
            d = max(abs(x - x0), abs(y - y0))
            x = x0 + (d if x >= x0 else -d)
            y = y0 + (d if y >= y0 else -d)
        self.preview = self.make_shape(x0, y0, x, y)

    def make_shape(self, x0, y0, x1, y1):
        tags = (self.cur, "ink")
        fill = self.color if self.fill else ""
        if self.tool == "line":
            return self.cv.create_line(x0, y0, x1, y1, fill=self.color,
                                       width=self.size, capstyle="round", tags=tags)
        if self.tool == "arrow":
            a = max(10, self.size * 3)
            return self.cv.create_line(x0, y0, x1, y1, fill=self.color, width=self.size,
                                       arrow="last", arrowshape=(a, a * 1.2, a / 2),
                                       capstyle="round", tags=tags)
        if self.tool == "rect":
            return self.cv.create_rectangle(x0, y0, x1, y1, outline=self.color,
                                            width=self.size, fill=fill, tags=tags)
        if self.tool == "oval":
            return self.cv.create_oval(x0, y0, x1, y1, outline=self.color,
                                       width=self.size, fill=fill, tags=tags)

    def release(self, e):
        if self.start and self.tool not in ("pen", "eraser", "text") and not self.preview:
            # simple click with no drag: drop the empty history entry
            if self.history and self.history[-1] == self.cur:
                self.history.pop()
        self.start = self.last = self.preview = self.cur = None

    def erase(self, x, y):
        r = max(10, self.size * 2)
        for item in self.cv.find_overlapping(x - r, y - r, x + r, y + r):
            for tag in self.cv.gettags(item):
                if tag.startswith("s") and tag[1:].isdigit():
                    self.cv.delete(tag)

    def ask_text(self, x, y):
        win = tk.Toplevel(self.root)
        win.title("Add text")
        win.attributes("-topmost", True)
        win.geometry(f"+{int(x)}+{int(y)}")
        tk.Label(win, text="Type your text, then press Return:").pack(padx=10, pady=(10, 4))
        ent = tk.Entry(win, width=34, font=("Segoe UI", 14))
        ent.pack(padx=10, pady=(0, 10))

        def done(_=None):
            t = ent.get().strip()
            win.destroy()
            if t:
                self.cv.create_text(x, y, text=t, fill=self.color, anchor="nw",
                                    font=("Segoe UI", 12 + self.size * 2, "bold"),
                                    tags=(self.new_tag(), "ink"))
            self.root.lift()

        ent.bind("<Return>", done)
        ent.bind("<Escape>", lambda e: (win.destroy(), self.root.lift()))
        win.lift()
        win.after(100, lambda: (win.focus_force(), ent.focus_set()))

    def undo(self):
        while self.history:
            tag = self.history.pop()
            if self.cv.find_withtag(tag):
                self.cv.delete(tag)
                break

    def clear(self):
        self.cv.delete("ink")
        self.history.clear()

    def quit(self):
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    ScreenPen().run()
