# JoyCode

Map a game controller to keyboard and mouse for vibe coding on macOS.

Use voice input for text, use the controller for everything else — mouse, scrolling, tab switching, desktop switching, line editing. Code from the couch.

## Why

Vibe coding flips the input ratio: instead of 90% typing / 10% navigation, you're mostly reading, scrolling, approving, and switching windows. A game controller is already optimized for exactly this — directional control + discrete actions. Pair it with voice-to-text (e.g. [Wispr Flow](https://wisprflow.ai)) and you don't need a keyboard at all.

## Setup

```
pip install pygame pyobjc-framework-Quartz
```

Grant your terminal app permissions in **System Settings → Privacy & Security**:
- Accessibility
- Input Monitoring

## Usage

```
python joycode.py
```

Connect your controller via Bluetooth. JoyCode will wait until it detects one.

## Default mappings (Xbox Series X)

```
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
└─────────────────┴──────────────────────────────────────────┘
```

## Customizing

Edit the mapping section near the top of `joycode.py`:

```python
BUTTON_MAP = {
    BTN_A:  'click',                    # Left click
    BTN_B:  (KEY['w'], CTRL),           # Delete word
    BTN_Y:  (KEY['return'], 0),         # Enter
    # ...add your own
}
```

**Different controller?** Button indices vary by manufacturer. Run `identify.py` to find your controller's button and axis numbers, then update the `BTN_*` constants.

## Gotchas

- **macOS arrow key events need FN + NumericPad flags** to trigger system shortcuts (like Ctrl+←/→ for desktop switching). JoyCode handles this automatically.
- **Modifier keys can stick** after sending key combos. JoyCode clears modifier state before plain keypresses and after combos to prevent this.
- **Trigger axes may initialize at 0** (midpoint) instead of -1 before first use. JoyCode uses edge-triggering to avoid phantom activations on startup.
- **Button indices differ between controllers and OSes.** Always verify with `identify.py` — don't trust online references.

## License

MIT
