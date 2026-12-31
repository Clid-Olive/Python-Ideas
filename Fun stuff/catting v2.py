import math
import random
import tkinter as tk
from tkinter import simpledialog
import pyautogui

pyautogui.FAILSAFE = True


class TamagotchiCat:

    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # Screen & Window Setup (Wide enough so all buttons fit cleanly)
        self.screen_w, self.screen_h = pyautogui.size()
        self.win_w = 285
        self.win_h = 195
        self.x = (self.screen_w - self.win_w) / 2
        self.y = (self.screen_h - self.win_h) / 2
        self.is_fullscreen = False

        # Name Tag & Evolution System
        self.cat_name = "Mochi"
        self.xp = 0.0  # 0-49: Kitten, 50-149: Adult Cat, 150+: Super Cat
        self.stage = "Kitten"

        # Tamagotchi Stats (0 to 100)
        self.hunger = 80.0
        self.happiness = 80.0
        self.energy = 85.0
        self.is_sleeping = False

        # Movement & Animation State
        self.state = "wander"
        self.target_x = 500
        self.target_y = 500
        self.state_timer = 0
        self.frame = 0
        self.action_text = "Meow!"

        # Yarn Ball Mini-Game State
        self.yarn_win = None
        self.yarn_active = False
        self.yarn_x = 0.0
        self.yarn_y = 0.0
        self.yarn_vx = 0.0
        self.yarn_vy = 0.0
        self.yarn_size = 44
        self.yarn_hits = 0

        # Evolution Sprites (Kitten -> Adult Cat -> Super Cat)
        self.sprites = {
            "Kitten": {
                "walk_right": [
                    "  /\\_/\\  \n ( o.o ) \n  > ^ <  ",
                    "  /\\_/\\  \n ( o.o )~\n  /   \\  ",
                ],
                "walk_left": [
                    "  /\\_/\\  \n ( o.o ) \n  > ^ <  ",
                    " ~(o.o ) \n  /   \\  \n         ",
                ],
                "chase": [
                    "  /\\_/\\  \n ( >_< )!\n  /\" \"\\  ",
                    "  /\\_/\\  \n ( O_O )!\n  \\\" \"/  ",
                ],
                "sleep": [
                    "  /\\_/\\  \n ( -.- )z\n  (___)  ",
                    "  /\\_/\\  \n ( -.- )Z\n  (___)  ",
                ],
                "happy": [
                    "  /\\_/\\  \n ( ^.^ )♥\n  (___)  ",
                    "  /\\_/\\  \n ( ^w^ )♪\n  (___)  ",
                ],
                "eat": [
                    "  /\\_/\\  \n ( ^o^ )🐟\n  (___)  ",
                    "  /\\_/\\  \n ( -w- )♥\n  (___)  ",
                ],
                "grumpy": [
                    "  /\\_/\\  \n ( ;_; ) \n  (___)  ",
                    "  /\\_/\\  \n ( T_T ) \n  (___)  ",
                ],
            },
            "Adult Cat": {
                "walk_right": [
                    "  /\\___/\\  \n ( =o.o= )>\n  (  ^  )  ",
                    "  /\\___/\\  \n ( =o.o= )~\n  /     \\  ",
                ],
                "walk_left": [
                    "  /\\___/\\  \n<( =o.o= ) \n  (  ^  )  ",
                    "  /\\___/\\  \n~( =o.o= ) \n  /     \\  ",
                ],
                "chase": [
                    "  /\\___/\\  \n ( =>_<= )!\n  /\"\" \"\"\\  ",
                    "  /\\___/\\  \n ( =O_O= )!\n  \\\"\" \"\"/  ",
                ],
                "sleep": [
                    "  /\\___/\\  \n ( =-.-= )z\n  (_____)  ",
                    "  /\\___/\\  \n ( =-.-= )Z\n  (_____)  ",
                ],
                "happy": [
                    "  /\\___/\\  \n ( =^.^= )♥\n  (_____)  ",
                    "  /\\___/\\  \n ( =^w^= )♪\n  (_____)  ",
                ],
                "eat": [
                    "  /\\___/\\  \n ( =^o^= )🐟\n  (_____)  ",
                    "  /\\___/\\  \n ( =-w-= )♥\n  (_____)  ",
                ],
                "grumpy": [
                    "  /\\___/\\  \n ( =;_;= ) \n  (_____)  ",
                    "  /\\___/\\  \n ( =T_T= ) \n  (_____)  ",
                ],
            },
            "Super Cat": {
                "walk_right": [
                    " ★/\\___/\\★ \n ~( =★.★= )>\n  / CAPE \\  ",
                    " ★/\\___/\\★ \n ≈( =★.★= )~\n  / CAPE \\  ",
                ],
                "walk_left": [
                    " ★/\\___/\\★ \n<( =★.★= )~ \n  / CAPE \\  ",
                    " ★/\\___/\\★ \n~( =★.★= )≈ \n  / CAPE \\  ",
                ],
                "chase": [
                    " ⚡/\\___/\\⚡ \n ~( =▀_▀= )!\n  / ZOOM \\  ",
                    " ⚡/\\___/\\⚡ \n ≈( =★_★= )!\n  \\ ZOOM /  ",
                ],
                "sleep": [
                    " ✦/\\___/\\✦ \n ( =-.-= )zZ\n  (_____)   ",
                    " ✧/\\___/\\✧ \n ( =-.-= )Zz\n  (_____)   ",
                ],
                "happy": [
                    " ★/\\___/\\★ \n ( =^▽^= )♥\n  / CAPE \\  ",
                    " ★/\\___/\\★ \n ( =★w★= )♪\n  / CAPE \\  ",
                ],
                "eat": [
                    " ★/\\___/\\★ \n ( =^o^= )🍣\n  / CAPE \\  ",
                    " ★/\\___/\\★ \n ( =-w-= )♥\n  / CAPE \\  ",
                ],
                "grumpy": [
                    "  /\\___/\\  \n ( =ò_ó= )💢\n  / CAPE \\  ",
                    "  /\\___/\\  \n ( =T_T= ) \n  / CAPE \\  ",
                ],
            },
        }

        # Main Container
        self.bg_color = "#1e1e2e"
        self.main_frame = tk.Frame(
            self.root, bg=self.bg_color, bd=2, relief="ridge"
        )
        self.main_frame.pack(fill="both", expand=True)

        # Top Bar: Name Tag (Click to Rename) + Fullscreen + Quit
        top_bar = tk.Frame(self.main_frame, bg="#181825")
        top_bar.pack(fill="x", padx=2, pady=2)

        self.name_btn = tk.Button(
            top_bar,
            text=f"🏷️ {self.cat_name} [{self.stage}]",
            font=("Menlo", 10, "bold"),
            fg="#f9e2af",
            bg="#181825",
            bd=0,
            command=self.rename_cat,
        )
        self.name_btn.pack(side="left", padx=4)

        quit_btn = tk.Button(
            top_bar,
            text="✕",
            font=("Menlo", 10, "bold"),
            fg="#f38ba8",
            bg="#313244",
            bd=0,
            padx=5,
            command=self.quit_app,
        )
        quit_btn.pack(side="right", padx=2)

        self.fs_btn = tk.Button(
            top_bar,
            text="⛶",
            font=("Menlo", 10, "bold"),
            fg="#89b4fa",
            bg="#313244",
            bd=0,
            padx=5,
            command=self.toggle_fullscreen,
        )
        self.fs_btn.pack(side="right", padx=2)

        # Status / Speech Bubble
        self.status_label = tk.Label(
            self.main_frame,
            text="Meow! Click name to edit",
            font=("Menlo", 9, "bold"),
            fg="#a6e3a1",
            bg=self.bg_color,
        )
        self.status_label.pack(pady=(2, 0))

        # Cat Art Display (Click to Pet)
        self.cat_label = tk.Label(
            self.main_frame,
            text=self.sprites["Kitten"]["walk_right"][0],
            font=("Menlo", 14, "bold"),
            fg="#f5c2e7",
            bg=self.bg_color,
        )
        self.cat_label.pack(expand=True, pady=2)
        self.cat_label.bind("<Button-1>", self.pet_cat)

        # Stats & Evolution XP Bar
        self.stats_label = tk.Label(
            self.main_frame,
            text="",
            font=("Menlo", 9),
            fg="#cdd6f4",
            bg=self.bg_color,
        )
        self.stats_label.pack(pady=(0, 3))

        # Care & Mini-Game Buttons (2 neat rows so nothing gets cut off)
        btn_row1 = tk.Frame(self.main_frame, bg=self.bg_color)
        btn_row1.pack(pady=1)

        btn_row2 = tk.Frame(self.main_frame, bg=self.bg_color)
        btn_row2.pack(pady=(1, 6))

        btn_style = {
            "font": ("Menlo", 9, "bold"),
            "bg": "#313244",
            "fg": "#cdd6f4",
            "bd": 0,
            "padx": 7,
            "pady": 2,
        }

        tk.Button(
            btn_row1, text="🐟 Feed", command=self.feed_cat, **btn_style
        ).pack(side="left", padx=3)
        tk.Button(
            btn_row1, text="🖱️ Chase", command=self.play_cat, **btn_style
        ).pack(side="left", padx=3)
        self.sleep_btn = tk.Button(
            btn_row1, text="💤 Nap", command=self.toggle_sleep, **btn_style
        )
        self.sleep_btn.pack(side="left", padx=3)

        tk.Button(
            btn_row2,
            text="🧶 Drop Yarn Ball",
            command=self.toggle_yarn_game,
            **btn_style,
        ).pack(side="left", padx=3)

        # Keyboard Shortcuts (Esc/Q to quit, F for Fullscreen)
        self.root.bind("<Escape>", lambda e: self.quit_app())
        self.root.bind("q", lambda e: self.quit_app())
        self.root.bind("Q", lambda e: self.quit_app())
        self.root.bind("f", lambda e: self.toggle_fullscreen())
        self.root.bind("F", lambda e: self.toggle_fullscreen())

        self.update_position()
        self.loop()
        self.root.mainloop()
    def quit_app(self):
        self.close_yarn()
        self.root.destroy()

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        if self.is_fullscreen:
            self.fs_btn.config(text="🗗")
            self.cat_label.config(font=("Menlo", 28, "bold"))
            self.status_label.config(font=("Menlo", 14, "bold"))
            self.stats_label.config(font=("Menlo", 13))
            self.root.geometry(f"{self.screen_w}x{self.screen_h}+0+0")
        else:
            self.fs_btn.config(text="⛶")
            self.cat_label.config(font=("Menlo", 14, "bold"))
            self.status_label.config(font=("Menlo", 9, "bold"))
            self.stats_label.config(font=("Menlo", 9))
            self.x = (self.screen_w - self.win_w) / 2
            self.y = (self.screen_h - self.win_h) / 2
            self.update_position()

    def rename_cat(self):
        self.root.attributes("-topmost", False)
        new_name = simpledialog.askstring(
            "Name Tag",
            "Enter a new name for your cat:",
            initialvalue=self.cat_name,
            parent=self.root,
        )
        self.root.attributes("-topmost", True)
        if new_name and new_name.strip():
            self.cat_name = new_name.strip()[:14]
            self.action_text = f"I'm {self.cat_name}!"

    def check_evolution(self):
        old_stage = self.stage
        if self.xp >= 150:
            self.stage = "Super Cat"
        elif self.xp >= 50:
            self.stage = "Adult Cat"
        else:
            self.stage = "Kitten"

        if self.stage != old_stage:
            self.state = "happy"
            self.state_timer = 65
            self.action_text = f"EVOLVED: {self.stage}!"

        self.name_btn.config(text=f"🏷️ {self.cat_name} [{self.stage}]")

    def clamp_stats(self):
        self.hunger = max(0.0, min(100.0, self.hunger))
        self.happiness = max(0.0, min(100.0, self.happiness))
        self.energy = max(0.0, min(100.0, self.energy))

    def pet_cat(self, event=None):
        if self.is_sleeping:
            self.action_text = "Purrs in sleep..."
            self.happiness += 5
        else:
            self.state = "happy"
            self.state_timer = 40
            self.happiness += 12
            self.xp += 3
            self.action_text = "Purr! ♥ (+3 XP)"
        self.clamp_stats()

    def feed_cat(self):
        self.is_sleeping = False
        self.sleep_btn.config(text="💤 Nap")
        self.state = "eat"
        self.state_timer = 45
        self.hunger += 25
        self.happiness += 5
        self.xp += 5
        self.action_text = "Nom nom! 🐟 (+5 XP)"
        self.clamp_stats()

    def play_cat(self):
        if self.energy < 15:
            self.action_text = "Too tired to chase!"
            self.state = "grumpy"
            self.state_timer = 35
            return
        self.is_sleeping = False
        self.sleep_btn.config(text="💤 Nap")
        self.state = "chase"
        self.state_timer = 90
        self.happiness += 20
        self.energy -= 15
        self.hunger -= 8
        self.xp += 8
        self.action_text = "Chasing cursor! (+8 XP)"
        self.clamp_stats()

    def toggle_sleep(self):
        self.is_sleeping = not self.is_sleeping
        if self.is_sleeping:
            self.state = "sleep"
            self.sleep_btn.config(text="☀️ Wake")
            self.action_text = "Zzz..."
        else:
            self.state = "wander"
            self.state_timer = 30
            self.sleep_btn.config(text="💤 Nap")
            self.action_text = "Woke up!"

    # --- YARN BALL MINI-GAME ---
    def toggle_yarn_game(self):
        if self.yarn_active:
            self.close_yarn()
            return

        if self.energy < 15:
            self.action_text = "Too sleepy for yarn!"
            return

        self.is_sleeping = False
        self.sleep_btn.config(text="💤 Nap")
        self.yarn_active = True
        self.yarn_hits = 0
        self.yarn_x = random.randint(100, self.screen_w - 150)
        self.yarn_y = random.randint(100, self.screen_h - 150)
        self.yarn_vx = random.choice([-6.5, 6.5])
        self.yarn_vy = random.choice([-5.5, 5.5])

        self.yarn_win = tk.Toplevel(self.root)
        self.yarn_win.overrideredirect(True)
        self.yarn_win.attributes("-topmost", True)

        yarn_lbl = tk.Label(
            self.yarn_win,
            text="🧶",
            font=("Apple Color Emoji", 24),
            bg="#1e1e2e",
            bd=2,
            relief="ridge",
        )
        yarn_lbl.pack(fill="both", expand=True)
        yarn_lbl.bind("<Button-1>", self.kick_yarn)

        self.action_text = "Yarn dropped! Click 🧶!"

    def kick_yarn(self, event=None):
        self.yarn_vx = random.choice([-11, -8, 8, 11])
        self.yarn_vy = random.choice([-10, -7, 7, 10])
        self.action_text = "Batted yarn! 🧶"

    def close_yarn(self):
        self.yarn_active = False
        if self.yarn_win is not None:
            try:
                self.yarn_win.destroy()
            except Exception:
                pass
            self.yarn_win = None

    def update_yarn(self):
        if not self.yarn_active or self.yarn_win is None:
            return

        self.yarn_x += self.yarn_vx
        self.yarn_y += self.yarn_vy
        self.yarn_vx *= 0.992
        self.yarn_vy *= 0.992

        if self.yarn_x <= 0 or self.yarn_x >= self.screen_w - self.yarn_size:
            self.yarn_vx *= -1
            self.yarn_x = max(0, min(self.screen_w - self.yarn_size, self.yarn_x))
        if self.yarn_y <= 0 or self.yarn_y >= self.screen_h - self.yarn_size:
            self.yarn_vy *= -1
            self.yarn_y = max(0, min(self.screen_h - self.yarn_size, self.yarn_y))

        self.yarn_win.geometry(
            f"{self.yarn_size}x{self.yarn_size}+{int(self.yarn_x)}+{int(self.yarn_y)}"
        )
    def update_position(self):
        if not self.is_fullscreen:
            self.root.geometry(
                f"{self.win_w}x{self.win_h}+{int(self.x)}+{int(self.y)}"
            )

    def loop(self):
        self.frame += 1
        self.state_timer -= 1

        # 1. Stat Decay & Passive XP when well cared for
        if self.is_sleeping:
            self.energy += 0.18
            self.hunger -= 0.04
            if self.energy >= 100:
                self.toggle_sleep()
        else:
            self.hunger -= 0.05
            self.happiness -= 0.04
            self.energy -= 0.04

            if self.hunger > 60 and self.happiness > 60 and self.energy > 60:
                self.xp += 0.08

            if self.energy <= 0:
                self.toggle_sleep()
                self.action_text = "Passed out!"

        self.clamp_stats()
        self.check_evolution()

        # 2. Update Yarn Mini-Game if active
        if self.yarn_active:
            self.update_yarn()

        # 3. Behavior & Movement Logic
        mx, my = pyautogui.position()
        cat_cx = self.x + self.win_w / 2
        cat_cy = self.y + self.win_h / 2
        dist_to_mouse = math.hypot(mx - cat_cx, my - cat_cy)

        if not self.is_sleeping:
            if self.yarn_active:
                self.state = "yarn_chase"
            elif self.state_timer <= 0:
                if self.hunger < 25 or self.happiness < 25:
                    self.state = "grumpy"
                    self.state_timer = 40
                elif dist_to_mouse < 220 and self.energy > 20:
                    self.state = "chase"
                    self.state_timer = 50
                else:
                    self.state = "wander"
                    self.state_timer = random.randint(60, 130)
                    self.target_x = random.randint(
                        40, self.screen_w - self.win_w - 40
                    )
                    self.target_y = random.randint(
                        40, self.screen_h - self.win_h - 40
                    )

        speed = 0
        sprite_key = "sleep" if self.is_sleeping else self.state

        if not self.is_sleeping:
            if self.state == "yarn_chase" and self.yarn_active:
                tx = self.yarn_x - self.win_w / 2 + self.yarn_size / 2
                ty = self.yarn_y - self.win_h / 2 + self.yarn_size / 2
                speed = 7.5
                sprite_key = "chase"
                dist_yarn = math.hypot(
                    (self.yarn_x + 22) - cat_cx, (self.yarn_y + 22) - cat_cy
                )
                if dist_yarn < 70:
                    self.yarn_hits += 1
                    self.happiness += 8
                    self.energy -= 4
                    self.xp += 6
                    self.clamp_stats()
                    self.yarn_vx = random.choice([-12, -9, 9, 12])
                    self.yarn_vy = random.choice([-10, -7, 7, 10])
                    self.action_text = f"Yarn hits: {self.yarn_hits}/5! (+6 XP)"
                    if self.yarn_hits >= 5:
                        self.close_yarn()
                        self.state = "happy"
                        self.state_timer = 50
                        self.action_text = "Yarn Master! ♥ (+30 XP)"
                        self.xp += 30
            elif self.state == "chase":
                tx, ty = mx - self.win_w / 2, my - self.win_h / 2
                speed = 6.0
                if dist_to_mouse < 60:
                    self.state = "happy"
                    self.state_timer = 35
                    self.happiness += 5
                    self.xp += 3
                    self.clamp_stats()
                    self.action_text = "Caught cursor! ♥"
            elif self.state == "wander":
                tx, ty = self.target_x, self.target_y
                speed = 2.2
                sprite_key = "walk_right" if tx >= self.x else "walk_left"
                if math.hypot(tx - self.x, ty - self.y) < 15:
                    self.state_timer = 0
            else:
                tx, ty = self.x, self.y

            if speed > 0 and not self.is_fullscreen:
                dx = tx - self.x
                dy = ty - self.y
                dist = math.hypot(dx, dy)
                if dist > 1:
                    self.x += (dx / dist) * speed
                    self.y += (dy / dist) * speed

        # 4. Update Status Alerts & UI
        if (
            self.state_timer <= 0
            and not self.is_sleeping
            and not self.yarn_active
        ):
            if self.hunger < 25:
                self.action_text = "Feed me! 🐟"
            elif self.happiness < 25:
                self.action_text = "Bored... 🧶"
            elif self.energy < 25:
                self.action_text = "Sleepy... 💤"
            else:
                self.action_text = f"{self.cat_name} is happy!"

        stage_sprites = self.sprites[self.stage]
        anim_frames = stage_sprites.get(sprite_key, stage_sprites["walk_right"])
        self.cat_label.config(
            text=anim_frames[(self.frame // 8) % len(anim_frames)]
        )
        self.status_label.config(text=self.action_text)
        self.stats_label.config(
            text=f"🐟{int(self.hunger)}% 🧶{int(self.happiness)}% ⚡{int(self.energy)}% ⭐{int(self.xp)}XP"
        )

        self.update_position()
        self.root.after(40, self.loop)


if __name__ == "__main__":
    TamagotchiCat()
