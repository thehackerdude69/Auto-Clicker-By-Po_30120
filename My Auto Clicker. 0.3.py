import ctypes
import threading
import time
import json
import tkinter as tk
from tkinter import ttk, filedialog
import webbrowser

# ---------------- HIDE CONSOLE ----------------
ctypes.windll.kernel32.FreeConsole()

# ---------------- WINDOWS MOUSE API ----------------
SendInput = ctypes.windll.user32.SendInput

INPUT_MOUSE = 0
LEFT_DOWN, LEFT_UP = 0x2, 0x4
RIGHT_DOWN, RIGHT_UP = 0x8, 0x10
MIDDLE_DOWN, MIDDLE_UP = 0x20, 0x40

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]

class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong), ("mi", MOUSEINPUT)]

def mouse_click(button, double=False):
    if button == "left":
        down, up = LEFT_DOWN, LEFT_UP
    elif button == "right":
        down, up = RIGHT_DOWN, RIGHT_UP
    else:
        down, up = MIDDLE_DOWN, MIDDLE_UP

    def click_once():
        SendInput(1, ctypes.byref(INPUT(INPUT_MOUSE, MOUSEINPUT(0, 0, 0, down, 0, None))), ctypes.sizeof(INPUT))
        SendInput(1, ctypes.byref(INPUT(INPUT_MOUSE, MOUSEINPUT(0, 0, 0, up, 0, None))), ctypes.sizeof(INPUT))

    click_once()
    if double:
        click_once()

def set_cursor(x, y):
    ctypes.windll.user32.SetCursorPos(x, y)

def get_cursor():
    pt = ctypes.wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y

# ---------------- STATE ----------------
clicking = False
auto_button_active = False
always_on_top = False
kill_switch = False

# ---------------- GUI ----------------
root = tk.Tk()
root.title("PO's Auto Clicker v1")
root.geometry("700x600")
root.resizable(False, False)

style = ttk.Style()

# ---------------- VARIABLES ----------------
hours_var = tk.IntVar(value=0)
minutes_var = tk.IntVar(value=0)
seconds_var = tk.IntVar(value=0)
milliseconds_var = tk.IntVar(value=100)

cps_var = tk.IntVar(value=10)
cps_mode_var = tk.BooleanVar(value=False)
random_var = tk.BooleanVar(value=False)
double_var = tk.BooleanVar(value=False)
fixed_var = tk.BooleanVar(value=False)
limit_var = tk.BooleanVar(value=False)
max_clicks_var = tk.IntVar(value=100)
button_var = tk.StringVar(value="left")
x_var = tk.StringVar()
y_var = tk.StringVar()
status_var = tk.StringVar(value="OFF")
theme_var = tk.StringVar(value="Light")
size_var = tk.StringVar(value="Medium")

always_on_top_var = tk.BooleanVar(value=False)
auto_button_var = tk.BooleanVar(value=False)
kill_switch_var = tk.BooleanVar(value=False)

# -------- BETA VARIABLES --------
beta_extreme_var = tk.BooleanVar(value=False)
beta_busy_loop_var = tk.BooleanVar(value=False)
beta_burst_var = tk.IntVar(value=1)

# ---------------- THEMES ----------------
def apply_theme():
    dark = theme_var.get() == "Dark"
    bg = "#1e1e1e" if dark else "#f2f2f2"
    fg = "#ffffff" if dark else "#000000"
    root.configure(bg=bg)
    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg)
    style.configure("TCheckbutton", background=bg, foreground=fg)
    style.configure("TButton", background=bg)

def apply_button_size():
    size = size_var.get()
    font = ("Segoe UI", 9 if size == "Small" else 10 if size == "Medium" else 11)
    style.configure("TButton", font=font)

# ---------------- CLICK LOOP ----------------
def get_total_interval():
    if beta_extreme_var.get():
        return 0.0

    total = hours_var.get() * 3600 + minutes_var.get() * 60 + seconds_var.get() + milliseconds_var.get() / 1000
    if cps_mode_var.get() and cps_var.get() > 0:
        total = 1 / cps_var.get()
    if random_var.get():
        total *= 0.8 + (0.4 * (time.time() % 1))
    return max(0.001, total)

def click_loop():
    global clicking
    count = 0
    while clicking:
        if kill_switch_var.get():
            stop_clicking()
            return

        if fixed_var.get() and x_var.get() and y_var.get():
            set_cursor(int(x_var.get()), int(y_var.get()))

        bursts = beta_burst_var.get() if beta_extreme_var.get() else 1
        for _ in range(max(1, bursts)):
            mouse_click(button_var.get(), double_var.get())
            count += 1
            if limit_var.get() and count >= max_clicks_var.get():
                stop_clicking()
                return

        if auto_button_var.get():
            # Example: move to recorded button position
            if x_var.get() and y_var.get():
                set_cursor(int(x_var.get()), int(y_var.get()))
                mouse_click(button_var.get(), double_var.get())

        if not beta_busy_loop_var.get():
            time.sleep(get_total_interval())

def start_clicking():
    global clicking
    if clicking:
        return
    clicking = True
    status_var.set("ON")
    threading.Thread(target=click_loop, daemon=True).start()

def stop_clicking():
    global clicking
    clicking = False
    status_var.set("OFF")

def record_position():
    x, y = get_cursor()
    x_var.set(x)
    y_var.set(y)

# ---------------- PROFILES ----------------
def save_profile():
    data = {k: v.get() for k, v in {
        "hours": hours_var,
        "minutes": minutes_var,
        "seconds": seconds_var,
        "milliseconds": milliseconds_var,
        "cps": cps_var,
        "cps_mode": cps_mode_var,
        "random": random_var,
        "double": double_var,
        "button": button_var,
        "fixed": fixed_var,
        "x": x_var,
        "y": y_var,
        "limit": limit_var,
        "max_clicks": max_clicks_var,
        "theme": theme_var,
        "size": size_var,
        "always_on_top": always_on_top_var,
        "auto_button": auto_button_var,
        "kill_switch": kill_switch_var,
        "beta_extreme": beta_extreme_var,
        "beta_busy_loop": beta_busy_loop_var,
        "beta_burst": beta_burst_var
    }.items()}
    path = filedialog.asksaveasfilename(defaultextension=".json")
    if path:
        json.dump(data, open(path, "w"), indent=4)

def load_profile():
    path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
    if path:
        data = json.load(open(path))
        hours_var.set(data.get("hours",0))
        minutes_var.set(data.get("minutes",0))
        seconds_var.set(data.get("seconds",0))
        milliseconds_var.set(data.get("milliseconds",100))
        cps_var.set(data.get("cps",10))
        cps_mode_var.set(data.get("cps_mode",False))
        random_var.set(data.get("random",False))
        double_var.set(data.get("double",False))
        button_var.set(data.get("button","left"))
        fixed_var.set(data.get("fixed",False))
        x_var.set(data.get("x",""))
        y_var.set(data.get("y",""))
        limit_var.set(data.get("limit",False))
        max_clicks_var.set(data.get("max_clicks",100))
        theme_var.set(data.get("theme","Light"))
        size_var.set(data.get("size","Medium"))
        always_on_top_var.set(data.get("always_on_top",False))
        auto_button_var.set(data.get("auto_button",False))
        kill_switch_var.set(data.get("kill_switch",False))
        beta_extreme_var.set(data.get("beta_extreme",False))
        beta_busy_loop_var.set(data.get("beta_busy_loop",False))
        beta_burst_var.set(data.get("beta_burst",1))

# ---------------- LAYOUT ----------------
main = ttk.Frame(root, padding=15)
main.pack(fill="both", expand=True)

ttk.Label(main, text="Click Settings", font=("Segoe UI", 12, "bold")).grid(row=0, column=0, columnspan=6, sticky="w")

# Interval Inputs
labels = ["Hours", "Minutes", "Seconds", "Milliseconds"]
vars_ = [hours_var, minutes_var, seconds_var, milliseconds_var]
for i, (l, v) in enumerate(zip(labels, vars_)):
    ttk.Label(main, text=l).grid(row=1 + i // 4, column=(i % 4) * 2)
    ttk.Entry(main, textvariable=v, width=6).grid(row=1 + i // 4, column=(i % 4) * 2 + 1)

ttk.Checkbutton(main, text="CPS Mode", variable=cps_mode_var).grid(row=3, column=0)
ttk.Entry(main, textvariable=cps_var, width=6).grid(row=3, column=1)
ttk.Checkbutton(main, text="Random Delay", variable=random_var).grid(row=4, column=0)
ttk.Checkbutton(main, text="Double Click", variable=double_var).grid(row=4, column=1)

ttk.Checkbutton(main, text="Fixed Position", variable=fixed_var).grid(row=5, column=0)
ttk.Entry(main, textvariable=x_var, width=6).grid(row=5, column=1)
ttk.Entry(main, textvariable=y_var, width=6).grid(row=5, column=2)
ttk.Button(main, text="Record", command=record_position).grid(row=5, column=3)

ttk.Checkbutton(main, text="Limit Clicks", variable=limit_var).grid(row=6, column=0)
ttk.Entry(main, textvariable=max_clicks_var, width=6).grid(row=6, column=1)

ttk.Button(main, text="START", command=start_clicking).grid(row=7, column=0, pady=10)
ttk.Button(main, text="STOP", command=stop_clicking).grid(row=7, column=1)
ttk.Button(main, text="Save Profile", command=save_profile).grid(row=7, column=2)
ttk.Button(main, text="Load Profile", command=load_profile).grid(row=7, column=3)

ttk.Label(main, text="Status:").grid(row=8, column=0)
ttk.Label(main, textvariable=status_var).grid(row=8, column=1)

# Appearance Settings
settings = ttk.LabelFrame(main, text="Appearance")
settings.grid(row=9, column=0, columnspan=6, pady=10, sticky="ew")
ttk.Label(settings, text="Theme").grid(row=0, column=0)
ttk.Combobox(settings, values=["Light", "Dark"], textvariable=theme_var, state="readonly").grid(row=0, column=1)
ttk.Label(settings, text="Button Size").grid(row=0, column=2)
ttk.Combobox(settings, values=["Small", "Medium", "Large"], textvariable=size_var, state="readonly").grid(row=0, column=3)
ttk.Checkbutton(settings, text="Always on Top", variable=always_on_top_var, command=lambda: root.attributes("-topmost", always_on_top_var.get())).grid(row=1,column=0)
ttk.Checkbutton(settings, text="Auto Click Button", variable=auto_button_var).grid(row=1,column=1)
ttk.Checkbutton(settings, text="Kill Switch", variable=kill_switch_var).grid(row=1,column=2)

theme_var.trace_add("write", lambda *_: apply_theme())
size_var.trace_add("write", lambda *_: apply_button_size())
apply_theme()
apply_button_size()

# ---------------- HELP ----------------
def open_help():
    h = tk.Toplevel(root)
    h.title("Help & Credits")
    h.geometry("400x220")
    ttk.Label(h, text="PO's Auto Clicker v1", font=("Segoe UI", 11, "bold")).pack(pady=5)
    ttk.Label(h, text="Made by Samuel").pack()
    ttk.Label(h, text="Roblox Username: po_30120").pack()
    ttk.Button(h, text="YouTube: CampCooking13", command=lambda: webbrowser.open("https://www.youtube.com/@CampCooking13")).pack(pady=5)
    ttk.Button(h, text="Main GitHub Page", command=lambda: webbrowser.open("https://github.com/thehackerdude69/My-Auto-Clicker")).pack()

# ---------------- BETA ----------------
def open_beta():
    b = tk.Toplevel(root)
    b.title("⚠ Beta Testing – Extreme Mode")
    b.geometry("420x260")
    ttk.Label(b, text="⚠ WARNING", foreground="red", font=("Segoe UI", 11, "bold")).pack(pady=5)
    ttk.Label(b, text="These features may freeze or crash your PC.\nUse at your own risk.").pack()
    ttk.Checkbutton(b, text="Enable EXTREME Speed Mode", variable=beta_extreme_var).pack(anchor="w", pady=5)
    ttk.Checkbutton(b, text="Unsafe Busy Loop (NO SLEEP)", variable=beta_busy_loop_var).pack(anchor="w")
    ttk.Label(b, text="Burst Clicks per Loop").pack(anchor="w", pady=5)
    ttk.Spinbox(b, from_=1, to=1000, textvariable=beta_burst_var, width=10).pack(anchor="w")

# ---------------- BUTTONS ----------------
ttk.Button(root, text="Help", command=open_help).place(relx=1, rely=1, anchor="se", x=-10, y=-10)
ttk.Button(root, text="Beta", command=open_beta).place(relx=1, rely=1, anchor="se", x=-80, y=-10)

# ---------------- EXIT ----------------
root.protocol("WM_DELETE_WINDOW", lambda: (stop_clicking(), root.destroy()))
root.mainloop()
