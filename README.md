# Hold & Strike

A 1v1 fighting game controlled by object detection. A camera watches the players' held objects, and the detected object class decides the move. Class project for *Edge Machine Learning* (Prof. Dr.-Ing. Clemens Hage, HM).

## Status
- [x] Game logic (pygame): 1v1 and 1 vs bot, keyboard controlled
- [x] Detection classes defined
- [ ] Data acquisition and labelling
- [ ] Fine-tuning and evaluation
- [ ] Hailo compilation and live inference on the Raspberry Pi 5 + AI HAT
- [ ] Detector connected to the game

## The game
Two fighters face each other (they turn automatically when they switch sides).

| Move | Effect |
|---|---|
| slash | Close attack, fast, hits at the end of the animation |
| thrust | Far attack: a slow line that travels in a straight line and only hits if it touches the body |
| block | Shield: no damage while it is up |
| jump | Up to 1.5x the player height, only from the ground, slow fall |

Hits are height-aware, so jumping over a thrust dodges it.

### Keyboard controls
| | P1 | P2 (1v1 only) |
|---|---|---|
| Move | A / D | Left / Right |
| Jump | W | Up |
| Slash | F | , |
| Thrust | G | . |
| Block | H | / |

`R` restarts, `ESC` returns to the menu. In the menu, `1` = 1v1, `2` = 1 vs bot.

## Detection classes
Each player holds a **bar** (foam pool noodle, cut to about 35 cm) and an **orb** (inflatable ball), in their own colour. The pose of the bar is part of the class, so the model learns it directly:

| Class | Meaning |
|---|---|
| `bar_flat` | Bar held horizontally |
| `bar_upright` | Bar held vertically |
| `orb` | Ball |

With one set of colours per player (blue and yellow) this gives **6 classes**: `p1_bar_flat`, `p1_bar_upright`, `p1_orb`, `p2_bar_flat`, `p2_bar_upright`, `p2_orb`. Colour tells the players apart, even when they cross. A 3-class variant (players split by frame half) is trained as a comparison experiment.

Planned mapping from classes to actions: `bar_flat` moves the player toward the opponent, `bar_upright` jumps, and showing the `orb` attacks (slash if the opponent is in range, thrust otherwise).

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pygame
python main.py
```
Training dependencies (planned): `ultralytics`, `onnx`, `onnxruntime`, plus PyTorch with CUDA.
