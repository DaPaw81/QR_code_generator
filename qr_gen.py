"""
Fenix QR Code Generator
Author: Dawid Pawlak
Version: 1.0
Created: 2025-10-28
Description:
    A simple Tkinter-based QR code generator with live preview,
    theme customization, and optional logo embedding.
"""

import tkinter as tk
import json
import sys
import os
from tkinter import ttk, filedialog, colorchooser
from PIL import Image, ImageTk
from PIL.Image import Resampling
from qrcode.main import QRCode


# Thanks to https://stackoverflow.com/questions/31836104/pyinstaller-and-onefile-how-to-include-an-image-in-the-exe-file
def resource_path(relative_path: str) -> str:
    """
    Get absolute path to resource, works for dev and for PyInstaller bundle.
    """
    try:
        # When running in a PyInstaller create _MEIPASS - temp folder
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


THEME = {
    "dark": {
        "bg_main": "#2B2B2B",
        "bg_menu": "#3C3F41",
        "bg_button": "#4B4B4B",
        "bg_hover": "#5E5E5E",
        "fg_button": "#FFFFFF",
        "fg_accent": "#FFCC00",
    },

    "blue_accent": {
        "bg_main": "#1E1E2F",
        "bg_menu": "#252547",
        "bg_button": "#303062",
        "bg_hover": "#3A3A7D",
        "fg_button": "#FFFFFF",
        "fg_accent": "#00BFFF",
    },

    "red_accent": {
        "bg_main": "#2B1B1B",
        "bg_menu": "#3C1F1F",
        "bg_button": "#552626",
        "bg_hover": "#733232",
        "fg_button": "#FFFFFF",
        "fg_accent": "#FF5C5C",
    },

    "orange_accent": {
        "bg_main": "#2E2314",
        "bg_menu": "#3F2E16",
        "bg_button": "#5A3B18",
        "bg_hover": "#7A4E1C",
        "fg_button": "#FFFFFF",
        "fg_accent": "#FFA500",
    }
}


def get_config_path() -> str:
    """Return a writable path for the user config file."""
    # If running from PyInstaller, store next to .exe
    if getattr(sys, 'frozen', False):
        app_dir = os.path.dirname(sys.executable)
    else:
        app_dir = os.path.abspath(".")
    return os.path.join(app_dir, "user_config.json")


CONFIG_FILE = get_config_path()
DEFAULT_CONFIG_PATH = resource_path("assets/config.json")


def load_config():
    """Load user config if it exists, otherwise load default bundled config."""

    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    try:
        with open(DEFAULT_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {"theme": "dark", "qr_color": "black"}


def save_config(config):
    """Save user config to writable file next to .exe."""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4)
    except IOError as e:
        print("Failed to save config:", e)


# ----------------- MAIN APP -----------------
class GUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.config_data = load_config()
        self.theme_name = self.config_data["theme"]
        self.theme = THEME[self.theme_name]
        self.qr_color = self.config_data.get("qr_color", "black")

        self.title("QR Code Generator")
        self.geometry("900x700")
        self.configure(bg=self.theme["bg_main"])
        self.minsize(900, 700)
        self.maxsize(900, 700)
        self.iconbitmap(resource_path("assets/icon.ico"))
        # Layout
        self.menu = Menu(self, self.theme, self.change_theme, self.add_logo, self.save_qr, self.quit_app)

        self.content = QRContent(self, self.theme, self.qr_color)

        self.footer = tk.Label(
            self,
            text="© 2025 QR Code Generator by Dawid Pawlak",
            bg=self.theme["bg_main"],
            fg=self.theme["fg_button"],
            font=('Segue UI', 8)
        )
        self.footer.place(relx=0.38, rely=0.97, anchor='center')

        self.mainloop()

    def change_theme(self, new_theme):
        if new_theme not in THEME:
            return
        self.theme_name = new_theme
        self.theme = THEME[new_theme]
        self.configure(bg=self.theme["bg_main"])
        self.menu.update_theme(self.theme)
        self.content.update_theme(self.theme)
        self.config_data["theme"] = new_theme
        self.footer.configure(bg=self.theme["bg_main"], fg=self.theme["fg_button"])
        save_config(self.config_data)

    def change_qr_color(self):
        """Let user choose new QR color."""
        color = colorchooser.askcolor(title="Choose QR Color")[1]
        if color:
            self.qr_color = color
            self.config_data["qr_color"] = color
            save_config(self.config_data)
            self.content.qr_color = color
            self.content.update_qr_preview()

    def add_logo(self):
        """Let the user choose a logo image file."""
        file_path = filedialog.askopenfilename(
            title="Select Logo Image",
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")],
        )
        if file_path:
            self.content.logo_path = file_path
            self.content.enable_logo_checkbox()
            self.content.update_qr_preview()

    def save_qr(self):
        """Save QR to file."""
        if self.content.qr_image is None:
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            title="Save QR Code"
        )
        if file_path:
            self.content.qr_image_pil.save(file_path)

    def quit_app(self):
        self.destroy()


# ----------------- SIDEBAR -----------------
class Menu(tk.Frame):
    def __init__(self, parent, theme, change_theme_cb, add_logo_cb, save_qr_cb, exit_cb):
        super().__init__(parent, bg=theme["bg_menu"])
        self.theme = theme
        self.change_theme_cb = change_theme_cb
        self.add_logo_cb = add_logo_cb
        self.save_qr_cb = save_qr_cb
        self.exit_cb = exit_cb

        self.place(x=0, y=0, relwidth=0.25, relheight=1)
        self.columnconfigure(0, weight=1)
        for i in range(6):
            self.rowconfigure(i, weight=1)

        # --- Sidebar Buttons ---
        self.create_button("Add Logo", 0, self.add_logo_cb)
        self.create_button("Save QR Code", 1, self.save_qr_cb)
        self.create_button("Exit", 2, self.exit_cb)

        # --- Setting up frames ---
        theme_frame = tk.Frame(self, bg=theme["bg_menu"])
        theme_frame.grid(row=5, column=0, sticky='s', pady=(30, 20))

        ttk.Label(
            theme_frame,
            text="Theme:",
            background=theme["bg_menu"],
            foreground=theme["fg_button"],
            font=('Segue UI', 9, 'bold')
        ).pack(side='left', padx=(0, 6))

        self.theme_selector = ttk.Combobox(theme_frame, values=list(THEME.keys()), state="readonly", width=12)
        self.theme_selector.set("dark")
        self.theme_selector.pack(side='left')
        self.theme_selector.bind("<<ComboboxSelected>>", lambda e: self.change_theme_cb(self.theme_selector.get()))

    # -----------------------------------------------------------
    def create_button(self, text, row, command):
        btn = tk.Button(
            self, text=text, command=command,
            bg=self.theme["bg_button"], fg=self.theme["fg_button"],
            activebackground=self.theme["bg_hover"],
            activeforeground=self.theme["fg_accent"],
            relief="flat", font=('Segue UI', 10, 'bold')
        )
        btn.grid(row=row, column=0, sticky='ew', padx=20, pady=8, ipady=8)
        btn.bind("<Enter>", lambda e: e.widget.config(bg=self.theme["bg_hover"]))
        btn.bind("<Leave>", lambda e: e.widget.config(bg=self.theme["bg_button"]))

    # -----------------------------------------------------------
    def update_theme(self, new_theme):
        """Apply new theme colors to all sidebar widgets."""
        self.theme = new_theme
        self.configure(bg=new_theme["bg_menu"])

        for child in self.winfo_children():
            if isinstance(child, tk.Button):
                child.configure(
                    bg=new_theme["bg_button"],
                    fg=new_theme["fg_button"],
                    activebackground=new_theme["bg_hover"],
                    activeforeground=new_theme["fg_accent"],
                )
            elif isinstance(child, tk.Frame):
                # update background for the theme frame and its label
                child.configure(bg=new_theme["bg_menu"])
                for sub in child.winfo_children():
                    if isinstance(sub, ttk.Label):
                        sub.configure(background=new_theme["bg_menu"], foreground=new_theme["fg_button"])


# ----------------- QR CONTENT -----------------
class QRContent(tk.Frame):
    def __init__(self, parent, theme, qr_color):
        super().__init__(parent, bg=theme["bg_main"])
        self.theme = theme
        self.qr_color = qr_color
        self.logo_path: str | None = None
        self.qr_image = None
        self.qr_image_pil = None
        self.update_after_id = None

        # Variables
        self.logo_scale = tk.DoubleVar(value=0.2)
        self.show_logo = tk.BooleanVar(value=False)
        self.dark_color = "#000000"
        self.light_color = "#FFFFFF"

        self.place(relx=0.25, rely=0, relwidth=0.75, relheight=1)

        # --- Input Field ---
        tk.Label(
            self, text="Enter text or URL:",
            bg=theme["bg_main"], fg=theme["fg_button"],
            font=('Segue UI', 11, 'bold')
        ).pack(pady=(50, 10))

        self.entry = tk.Entry(
            self, font=('Segue UI', 11), relief='flat',
            bg='white', fg='black', width=50, justify='center'
        )
        self.entry.pack(pady=10)
        self.entry.bind("<KeyRelease>", self.schedule_qr_update)

        # --- QR Preview Area (fixed space) ---
        self.preview_frame = tk.Frame(self, bg=theme["bg_main"], height=300)
        self.preview_frame.pack(pady=(20, 10), fill='x')

        self.preview_frame.pack_propagate(False)

        self.qr_preview = tk.Label(self.preview_frame, bg=theme["bg_main"])
        self.qr_preview.pack(expand=True)

        # --- Logo Size Slider ---
        self.logo_label = tk.Label(
            self, text=f"Logo Size: {int(self.logo_scale.get()*100)}%",
            bg=theme["bg_main"], fg=theme["fg_button"],
            font=('Segue UI', 9, 'bold')
        )
        self.logo_label.pack(pady=(10, 0))

        self.logo_slider = ttk.Scale(
            self, from_=0.05, to=0.5, variable=self.logo_scale,
            command=self.on_logo_slider_change, orient='horizontal', length=250
        )
        self.logo_slider.pack(pady=10)

        # --- Show/Hide Checkbox  ---
        self.logo_checkbox = ttk.Checkbutton(
            self, text="Show Logo", variable=self.show_logo,
            command=self.toggle_logo_visibility, state="disabled"
        )
        self.logo_checkbox.pack(pady=(5, 15))

        # --- Color Pickers ---
        color_frame = tk.Frame(self, bg=theme["bg_main"])
        color_frame.pack(pady=(5, 0))
        ttk.Button(color_frame, text="Dark Color", command=self.choose_dark_color).grid(row=0, column=0, padx=5)
        ttk.Button(color_frame, text="Light Color", command=self.choose_light_color).grid(row=0, column=1, padx=5)

    # ------------------------------------------------------------
    def on_logo_slider_change(self, _=None):
        self.logo_label.config(text=f"Logo Size: {int(self.logo_scale.get()*100)}%")
        self.update_qr_preview()

    def choose_dark_color(self):
        color = colorchooser.askcolor(title="Choose QR Dark Color")[1]
        if color:
            self.dark_color = color
            self.update_qr_preview()

    def choose_light_color(self):
        color = colorchooser.askcolor(title="Choose QR Light Color")[1]
        if color:
            self.light_color = color
            self.update_qr_preview()

    def schedule_qr_update(self, _=None):
        if self.update_after_id:
            self.after_cancel(self.update_after_id)
        self.update_after_id = self.after(300, self.update_qr_preview)

    # ------------------------------------------------------------
    def toggle_logo_visibility(self):
        """Update checkbox text and refresh QR preview."""
        if self.show_logo.get():
            self.logo_checkbox.config(text="Hide Logo")
        else:
            self.logo_checkbox.config(text="Show Logo")
        self.update_qr_preview()

    # ------------------------------------------------------------
    def update_qr_preview(self):
        """Generate and display QR code with optional logo."""
        text = self.entry.get().strip()
        if not text:
            self.qr_preview.config(image='', text='')
            return

        qr = QRCode(version=1, box_size=10, border=3)
        qr.add_data(text)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color=self.dark_color, back_color=self.light_color).convert("RGBA")

        # Add logo
        if self.show_logo.get() and self.logo_path and os.path.exists(self.logo_path):
            logo = Image.open(self.logo_path).convert("RGBA")
            scale_factor = self.logo_scale.get()
            logo_size = int(qr_img.size[0] * scale_factor)
            logo = logo.resize((logo_size, logo_size), Resampling.LANCZOS)
            pos = ((qr_img.size[0] - logo_size)//2, (qr_img.size[1]-logo_size)//2)
            qr_img.paste(logo, pos, mask=logo)

        final_img = qr_img.convert("RGB")
        self.qr_image_pil = final_img
        preview_resized = final_img.resize((250, 250), Resampling.LANCZOS)
        self.qr_image = ImageTk.PhotoImage(preview_resized)
        self.qr_preview.config(image=self.qr_image)
        self.qr_preview.image = self.qr_image

    # ------------------------------------------------------------
    def enable_logo_checkbox(self):
        """Enable the logo checkbox when a logo is loaded."""
        self.logo_checkbox.config(state="normal")
        self.show_logo.set(True)
        self.logo_checkbox.config(text="Hide Logo")

    # ------------------------------------------------------------
    def update_theme(self, new_theme):
        self.theme = new_theme
        self.configure(bg=new_theme["bg_main"])
        self.preview_frame.configure(bg=new_theme["bg_main"])
        self.qr_preview.configure(bg=new_theme["bg_main"])
        self.logo_label.configure(bg=new_theme["bg_main"], fg=new_theme["fg_button"])


if __name__ == "__main__":
    GUI()
