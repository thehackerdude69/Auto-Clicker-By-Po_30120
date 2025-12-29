import ctypes
import threading
import time
import json
import tkinter as tk
from tkinter import ttk, filedialog
import webbrowser
from ctypes import wintypes

# ---------------- HIDE CONSOLE ----------------
ctypes.windll.kernel32.FreeConsole()

# ---------------- WINDOWS API ----------------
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

    def click():
        SendInput(1, ctypes.byref(INPUT(INPUT_MOUSE, MOUSEINPUT(0, 0, 0, down, 0, None))), ctypes.sizeof(INPUT))
        SendInput(1, ctypes.byref(INPUT(INPUT_MOUSE, MOUSEINPUT(0, 0, 0, up, 0, None))), ctypes.sizeof(INPUT))

    click()
    if double:
        time.sleep(0.05)
        click()

def set_cursor(x, y):
    ctypes.windll.user32.SetCursorPos(x, y)

def get_cursor():
    pt = wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
    return pt.x, pt.y

# ---------------- STATE ----------------
clicking = False
kill_switch_enabled = False

# ---------------- GUI ----------------
root = tk.Tk()
root.title("PO's Auto Clicker v1 | Roblox Username: po_30120")
root.geometry("700x600")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("default")

# ---------------- VARIABLES ----------------
hours = tk.IntVar(value=0)
minutes = tk.IntVar(value=0)
seconds = tk.IntVar(value=0)
milliseconds = tk.IntVar(value=100)

cps = tk.IntVar(value=10)
max_clicks = tk.IntVar(value=100)

x_var = tk.StringVar()
y_var = tk.StringVar()

status = tk.StringVar(value="OFF")
button = tk.StringVar(value="left")

double = tk.BooleanVar(value=False)
random_delay = tk.BooleanVar(value=False)
fixed_pos = tk.BooleanVar(value=False)
limit_clicks = tk.BooleanVar(value=False)
cps_mode = tk.BooleanVar(value=False)
always_on_top = tk.BooleanVar(value=False)
kill_switch = tk.BooleanVar(value=False)

theme = tk.StringVar(value="Light")
btn_size = tk.StringVar(value="Medium")

# ---------------- THEME ----------------
def apply_theme():
    dark = theme.get() == "Dark"
    bg = "#1e1e1e" if dark else "#f2f2f2"
    fg = "#ffffff" if dark else "#000000"
    root.configure(bg=bg)
    style.configure(".", background=bg, foreground=fg)

def apply_size():
    size = {"Small":9, "Medium":10, "Large":11}[btn_size.get()]
    style.configure("TButton", font=("Segoe UI", size))

theme.trace_add("write", lambda *_: apply_theme())
btn_size.trace_add("write", lambda *_: apply_size())
apply_theme()
apply_size()

# ---------------- CLICK LOGIC ----------------
def interval():
    t = hours.get()*3600 + minutes.get()*60 + seconds.get() + milliseconds.get()/1000
    if cps_mode.get():
        t = 1 / max(1, cps.get())
    if random_delay.get():
        t *= 0.7 + (time.time() % 0.6)
    return max(0.001, t)

def click_loop():
    global clicking
    count = 0
    while clicking:
        if fixed_pos.get() and x_var.get() and y_var.get():
            set_cursor(int(x_var.get()), int(y_var.get()))
        mouse_click(button.get(), double.get())
        count += 1
        if limit_clicks.get() and count >= max_clicks.get():
            stop()
            return
        time.sleep(interval())

def start():
    global clicking
    if clicking:
        return
    clicking = True
    status.set("ON")
    threading.Thread(target=click_loop, daemon=True).start()

def stop():
    global clicking
    clicking = False
    status.set("OFF")

def record():
    x, y = get_cursor()
    x_var.set(x)
    y_var.set(y)

def esc_kill(event):
    if kill_switch.get():
        stop()

root.bind("<Escape>", esc_kill)

# ---------------- LAYOUT ----------------
frame = ttk.Frame(root, padding=15)
frame.pack(fill="both", expand=True)

ttk.Label(frame, text="Click Interval").grid(row=0, column=0, columnspan=6, sticky="w")

labels = ["Hours","Minutes","Seconds","Milliseconds"]
vars_ = [hours,minutes,seconds,milliseconds]
for i,(l,v) in enumerate(zip(labels,vars_)):
    ttk.Label(frame,text=l).grid(row=1,column=i)
    ttk.Entry(frame,textvariable=v,width=6).grid(row=2,column=i)

ttk.Checkbutton(frame,text="CPS Mode",variable=cps_mode).grid(row=3,column=0)
ttk.Entry(frame,textvariable=cps,width=6).grid(row=3,column=1)

ttk.Label(frame,text="Mouse Button").grid(row=4,column=0)
ttk.Combobox(frame,values=["left","right","middle"],textvariable=button,state="readonly",width=8).grid(row=4,column=1)

ttk.Checkbutton(frame,text="Double Click",variable=double).grid(row=4,column=2)
ttk.Checkbutton(frame,text="Random Delay",variable=random_delay).grid(row=4,column=3)

ttk.Checkbutton(frame,text="Fixed Position",variable=fixed_pos).grid(row=5,column=0)
ttk.Entry(frame,textvariable=x_var,width=6).grid(row=5,column=1)
ttk.Entry(frame,textvariable=y_var,width=6).grid(row=5,column=2)
ttk.Button(frame,text="Record",command=record).grid(row=5,column=3)

ttk.Checkbutton(frame,text="Limit Clicks",variable=limit_clicks).grid(row=6,column=0)
ttk.Entry(frame,textvariable=max_clicks,width=6).grid(row=6,column=1)

ttk.Checkbutton(frame,text="Always On Top",variable=always_on_top,
    command=lambda: root.attributes("-topmost", always_on_top.get())
).grid(row=7,column=0)

ttk.Checkbutton(frame,text="Kill Switch (ESC)",variable=kill_switch).grid(row=7,column=1)

ttk.Button(frame,text="START",command=start).grid(row=8,column=0,pady=10)
ttk.Button(frame,text="STOP",command=stop).grid(row=8,column=1)

ttk.Label(frame,text="Status:").grid(row=8,column=2)
ttk.Label(frame,textvariable=status).grid(row=8,column=3)

ttk.Label(frame,text="Theme").grid(row=9,column=0)
ttk.Combobox(frame,values=["Light","Dark"],textvariable=theme,state="readonly").grid(row=9,column=1)

ttk.Label(frame,text="Button Size").grid(row=9,column=2)
ttk.Combobox(frame,values=["Small","Medium","Large"],textvariable=btn_size,state="readonly").grid(row=9,column=3)

# ---------------- HELP ----------------
def help_win():
    h=tk.Toplevel(root)
    h.title("Help & Credits")
    h.geometry("350x200")
    ttk.Label(h,text="PO's Auto Clicker v1",font=("Segoe UI",11,"bold")).pack(pady=5)
    ttk.Label(h,text="Made by Samuel").pack()
    ttk.Button(h,text="YouTube: CampCooking13",
        command=lambda:webbrowser.open("https://www.youtube.com/@CampCooking13")).pack(pady=5)
    ttk.Button(h,text="GitHub Page",
        command=lambda:webbrowser.open("https://github.com/thehackerdude69/My-Auto-Clicker")).pack()

ttk.Button(root,text="Help",command=help_win).place(relx=1,rely=1,anchor="se",x=-10,y=-10)

root.protocol("WM_DELETE_WINDOW", lambda:(stop(),root.destroy()))
root.mainloop()
