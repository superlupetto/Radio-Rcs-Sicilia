import os
import sys
import subprocess
import time

# --- STEP 1: AUTO-INSTALLAZIONE LIBRERIA PYTHON ---
try:
    import vlc
except ImportError:
    print("Modulo VLC mancante. Installazione automatica in corso...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-vlc"])
    # Riavvia lo script dopo l'installazione per caricare il modulo
    os.execv(sys.executable, ['python'] + sys.argv)

import tkinter as tk
from tkinter import ttk, messagebox
import random
import webbrowser

# =========================
# CONFIGURAZIONE STAZIONI
# =========================
STATIONS = {
    "Radio RCS Sicilia": "http://sr10.inmystream.info:8049/stream"
}

class MiniPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Liquid Radio")
        
        # Setup Finestra
        self.root.geometry("380x300")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.98)
        self.root.configure(bg="#F0F2F5")

        self.accent_color = "#007AFF" 
        self.bg_color = "#FFFFFF"
        self.is_playing = False
        self.current_station = list(STATIONS.keys())[0]
        
        # --- STEP 2: CONTROLLO SOFTWARE VLC ---
        try:
            self.instance = vlc.Instance("--network-caching=2000 --quiet")
            self.player = self.instance.media_player_new()
        except Exception:
            self.player = None
            messagebox.showerror("VLC non trovato", 
                "Devi installare VLC Media Player sul PC (versione 64-bit).\n"
                "Sto aprendo la pagina di download per te.")
            webbrowser.open("https://www.videolan.org/vlc/")

        self.offset_x = 0
        self.offset_y = 0
        self.create_widgets()
        self.animate()
        self.update_now_playing()

    def start_move(self, event):
        if event.widget.winfo_class() not in ('Button', 'TScale'):
            self.offset_x = event.x
            self.offset_y = event.y

    def do_move(self, event):
        if event.widget.winfo_class() not in ('Button', 'TScale'):
            x = self.root.winfo_pointerx() - self.offset_x
            y = self.root.winfo_pointery() - self.offset_y
            self.root.geometry(f"+{x}+{y}")

    def create_widgets(self):
        self.main_card = tk.Frame(self.root, bg=self.bg_color, bd=0)
        self.main_card.place(relx=0.5, rely=0.5, width=360, height=280, anchor="center")
        self.main_card.bind("<Button-1>", self.start_move)
        self.main_card.bind("<B1-Motion>", self.do_move)

        # Pulsante Chiudi
        close_btn = tk.Label(self.main_card, text="✕", fg="#BDC3C7", bg=self.bg_color, font=("Arial", 11, "bold"), cursor="hand2")
        close_btn.place(x=330, y=10)
        close_btn.bind("<Button-1>", lambda e: self.root.destroy())

        header = tk.Label(self.main_card, text="Radio", fg="#8E8E93", bg=self.bg_color, font=("Helvetica", 8, "bold"))
        header.pack(pady=(20, 0))

        self.station_label = tk.Label(self.main_card, text=self.current_station, fg="#1D1D1F", bg=self.bg_color, font=("Helvetica", 16, "bold"))
        self.station_label.pack(pady=(2, 0))

        self.now_playing = tk.Label(self.main_card, text="Pronto a suonare", fg=self.accent_color, bg=self.bg_color, font=("Helvetica", 9), wraplength=300)
        self.now_playing.pack(pady=(2, 10))

        # Visualizer
        self.canvas = tk.Canvas(self.main_card, width=280, height=45, bg=self.bg_color, highlightthickness=0)
        self.canvas.pack(pady=5)
        self.bars = []
        for i in range(35):
            x = i * 8
            bar = self.canvas.create_rectangle(x, 43, x + 4, 45, fill="#E5E5EA", outline="")
            self.bars.append(bar)

        style = ttk.Style()
        style.theme_use('default')
        style.configure("TScale", background=self.bg_color, troughcolor="#F2F2F7", borderwidth=0, thickness=8)
        
        self.vol_slider = ttk.Scale(self.main_card, from_=0, to=100, orient="horizontal", command=self.set_volume, length=220, style="TScale")
        self.vol_slider.set(70)
        self.vol_slider.pack(pady=1)

        ctrl_frame = tk.Frame(self.main_card, bg=self.bg_color)
        ctrl_frame.pack(pady=10)

        self.play_btn = tk.Button(ctrl_frame, text="▶", command=self.play, bg=self.accent_color, fg="white", 
                                 activebackground="#0051FF", font=("Arial", 16, "bold"), relief="flat", width=5)
        self.play_btn.pack(side="left", padx=10)
        
        tk.Button(ctrl_frame, text="⏹", command=self.stop, font=("Arial", 14), relief="flat", bg="#F2F2F7", cursor="hand2", width=4).pack(side="left", padx=5)

    def set_volume(self, val):
        if self.player:
            self.player.audio_set_volume(int(float(val)))

    def play(self):
        if not self.player:
            messagebox.showwarning("VLC Mancante", "Installa VLC Media Player e riavvia il programma.")
            return
        try:
            url = STATIONS[self.current_station]
            media = self.instance.media_new(url)
            self.player.set_media(media)
            self.player.play()
            self.is_playing = True
            self.play_btn.config(text="⏸", command=self.pause)
            for bar in self.bars: self.canvas.itemconfig(bar, fill=self.accent_color)
        except: pass

    def pause(self):
        if self.player:
            self.player.pause()
            self.is_playing = False
            self.play_btn.config(text="▶", command=self.play)

    def stop(self):
        if self.player: self.player.stop()
        self.is_playing = False
        self.play_btn.config(text="▶", command=self.play)
        self.now_playing.config(text="Stop")
        for bar in self.bars: self.canvas.itemconfig(bar, fill="#E5E5EA")

    def animate(self):
        if self.is_playing:
            for bar in self.bars:
                h = random.randint(5, 40)
                x0, _, x1, _ = self.canvas.coords(bar)
                self.canvas.coords(bar, x0, 45 - h, x1, 45)
        self.root.after(100, self.animate)

    def update_now_playing(self):
        if self.player and self.is_playing:
            media = self.player.get_media()
            if media:
                media.parse_with_options(vlc.MediaParseFlag.fetch_network, 0)
                meta = media.get_meta(vlc.Meta.NowPlaying)
                if meta: self.now_playing.config(text=meta)
        self.root.after(4000, self.update_now_playing)

if __name__ == "__main__":
    root = tk.Tk()
    app = MiniPlayer(root)
    root.mainloop()