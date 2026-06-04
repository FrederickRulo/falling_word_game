"""
╔══════════════════════════════════╗
║   FALLING WORD GAME  — Python    ║
║   Requires: Python 3.8+          ║
║   Run: python3 jeu_frappe.py     ║
╚══════════════════════════════════╝
"""

import tkinter as tk
from tkinter import font as tkfont
import random
import time

# ══════════════════════════════════════
#  CONFIGURATION
# ══════════════════════════════════════
WORDS = [
    "linux", "bash", "devops", "server", "network", "code", "terminal",
    "script", "projet", "ubuntu", "mention", "informatique", "mathematique",
    "technologie", "statistique", "appliquer", "python", "clavier",
    "commande", "fonction", "variable", "tableau", "boucle", "module",
    "classe", "methode", "fichier", "programme", "algorithme", "donnee",
]

DIFFICULTY = {
    1: {"name": "FACILE",    "max_words": 3, "lifetime": 7, "max_miss": 7, "target": 100},
    2: {"name": "NORMAL",    "max_words": 4, "lifetime": 5, "max_miss": 5, "target": 150},
    3: {"name": "DIFFICILE", "max_words": 5, "lifetime": 3, "max_miss": 4, "target": 200},
}

# ══════════════════════════════════════
#  PALETTE CYBERPUNK
# ══════════════════════════════════════
BG       = "#050a0f"
PANEL    = "#0a1520"
CYAN     = "#00ffff"
GREEN    = "#00ff88"
RED      = "#ff2a4a"
YELLOW   = "#ffe040"
DIM      = "#2a4a60"
WHITE    = "#e0f0ff"
FONT_HUD = ("Courier New", 13, "bold")
FONT_BIG = ("Courier New", 22, "bold")
FONT_SM  = ("Courier New", 11)
FONT_XSM = ("Courier New", 10)


# ══════════════════════════════════════
#  APPLICATION PRINCIPALE
# ══════════════════════════════════════
class FallingWordGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("⚡ FALLING WORD GAME")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.geometry("720x580")

        self.cfg         = None
        self.score       = 0
        self.miss        = 0
        self.words_typed = 0
        self.active      = []   # list of WordEntry
        self.running     = False
        self._tick_id    = None
        self._spawn_id   = None

        self._build_menu()

    # ─────────────────────────────────
    #  ÉCRAN DE MENU
    # ─────────────────────────────────
    def _build_menu(self):
        self._clear_window()

        frame = tk.Frame(self, bg=BG)
        frame.pack(expand=True)

        # Title
        tk.Label(frame, text="FALLING WORD", font=("Courier New", 36, "bold"),
                 bg=BG, fg=CYAN).pack(pady=(30, 4))
        tk.Label(frame, text="// TYPE FAST OR DIE //", font=FONT_XSM,
                 bg=BG, fg=DIM).pack(pady=(0, 30))

        # Difficulty buttons
        btn_frame = tk.Frame(frame, bg=BG)
        btn_frame.pack()

        configs = [
            (1, "⚡  FACILE",    GREEN,  "3 mots • 7 sec • 7 vies\nObjectif : 100 pts"),
            (2, "🔥  NORMAL",    YELLOW, "4 mots • 5 sec • 5 vies\nObjectif : 150 pts"),
            (3, "💀  DIFFICILE", RED,    "5 mots • 3 sec • 4 vies\nObjectif : 200 pts"),
        ]

        for level, label, color, desc in configs:
            card = tk.Frame(btn_frame, bg=PANEL, bd=0, highlightbackground=DIM,
                            highlightthickness=1, padx=18, pady=14)
            card.pack(side="left", padx=10)

            tk.Label(card, text=label, font=("Courier New", 13, "bold"),
                     bg=PANEL, fg=color).pack(pady=(0, 6))
            tk.Label(card, text=desc, font=FONT_XSM,
                     bg=PANEL, fg=DIM, justify="center").pack()

            btn = tk.Button(card, text="JOUER", font=FONT_HUD,
                            bg=BG, fg=color, activebackground=color,
                            activeforeground=BG, relief="flat", bd=0,
                            padx=16, pady=6, cursor="hand2",
                            command=lambda l=level: self._start_countdown(l))
            btn.pack(pady=(10, 0))

            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=c, fg=BG))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=BG, fg=c))

    # ─────────────────────────────────
    #  COMPTE À REBOURS
    # ─────────────────────────────────
    def _start_countdown(self, level):
        self.cfg = DIFFICULTY[level]
        self._clear_window()

        self._cd_frame = tk.Frame(self, bg=BG)
        self._cd_frame.pack(expand=True)

        self._cd_label = tk.Label(self._cd_frame, text="3",
                                  font=("Courier New", 100, "bold"),
                                  bg=BG, fg=CYAN)
        self._cd_label.pack()

        self._countdown(3)

    def _countdown(self, n):
        if n == 0:
            self._cd_label.config(text="GO !", fg=GREEN, font=("Courier New", 80, "bold"))
            self.after(600, self._build_game)
        else:
            self._cd_label.config(text=str(n))
            self.after(900, lambda: self._countdown(n - 1))

    # ─────────────────────────────────
    #  ÉCRAN DE JEU
    # ─────────────────────────────────
    def _build_game(self):
        self.score       = 0
        self.miss        = 0
        self.words_typed = 0
        self.active      = []
        self.running     = True

        self._clear_window()
        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True, padx=16, pady=12)

        # ── HUD ──
        hud = tk.Frame(root, bg=BG)
        hud.pack(fill="x", pady=(0, 10))

        self._score_box = self._hud_box(hud, "SCORE", "0", GREEN)
        self._miss_box  = self._hud_box(hud, "ERREURS", f"0 / {self.cfg['max_miss']}", RED)
        self._obj_box   = self._hud_box(hud, "OBJECTIF", str(self.cfg["target"]) + " pts", YELLOW)

        # Progress bar
        pb_frame = tk.Frame(root, bg=DIM, height=5)
        pb_frame.pack(fill="x", pady=(0, 10))
        self._prog_bar = tk.Frame(pb_frame, bg=GREEN, height=5)
        self._prog_bar.place(x=0, y=0, relheight=1, relwidth=0)

        # ── ZONE DE MOTS ──
        area_outer = tk.Frame(root, bg=PANEL, bd=0,
                              highlightbackground=DIM, highlightthickness=1)
        area_outer.pack(fill="both", expand=True, pady=(0, 10))

        tk.Label(area_outer, text="// MOTS ACTIFS //", font=FONT_XSM,
                 bg=PANEL, fg=DIM).pack(anchor="w", padx=12, pady=(8, 4))

        self._words_frame = tk.Frame(area_outer, bg=PANEL)
        self._words_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        self._empty_lbl = tk.Label(self._words_frame, text="En attente de mots...",
                                   font=FONT_SM, bg=PANEL, fg=DIM)
        self._empty_lbl.pack(expand=True)

        # ── FEEDBACK ──
        self._feedback_var = tk.StringVar()
        tk.Label(root, textvariable=self._feedback_var, font=FONT_SM,
                 bg=BG, fg=GREEN, height=1).pack()

        # ── INPUT ──
        inp_frame = tk.Frame(root, bg=PANEL, highlightbackground=CYAN,
                             highlightthickness=1)
        inp_frame.pack(fill="x")

        tk.Label(inp_frame, text=">_", font=("Courier New", 14, "bold"),
                 bg=PANEL, fg=CYAN, padx=10).pack(side="left")

        self._input_var = tk.StringVar()
        self._entry = tk.Entry(inp_frame, textvariable=self._input_var,
                               font=("Courier New", 14), bg=PANEL, fg=WHITE,
                               insertbackground=CYAN, relief="flat",
                               bd=0, highlightthickness=0)
        self._entry.pack(side="left", fill="x", expand=True, ipady=10, padx=(0, 10))
        self._entry.bind("<Return>", self._check_input)
        self._entry.focus_set()

        # ── BOUCLES DE DÉMARRAGE ──
        for _ in range(self.cfg["max_words"]):
            self._spawn_word()

        self._tick()
        self._auto_spawn()

    def _hud_box(self, parent, label, value, color):
        f = tk.Frame(parent, bg=PANEL, highlightbackground=DIM,
                     highlightthickness=1, padx=16, pady=8)
        f.pack(side="left", expand=True, fill="x", padx=4)
        tk.Label(f, text=label, font=FONT_XSM, bg=PANEL, fg=DIM).pack()
        lbl = tk.Label(f, text=value, font=("Courier New", 20, "bold"),
                       bg=PANEL, fg=color)
        lbl.pack()
        return lbl

    # ─────────────────────────────────
    #  FAITES APPARAÎTRE UN MOT
    # ─────────────────────────────────
    def _spawn_word(self):
        if len(self.active) >= self.cfg["max_words"]:
            return

        word     = random.choice(WORDS)
        lifetime = self.cfg["lifetime"]
        wid      = id(object())  # unique id

        self._empty_lbl.pack_forget()

        # Row frame
        row = tk.Frame(self._words_frame, bg=PANEL)
        row.pack(fill="x", pady=3)

        # Word label
        word_lbl = tk.Label(row, text=word, font=("Courier New", 13, "bold"),
                            bg=PANEL, fg=GREEN, width=16, anchor="w")
        word_lbl.pack(side="left")

        # Timer bar background
        bar_bg = tk.Frame(row, bg=DIM, height=8)
        bar_bg.pack(side="left", fill="x", expand=True, padx=(0, 8))
        bar_bg.pack_propagate(False)

        bar_fill = tk.Frame(bar_bg, bg=GREEN, height=8)
        bar_fill.place(relx=0, rely=0, relwidth=1.0, relheight=1)

        # Timer label
        timer_lbl = tk.Label(row, text=f"{lifetime}s", font=FONT_XSM,
                             bg=PANEL, fg=DIM, width=4)
        timer_lbl.pack(side="left")

        entry = {
            "id": wid, "word": word, "time_left": lifetime,
            "row": row, "bar": bar_fill, "word_lbl": word_lbl,
            "timer_lbl": timer_lbl, "bar_bg": bar_bg,
        }
        self.active.append(entry)

    # ─────────────────────────────────
    #  TIC (toutes les secondes)
    # ─────────────────────────────────
    def _tick(self):
        if not self.running:
            return

        to_remove = []
        for w in self.active:
            w["time_left"] -= 1
            pct = w["time_left"] / self.cfg["lifetime"]

            # Update bar width
            try:
                w["bar"].place(relwidth=max(0, pct))
                w["timer_lbl"].config(text=f"{w['time_left']}s")
            except tk.TclError:
                continue

            # Color urgency
            if pct > 0.5:
                color = GREEN
            elif pct > 0.25:
                color = YELLOW
            else:
                color = RED

            try:
                w["bar"].config(bg=color)
                w["word_lbl"].config(fg=color)
            except tk.TclError:
                pass

            if w["time_left"] <= 0:
                to_remove.append(w)
                self.miss += 1

        for w in to_remove:
            self._remove_word(w)

        self._update_hud()
        self._check_end()

        if self.running:
            self._tick_id = self.after(1000, self._tick)

    def _auto_spawn(self):
        if not self.running:
            return
        if len(self.active) < self.cfg["max_words"] and random.random() < 0.45:
            self._spawn_word()
        self._spawn_id = self.after(2000, self._auto_spawn)

    # ─────────────────────────────────
    #  SUPPRIMER LE MOT
    # ─────────────────────────────────
    def _remove_word(self, w):
        try:
            w["row"].destroy()
        except tk.TclError:
            pass
        if w in self.active:
            self.active.remove(w)
        if not self.active:
            try:
                self._empty_lbl.pack(expand=True)
            except tk.TclError:
                pass

    # ─────────────────────────────────
    #  VÉRIFIER LES SAISIES
    # ─────────────────────────────────
    def _check_input(self, event=None):
        text = self._input_var.get().strip().lower()
        self._input_var.set("")
        if not text:
            return

        match = next((w for w in self.active if w["word"] == text), None)

        if match:
            self.score       += 10
            self.words_typed += 1
            self._remove_word(match)
            self._flash_input(GREEN)
            self._show_feedback(f'✔  "{text}"  +10 pts', GREEN)
        else:
            self.miss += 1
            self._flash_input(RED)
            self._show_feedback(f'✘  "{text}"  — mot inconnu', RED)

        self._update_hud()
        self._check_end()

    def _flash_input(self, color):
        outer = self._entry.master
        outer.config(highlightbackground=color)
        self.after(400, lambda: outer.config(highlightbackground=CYAN))

    def _show_feedback(self, msg, color):
        self._feedback_var.set(msg)
        # find label and update color
        for w in self.winfo_children():
            self._set_feedback_color(w, color)
        self.after(1200, lambda: self._feedback_var.set(""))

    def _set_feedback_color(self, widget, color):
        try:
            if isinstance(widget, tk.Label) and widget.cget("textvariable") == str(self._feedback_var):
                widget.config(fg=color)
        except Exception:
            pass
        for child in widget.winfo_children():
            self._set_feedback_color(child, color)

    # ─────────────────────────────────
    #  MISE À JOUR DE L'AFFICHAGE HUD
    # ─────────────────────────────────
    def _update_hud(self):
        try:
            self._score_box.config(text=str(self.score))
            self._miss_box.config(text=f"{self.miss} / {self.cfg['max_miss']}")
            pct = min(1.0, self.score / self.cfg["target"])
            self._prog_bar.place(relwidth=pct)
            # change progress bar color near goal
            self._prog_bar.config(bg=GREEN if pct < 0.7 else YELLOW if pct < 0.9 else CYAN)
        except tk.TclError:
            pass

    # ─────────────────────────────────
    #  FIN DE LA CONDITION
    # ─────────────────────────────────
    def _check_end(self):
        if self.score >= self.cfg["target"]:
            self._end_game(win=True)
        elif self.miss >= self.cfg["max_miss"]:
            self._end_game(win=False)

    def _end_game(self, win):
        self.running = False
        if self._tick_id:
            self.after_cancel(self._tick_id)
        if self._spawn_id:
            self.after_cancel(self._spawn_id)
        self.after(300, lambda: self._build_end(win))

    # ─────────────────────────────────
    #  FIN ECRAN
    # ─────────────────────────────────
    def _build_end(self, win):
        self._clear_window()

        frame = tk.Frame(self, bg=BG)
        frame.pack(expand=True)

        title  = "🎉  VICTOIRE !" if win else "💀  GAME OVER"
        color  = GREEN if win else RED

        tk.Label(frame, text=title, font=("Courier New", 32, "bold"),
                 bg=BG, fg=color).pack(pady=(20, 24))

        # Stats box
        stats = tk.Frame(frame, bg=PANEL, highlightbackground=DIM,
                         highlightthickness=1, padx=40, pady=20)
        stats.pack()

        rows = [
            ("Score final",   f"{self.score} pts"),
            ("Mots tapés",    str(self.words_typed)),
            ("Erreurs",       str(self.miss)),
            ("Difficulté",    self.cfg["name"]),
        ]
        for label, val in rows:
            r = tk.Frame(stats, bg=PANEL)
            r.pack(fill="x", pady=5)
            tk.Label(r, text=label, font=FONT_SM, bg=PANEL, fg=DIM,
                     width=14, anchor="w").pack(side="left")
            tk.Label(r, text=val, font=("Courier New", 12, "bold"),
                     bg=PANEL, fg=WHITE).pack(side="left")

        # Bouttons
        btns = tk.Frame(frame, bg=BG)
        btns.pack(pady=24)

        self._menu_btn(btns, "↩  MENU", CYAN, self._build_menu).pack(side="left", padx=8)
        self._menu_btn(btns, "↺  REJOUER", GREEN,
                       lambda: self._start_countdown(
                           next(k for k, v in DIFFICULTY.items() if v["name"] == self.cfg["name"])
                       )).pack(side="left", padx=8)

    def _menu_btn(self, parent, text, color, cmd):
        btn = tk.Button(parent, text=text, font=FONT_HUD,
                        bg=BG, fg=color, activebackground=color,
                        activeforeground=BG, relief="flat", bd=0,
                        padx=20, pady=10, cursor="hand2",
                        highlightbackground=color, highlightthickness=1,
                        command=cmd)
        btn.bind("<Enter>", lambda e: btn.config(bg=color, fg=BG))
        btn.bind("<Leave>", lambda e: btn.config(bg=BG, fg=color))
        return btn

    # ─────────────────────────────────
    #  UTILES
    # ─────────────────────────────────
    def _clear_window(self):
        for w in self.winfo_children():
            w.destroy()


# ══════════════════════════════════════
# LANCEMENT
# ══════════════════════════════════════
if __name__ == "__main__":
    app = FallingWordGame()
    app.mainloop()
