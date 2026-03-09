#!/usr/bin/env python3
"""JoyCode — Game controller mapper for vibe coding on macOS.

Maps an Xbox controller to keyboard/mouse actions so you can code from
the couch using voice input (for text) and the controller (for everything else).

Requirements:
  pip install pygame pyobjc-framework-Quartz

Permissions (macOS):
  System Settings → Privacy & Security → Accessibility → add your terminal app
  System Settings → Privacy & Security → Input Monitoring → add your terminal app
"""

import pygame
import Quartz
import time

# ── macOS virtual key codes ──
KEY = {
    'left': 0x7B, 'right': 0x7C, 'down': 0x7D, 'up': 0x7E,
    'space': 0x31, 'return': 0x24, 'tab': 0x30, 'escape': 0x35,
    'f2': 0x78,
    'u': 0x20, 'w': 0x0D, 'delete': 0x33,
    # Modifier virtual key codes for explicit up/down
    'cmd_l': 0x37, 'cmd_r': 0x36,
    'opt_l': 0x3A, 'opt_r': 0x3D,
    'ctrl_l': 0x3B, 'ctrl_r': 0x3E,
    'shift_l': 0x38, 'shift_r': 0x3C,
}

# Modifier flags
CMD   = Quartz.kCGEventFlagMaskCommand
OPT   = Quartz.kCGEventFlagMaskAlternate
CTRL  = Quartz.kCGEventFlagMaskControl
SHIFT = Quartz.kCGEventFlagMaskShift
FN    = Quartz.kCGEventFlagMaskSecondaryFn
NPAD  = Quartz.kCGEventFlagMaskNumericPad

# Arrow keycodes — need FN+NPAD flags to behave like physical arrow keys
# (without these, macOS system shortcuts like Ctrl+Arrow won't trigger)
ARROW_KEYS = {0x7B, 0x7C, 0x7D, 0x7E}

# ── Tuning ──
DEADZONE = 0.15
MOUSE_BASE = 10.0
MOUSE_MAX = 50.0
MOUSE_ACCEL_RATE = 1.0
SCROLL_BASE = 8.0
SCROLL_MAX = 40.0
SCROLL_ACCEL_RATE = 0.5
TRIGGER_THRESHOLD = 0.3

# Arrow key repeat: mimics real keyboard behavior
ARROW_INITIAL_DELAY = 0.4   # seconds before repeat starts
ARROW_REPEAT_RATE = 0.05    # seconds between repeats

# ── Xbox Series X button indices (macOS, empirically verified) ──
# NOTE: Don't trust online references for button numbers.
# Use identify.py to verify indices for your specific controller.
BTN_A = 0
BTN_B = 1
BTN_X = 2
BTN_Y = 3
BTN_START = 6
BTN_BACK = 4
BTN_LSTICK = 7
BTN_RSTICK = 8
BTN_LB = 9
BTN_RB = 10
BTN_DPAD_UP = 11
BTN_DPAD_DOWN = 12
BTN_DPAD_LEFT = 13
BTN_DPAD_RIGHT = 14
BTN_SHARE = 15

DPAD_BUTTONS = {BTN_DPAD_UP, BTN_DPAD_DOWN, BTN_DPAD_LEFT, BTN_DPAD_RIGHT}

# Axis indices
AXIS_LX = 0
AXIS_LY = 1
AXIS_RX = 2
AXIS_RY = 3
AXIS_LT = 4
AXIS_RT = 5


# ═══════════════════════════════════════════════════════════════
# Button mappings — edit this section to customize
# ═══════════════════════════════════════════════════════════════

# Each entry: button_index → (key_code, modifier_flags)
# For mouse actions, handled separately in the event loop below.

BUTTON_MAP = {
    BTN_A:      'click',                        # Left click
    BTN_B:      (KEY['delete'], 0),             # Backspace (delete char)
    BTN_X:      'middle_click',                 # Middle click (e.g. toggle Wispr Flow)
    BTN_Y:      (KEY['return'], 0),             # Enter / send
    BTN_LB:     (KEY['left'], CMD),             # Switch tab left
    BTN_RB:     (KEY['right'], CMD),            # Switch tab right
    BTN_START:  (KEY['w'], CTRL),               # Delete word
    BTN_BACK:   (KEY['escape'], 0),             # Escape
    BTN_RSTICK: (KEY['u'], CTRL),               # Delete line
}

# D-pad navigation mode (default): workspace management
DPAD_NAV_MAP = {
    BTN_DPAD_LEFT:  (KEY['left'], CMD | OPT),  # Switch pane left
    BTN_DPAD_RIGHT: (KEY['right'], CMD | OPT), # Switch pane right
    BTN_DPAD_UP:    (KEY['f2'], CTRL | FN),    # Cycle applications
    BTN_DPAD_DOWN:  (KEY['space'], OPT),       # Toggle terminal (e.g. iTerm hotkey)
}

# D-pad arrow mode (toggle with L-stick click): cursor movement
DPAD_ARROW_MAP = {
    BTN_DPAD_UP:    KEY['up'],
    BTN_DPAD_DOWN:  KEY['down'],
    BTN_DPAD_LEFT:  KEY['left'],
    BTN_DPAD_RIGHT: KEY['right'],
}

# Trigger actions (edge-triggered, fires once per press)
TRIGGER_LEFT  = (KEY['left'], CTRL)   # Switch desktop left
TRIGGER_RIGHT = (KEY['right'], CTRL)  # Switch desktop right


# ═══════════════════════════════════════════════════════════════
# Quartz helpers
# ═══════════════════════════════════════════════════════════════

def clear_modifiers():
    """Explicitly release all modifier keys to prevent sticking."""
    for kc in (KEY['cmd_l'], KEY['opt_l'], KEY['ctrl_l'], KEY['shift_l']):
        ev = Quartz.CGEventCreateKeyboardEvent(None, kc, False)
        Quartz.CGEventSetFlags(ev, 0)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)


def press_key(code, mods=0):
    if not mods:
        # No modifiers wanted — clear any stale state so plain keys stay plain
        clear_modifiers()
        time.sleep(0.005)
    # Arrow keys need FN+NPAD flags to match physical keypresses
    if code in ARROW_KEYS:
        mods |= FN | NPAD
    # Key down
    ev = Quartz.CGEventCreateKeyboardEvent(None, code, True)
    Quartz.CGEventSetFlags(ev, mods)
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)
    time.sleep(0.01)
    # Key up
    ev = Quartz.CGEventCreateKeyboardEvent(None, code, False)
    Quartz.CGEventSetFlags(ev, 0)
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)
    # Clear modifier state after combos
    if mods:
        time.sleep(0.01)
        clear_modifiers()
    time.sleep(0.01)


def get_mouse_pos():
    ev = Quartz.CGEventCreate(None)
    pt = Quartz.CGEventGetLocation(ev)
    return pt.x, pt.y


def move_mouse(x, y):
    ev = Quartz.CGEventCreateMouseEvent(
        None, Quartz.kCGEventMouseMoved, (x, y), Quartz.kCGMouseButtonLeft)
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)


def click(x, y):
    for t in (Quartz.kCGEventLeftMouseDown, Quartz.kCGEventLeftMouseUp):
        ev = Quartz.CGEventCreateMouseEvent(None, t, (x, y), Quartz.kCGMouseButtonLeft)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)
    time.sleep(0.02)


def middle_click(x, y):
    for down in (True, False):
        ev = Quartz.CGEventCreateMouseEvent(
            None,
            Quartz.kCGEventOtherMouseDown if down else Quartz.kCGEventOtherMouseUp,
            (x, y),
            Quartz.kCGMouseButtonCenter)
        Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)
    time.sleep(0.02)


def scroll(dy, dx=0):
    ev = Quartz.CGEventCreateScrollWheelEvent(
        None, Quartz.kCGScrollEventUnitPixel, 2, int(dy), int(dx))
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, ev)


# ═══════════════════════════════════════════════════════════════
# Controller helpers
# ═══════════════════════════════════════════════════════════════

def axis_norm(joystick, axis):
    val = joystick.get_axis(axis)
    if axis in (AXIS_LT, AXIS_RT):
        # Triggers report -1 (released) to 1 (fully pressed)
        val = (val + 1.0) / 2.0
        if val < DEADZONE:
            return 0.0
        return (val - DEADZONE) / (1.0 - DEADZONE)
    if abs(val) < DEADZONE:
        return 0.0
    sign = 1 if val > 0 else -1
    return sign * (abs(val) - DEADZONE) / (1.0 - DEADZONE)


# ═══════════════════════════════════════════════════════════════
# Main loop
# ═══════════════════════════════════════════════════════════════

MAPPING_TABLE = """\
┌─────────────────┬──────────────────────────────────────────┐
│ Control         │ Action                                   │
├─────────────────┼──────────────────────────────────────────┤
│ Left Stick      │ Mouse movement (with acceleration)      │
│ Right Stick     │ Scroll (↕↔, with acceleration)          │
│ L-Stick Click   │ Toggle D-pad mode: navigation ↔ arrows  │
│ R-Stick Click   │ Delete line (Ctrl+U)                     │
├─────────────────┼──────────────────────────────────────────┤
│ A               │ Left click                               │
│ B               │ Backspace                                │
│ X               │ Middle click                             │
│ Y               │ Enter                                    │
├─────────────────┼──────────────────────────────────────────┤
│ LB / RB         │ Switch tab (Cmd+←/→)                     │
│ LT / RT         │ Switch desktop (Ctrl+←/→)                │
├─────────────────┼──────────────────────────────────────────┤
│ Start (≡)       │ Delete word (Ctrl+W)                     │
│ Back (⧉)        │ Escape                                   │
│ Share           │ Quit JoyCode                             │
├─────────────────┼──────────────────────────────────────────┤
│ D-pad (nav)     │ ←→ pane, ↑ cycle apps, ↓ terminal       │
│ D-pad (arrows)  │ Arrow keys (hold to repeat)              │
└─────────────────┴──────────────────────────────────────────┘"""


def main():
    pygame.init()
    pygame.joystick.init()

    print("Waiting for controller... (connect via Bluetooth)")
    while pygame.joystick.get_count() == 0:
        pygame.event.pump()
        pygame.time.wait(200)

    pad = pygame.joystick.Joystick(0)
    pad.init()
    print(f"Connected: {pad.get_name()}")
    print(f"Buttons: {pad.get_numbuttons()}, Axes: {pad.get_numaxes()}\n")
    print(MAPPING_TABLE)
    print()

    clock = pygame.time.Clock()
    running = True
    lt_was_pressed = False
    rt_was_pressed = False
    scroll_accel = 0.0
    mouse_accel = 0.0

    # D-pad mode: False = navigation (pane/apps), True = arrow keys
    dpad_arrow_mode = False

    # Track held D-pad buttons for arrow key repeat
    dpad_held = {}  # btn -> {'key': keycode, 'next_fire': timestamp}

    while running:
        now = time.time()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.JOYBUTTONDOWN:
                b = event.button

                if b == BTN_SHARE:
                    print("\nShare button pressed — quitting.")
                    running = False
                    continue

                if b == BTN_LSTICK:
                    dpad_arrow_mode = not dpad_arrow_mode
                    dpad_held.clear()
                    mode_name = "ARROW KEYS" if dpad_arrow_mode else "NAVIGATION"
                    print(f"  D-pad → {mode_name}")
                    continue

                # D-pad handling
                if b in DPAD_BUTTONS:
                    if dpad_arrow_mode:
                        k = DPAD_ARROW_MAP[b]
                        press_key(k)
                        dpad_held[b] = {'key': k, 'next_fire': now + ARROW_INITIAL_DELAY}
                    else:
                        code, mods = DPAD_NAV_MAP[b]
                        press_key(code, mods)
                    continue

                # Regular button mapping
                action = BUTTON_MAP.get(b)
                if action is None:
                    continue
                if action == 'click':
                    x, y = get_mouse_pos()
                    click(x, y)
                elif action == 'middle_click':
                    x, y = get_mouse_pos()
                    middle_click(x, y)
                else:
                    code, mods = action
                    press_key(code, mods)

            elif event.type == pygame.JOYBUTTONUP:
                if event.button in dpad_held:
                    del dpad_held[event.button]

        # ── Arrow key repeat for held D-pad buttons ──
        for btn, info in list(dpad_held.items()):
            if now >= info['next_fire']:
                press_key(info['key'])
                info['next_fire'] = now + ARROW_REPEAT_RATE

        # ── Left stick → mouse movement ──
        lx = axis_norm(pad, AXIS_LX)
        ly = axis_norm(pad, AXIS_LY)
        if lx != 0 or ly != 0:
            mouse_accel = min(mouse_accel + MOUSE_ACCEL_RATE, MOUSE_MAX - MOUSE_BASE)
            speed = MOUSE_BASE + mouse_accel
            mag = min((lx**2 + ly**2)**0.5, 1.0)
            if mag > 0:
                dx = (lx / mag) * mag * speed
                dy = (ly / mag) * mag * speed
                cx, cy = get_mouse_pos()
                move_mouse(cx + dx, cy + dy)
        else:
            mouse_accel = 0.0

        # ── Right stick → scroll with acceleration ──
        rx = axis_norm(pad, AXIS_RX)
        ry = axis_norm(pad, AXIS_RY)
        if ry != 0 or rx != 0:
            scroll_accel = min(scroll_accel + SCROLL_ACCEL_RATE, SCROLL_MAX - SCROLL_BASE)
            speed = SCROLL_BASE + scroll_accel
            scroll(-ry * speed, -rx * speed)
        else:
            scroll_accel = 0.0

        # ── Triggers → edge-triggered actions ──
        lt = axis_norm(pad, AXIS_LT) if pad.get_numaxes() > AXIS_LT else 0.0
        rt = axis_norm(pad, AXIS_RT) if pad.get_numaxes() > AXIS_RT else 0.0

        if lt > TRIGGER_THRESHOLD and not lt_was_pressed:
            code, mods = TRIGGER_LEFT
            press_key(code, mods)
            lt_was_pressed = True
        elif lt <= TRIGGER_THRESHOLD:
            lt_was_pressed = False

        if rt > TRIGGER_THRESHOLD and not rt_was_pressed:
            code, mods = TRIGGER_RIGHT
            press_key(code, mods)
            rt_was_pressed = True
        elif rt <= TRIGGER_THRESHOLD:
            rt_was_pressed = False

        clock.tick(60)

    pad.quit()
    pygame.quit()
    print("Mapper stopped.")


if __name__ == "__main__":
    main()
