import math
import sys

# Default values (will be overwritten if args provided)
accel_x = 0.0
accel_y = 0.0
accel_z = 9.8

if len(sys.argv) >= 4:
    accel_x = float(sys.argv[1])
    accel_y = float(sys.argv[2])
    accel_z = float(sys.argv[3])
else:
    print("Usage: python3 find_tilt.py <accel_x> <accel_y> <accel_z>")
    print("Using default values for demonstration...")

# --- CALCULATION ---
# Roll (Side-to-side tilt)
roll  = math.atan2(accel_y, accel_z)
# Pitch (Front-to-back tilt)
pitch = math.atan2(-accel_x, math.sqrt(accel_y*accel_y + accel_z*accel_z))

print("-" * 30)
print(f"INPUT:  x={accel_x}, y={accel_y}, z={accel_z}")
print(f"URDF ROLL (r):  {roll:.4f}")
print(f"URDF PITCH (p): {pitch:.4f}")
print("-" * 30)
print(f"Copy this to your URDF 'rpy':")
print(f'rpy="{roll:.4f} {pitch:.4f} 0"')
