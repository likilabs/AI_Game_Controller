# 🎮 AI Full-Body Game Controller

**Control any running game (like Subway Surfers) using your real-time body movements!**

This Python application uses your webcam to track your body position. It translates your movements into keyboard commands with zero lag. It is fully cross-platform and optimized for both **Windows** and **macOS** (including M1/M2/M3 Apple Silicon).

## ✨ Features
* **Multi-Stage Steering:** * Lean a little -> Move 1 Lane.
    * Lean further -> Move 2 Lanes instantly.
* **Zero Lag Mode:** Optimized resolution (640x480) and processing for high-speed gaming.
* **Cross-Platform:** Automatically detects your OS and loads the correct drivers (`pydirectinput` for Windows, `pynput` for Mac).
* **Visual HUD:** See your skeleton and control zones (White & Cyan lines) in real-time.

---

## 🛠️ Installation & Setup

### 1. Install Python
Ensure you have Python installed (Version 3.8 or newer).
* [Download Python Here](https://www.python.org/downloads/)

### 2. Install Dependencies
Open your **Terminal** (macOS) or **Command Prompt** (Windows), navigate to this project folder, and run:

```bash
pip install -r requirements.txt

🚀 How to Run
Start the Controller: Run the following command in your terminal:

# python main.py


Position Yourself:

Stand back so the camera sees your Head and Shoulders.

You will see colored lines on the screen:

Yellow Line: Jump Threshold (Move head above this).

Red Line: Duck Threshold (Squat below this).

White Lines: Lean here to move 1 Lane.

Cyan Lines: Lean here to move 2 Lanes.

Start Gaming:

Open a game like Subway Surfers Web in your browser.

Jump: Move your head UP.

Duck: Squat DOWN.

Move: Lean Left or Right to steer.

Quit:

Click on the camera window and press q on your keyboard to exit.

⚠️ Troubleshooting
For Mac Users (Permission Error)
If the camera works but the keys are not pressing in the game:

Go to System Settings > Privacy & Security > Accessibility.

Find Terminal (or VS Code if running from there) in the list.

Turn the Toggle ON to allow it to control your keyboard.

Restart the script.

For Windows Users
If you get an error saying pydirectinput is missing:

Ensure you ran pip install -r requirements.txt.

If using a virtual environment, make sure it is activated.

⚙️ Customization (Optional)
You can adjust the sensitivity in main.py if the controls feel too fast or too slow for you. Look for the __init__ section:

Python
# Edit these values (0.0 = Top/Left, 1.0 = Bottom/Right)
self.JUMP_LINE = 0.40  # Lower this (e.g., 0.35) to make jumping HARDER
self.DUCK_LINE = 0.60  # Raise this (e.g., 0.65) to make ducking HARDER
Built with ❤️ using Python, OpenCV, and MediaPipe.