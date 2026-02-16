import pyautogui
from time import sleep, time
from random import randint
import threading
import tkinter as tk
from tkinter import messagebox
import ctypes  # For Windows API

# Get the screen size
screen_width, screen_height = pyautogui.size()

class MouseMoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple")
        self.is_running = False
        self.thread = None

        self.interval_var = tk.DoubleVar(value=1.0)
        self.duration_var = tk.DoubleVar(value=0)  # in minutes

        tk.Label(root, text="Interval (seconds):").pack(pady=5)
        tk.Entry(root, textvariable=self.interval_var, width=10).pack(pady=5)
        tk.Label(root, text="Run Duration (minutes, 0=unlimited):").pack(pady=5)
        tk.Entry(root, textvariable=self.duration_var, width=10).pack(pady=5)
        self.start_btn = tk.Button(root, text="Start", command=self.start)
        self.start_btn.pack(pady=5)
        self.stop_btn = tk.Button(root, text="Stop", command=self.stop, state=tk.DISABLED)
        self.stop_btn.pack(pady=5)

        # Bind Ctrl+Q to stop
        self.root.bind('<Control-q>', lambda event: self.stop())
        tk.Label(root, text="Press Ctrl+Q to stop").pack(pady=5)

        self.prevent_sleep = True  # New: Prevent sleep toggle
        self.prevent_sleep_var = tk.BooleanVar(value=True)
        tk.Checkbutton(root, text="Prevent Sleep (Windows)", variable=self.prevent_sleep_var).pack(pady=5)

    def move_mouse(self):
        start_time = time()
        duration = self.duration_var.get() * 60  # convert minutes to seconds
        ES_CONTINUOUS = 0x80000000
        ES_SYSTEM_REQUIRED = 0x00000001
        ES_DISPLAY_REQUIRED = 0x00000002
        set_thread_execution_state = getattr(ctypes.windll.kernel32, 'SetThreadExecutionState', None)
        try:
            while self.is_running:
                if self.prevent_sleep_var.get() and set_thread_execution_state:
                    set_thread_execution_state(ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED)
                if duration > 0 and (time() - start_time) >= duration:
                    self.root.after(0, self.stop)
                    break
                x = randint(0, screen_width - 1)
                y = randint(0, screen_height - 1)
                pyautogui.moveTo(x, y)
                sleep(self.interval_var.get())
        finally:
            if set_thread_execution_state:
                set_thread_execution_state(ES_CONTINUOUS)  # Clear on exit

    def start(self):
        if not self.is_running:
            self.is_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.thread = threading.Thread(target=self.move_mouse, daemon=True)
            self.thread.start()

    def stop(self):
        if self.is_running:
            self.is_running = False
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            messagebox.showinfo("Simple", "Stopped.")

def main():
    root = tk.Tk()
    app = MouseMoverApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()