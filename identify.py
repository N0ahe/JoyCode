#!/usr/bin/env python3
"""Press each button/axis on the controller to see its index.

Use this to find the correct button numbers for your specific controller,
then update the BTN_* constants in joycode.py.
"""
import pygame

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("No controller found. Connect one and try again.")
    raise SystemExit(1)

pad = pygame.joystick.Joystick(0)
pad.init()
print(f"Controller: {pad.get_name()}")
print(f"Buttons: {pad.get_numbuttons()}, Axes: {pad.get_numaxes()}, Hats: {pad.get_numhats()}")
print("\nPress buttons and move sticks. Ctrl+C to quit.\n")

try:
    while True:
        for event in pygame.event.get():
            if event.type == pygame.JOYBUTTONDOWN:
                print(f"  BUTTON {event.button} DOWN")
            elif event.type == pygame.JOYBUTTONUP:
                print(f"  BUTTON {event.button} UP")
            elif event.type == pygame.JOYHATMOTION:
                print(f"  HAT {event.hat} = {event.value}")
            elif event.type == pygame.JOYAXISMOTION:
                if abs(event.value) > 0.3:
                    print(f"  AXIS {event.axis} = {event.value:.2f}")
        pygame.time.wait(16)
except KeyboardInterrupt:
    pass

pygame.quit()
print("\nDone.")
