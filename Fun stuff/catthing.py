import math
import random
import tkinter as tk
import pyautogui

# Safety first: slam mouse to any corner to stop if needed
pyautogui.FAILSAFE = True


class DesktopCat:

  def __init__(self):
    self.root = tk.Tk()

    # Remove window borders & keep cat floating on top of all apps
    self.root.overrideredirect(True)
    self.root.attributes("-topmost", True)

    # Cat window size and starting coordinates
    self.win_w = 130
    self.win_h = 85
    self.x = 300.0
    self.y = 300.0
    self.screen_w, self.screen_h = pyautogui.size()

    # Cat states: "chase", "wander", "sleep", "pounce"
    self.state = "wander"
    self.target_x = 500
    self.target_y = 500
    self.state_timer = 0
    self.frame = 0

    # ASCII Cat Sprites (Left & Right facing)
    self.sprites = {
        "walk_right": [
            " /\\_/\\  \n( o.o )>\n > ^ <  ",
            " /\\_/\\  \n( o.o )~\n /   \\  ",
        ],
        "walk_left": [
            "  /\\_/\\ \n<(o.o ) \n  > ^ < ",
            "  /\\_/\\ \n~(o.o ) \n  /   \\ ",
        ],
        "chase": [
            " /\\_/\\  \n( >_< )!\n /\" \"\\  ",
            " /\\_/\\  \n( O_O )!\n \\\" \"/  ",
        ],
        "sleep": [
            " /\\_/\\  \n( -.- )z\n (___)  ",
            " /\\_/\\  \n( -.- )Z\n (___)  ",
        ],
        "happy": [
            " /\\_/\\  \n( ^.^ )♥\n (___)  ",
            " /\\_/\\  \n( ^w^ )♪\n (___)  ",
        ],
    }

    # UI Setup
    self.bg_color = "#1e1e2e"
    self.label = tk.Label(
        self.root,
        text=self.sprites["sleep"][0],
        font=("Menlo", 14, "bold"),
        fg="#f5c2e7",
        bg=self.bg_color,
        bd=2,
        relief="ridge",
        padx=8,
        pady=6,
    )
    self.label.pack(fill="both", expand=True)

    # Interactive controls: Click cat to pet, Right-click (or Ctrl+Click) to close
    self.label.bind("<Button-1>", self.pet_cat)
    self.label.bind("<Button-2>", lambda e: self.root.destroy())
    self.label.bind("<Button-3>", lambda e: self.root.destroy())

    self.update_position()
    self.loop()
    self.root.mainloop()

  def pet_cat(self, event):
    self.state = "happy"
    self.state_timer = 45  # Stay happy for ~2 seconds

  def update_position(self):
    self.root.geometry(
        f"{self.win_w}x{self.win_h}+{int(self.x)}+{int(self.y)}"
    )

  def pick_new_behavior(self, dist_to_mouse):
    # If mouse gets very close, switch to chase mode!
    if dist_to_mouse < 220 and self.state != "happy":
      self.state = "chase"
      self.state_timer = 40
      return

    if self.state_timer <= 0:
      choice = random.choices(
          ["wander", "sleep", "chase"], weights=[50, 30, 20]
      )[0]
      self.state = choice
      self.state_timer = random.randint(50, 140)
      if choice == "wander":
        self.target_x = random.randint(50, self.screen_w - self.win_w - 50)
        self.target_y = random.randint(50, self.screen_h - self.win_h - 50)

  def loop(self):
    self.frame += 1
    self.state_timer -= 1

    # Get live mouse coordinates via PyAutoGUI
    mx, my = pyautogui.position()
    cat_cx = self.x + self.win_w / 2
    cat_cy = self.y + self.win_h / 2
    dist_to_mouse = math.hypot(mx - cat_cx, my - cat_cy)

    self.pick_new_behavior(dist_to_mouse)

    # Determine movement target & speed
    speed = 0
    sprite_key = "sleep"

    if self.state == "chase":
      tx, ty = mx - self.win_w / 2, my - self.win_h / 2
      speed = 6.5
      sprite_key = "chase"
      # If cat catches the mouse, it becomes happy!
      if dist_to_mouse < 45:
        self.state = "happy"
        self.state_timer = 40
    elif self.state == "wander":
      tx, ty = self.target_x, self.target_y
      speed = 2.5
      sprite_key = "walk_right" if tx >= self.x else "walk_left"
      if math.hypot(tx - self.x, ty - self.y) < 15:
        self.state_timer = 0
    elif self.state == "happy":
      tx, ty = self.x, self.y
      sprite_key = "happy"
    else:
      tx, ty = self.x, self.y
      sprite_key = "sleep"

    # Move smoothly toward target
    if speed > 0:
      dx = tx - self.x
      dy = ty - self.y
      dist = math.hypot(dx, dy)
      if dist > 1:
        self.x += (dx / dist) * speed
        self.y += (dy / dist) * speed

    # Animate ASCII frame every 8 ticks
    anim_frames = self.sprites[sprite_key]
    current_art = anim_frames[(self.frame // 8) % len(anim_frames)]
    self.label.config(text=current_art)

    self.update_position()
    # Run at ~25 FPS
    self.root.after(40, self.loop)


if __name__ == "__main__":
  print("Right Click to Close, Left Click to Pet the Cat!")
  DesktopCat()