# Wheelchair Teleop Control Guide

## 🎮 Video Game-Style Joystick Control

Your joystick is now configured exactly like a video game controller!

### LEFT STICK Controls Everything:
- **Push UP**: Forward (speed increases gradually)
- **Push DOWN**: Backward (speed increases gradually)  
- **Push LEFT**: Turn left (turning speed increases)
- **Push RIGHT**: Turn right (turning speed increases)
- **CENTER**: Stop (returns to zero)

### Buttons:
- **RB (Right Bumper)**: Hold for TURBO mode (2x speed)
- **L Stick Button**: Optional safety (change `enable_button: 4` to require holding LB)

### Speed Settings (in `joystick_params.yaml`):
- `scale_linear.x: 0.5` → Max speed 0.5 m/s forward/backward
- `scale_angular.yaw: 1.0` → Max turning 1.0 rad/s
- Gradual: Stick position directly controls speed (50% push = 50% speed)

## ⌨️ Keyboard Control

Keyboard also supports **gradual speed**:

### Keys:
```
          i    (Forward)
     j    k    l
   (Left)(Stop)(Right)
          ,    (Backward)
```

- **Press once**: Increase speed in that direction
- **`k`**: Instant stop
- **`q/z`**: Increase/decrease max speed
- **`x`**: Emergency stop

### Speed increases with each press:
- 1 press = slow
- 2 presses = medium
- 3 presses = fast

## 🚀 How to Use

### 1. Launch Keyboard Control (Default):
```bash
ros2 launch wheelchair teleop.launch.py
```

### 2. Launch Joystick Control:
```bash
# Connect your Xbox/PS controller first
ros2 launch wheelchair teleop.launch.py use_joystick:=true
```

### 3. Drive Around!
- Keyboard window will open (or joystick will be active)
- Move the stick/press keys
- Speed changes smoothly based on input
- Release/center to stop

## 🔧 Tuning

If too fast/slow, edit `joystick_params.yaml`:
```yaml
scale_linear:
  x: 0.3  # Slower (was 0.5)
scale_angular:
  yaw: 0.7  # Slower turning (was 1.0)
```

Then restart the launch file.
