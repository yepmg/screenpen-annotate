# ScreenPen

ScreenPen lets you draw and write on top of anything on your screen, like a browser, a PDF or your desktop.

There are two files:

- screenpen_windows.py is for Windows
- screenpen_mac.py is for Mac

Both work the same way.


## What it can do

- Draw with a pen
- Draw lines, arrows, boxes and circles
- Fill boxes and circles with colour
- Write text anywhere
- Erase, undo or clear everything
- Choose from 8 colours and 3 sizes
- Hide your drawings and show them again
- Switch to mouse mode to use your apps while your drawings stay on screen
- Move the toolbar anywhere


## What you need

Install Python 3 from https://www.python.org/downloads/

- On Windows, tick "Add Python to PATH" during setup.
- On Mac, use the python.org installer, not the Python that comes with macOS.

You don't need to install anything else.


## How to run on Windows

Open Command Prompt, PowerShell or the VS Code terminal. Go to the folder where the file is saved, then run it:

```
cd C:\Users\YourName\Downloads
python screenpen_windows.py
```

If python does not work, try:

```
py screenpen_windows.py
```

Tip: open the folder in File Explorer, type cmd in the address bar and press Enter. A terminal opens already inside that folder.


## How to run on Mac

Open Terminal or the VS Code terminal. Go to the folder where the file is saved, then run it:

```
cd ~/Downloads
python3 screenpen_mac.py
```

If the folder name has spaces, put it in quotes:

```
cd ~/Documents/"Code Playground"/screenpen
```


## How to use

1. Run the file. A toolbar appears at the top left of the screen.
2. Click a tool or a colour. Drawing mode turns on.
3. Draw on your screen.
4. Click Mouse or press Esc to use your apps again. Your drawings stay on screen.
5. Click Quit to close it.


## Toolbar buttons

- ⠿ : drag this to move the toolbar
- Mouse / Drawing : switch between using apps and drawing
- Pen : free drawing
- Line : straight line
- Arrow : arrow
- Box : rectangle
- Circle : circle or oval
- Text : click where you want text, type, then press Enter
- Eraser : removes any line or shape it touches
- Fill : makes boxes and circles solid
- Colour squares : pick a colour
- ● ● ● : small, medium or large size
- Undo : removes the last thing you drew
- Clear : removes everything
- Hide / Show : hides your drawings without deleting them
- Quit : closes ScreenPen


## Keyboard shortcuts

Windows:

- Esc : back to mouse mode
- Ctrl + Z : undo
- Right-click and drag : erase
- Shift while drawing a box or circle : perfect square or circle
- Enter : add the text you typed
- Ctrl + C in the terminal : close ScreenPen

Mac:

- Esc : back to mouse mode
- Cmd + Z : undo
- Two-finger click and drag : erase
- Shift while drawing a box or circle : perfect square or circle
- Return : add the text you typed
- Ctrl + C in Terminal : close ScreenPen

On Mac, keyboard shortcuts may not always work. You can always use the toolbar buttons instead.


## Good to know

- Drawings stay fixed on the screen. If you scroll a webpage, the page moves but your drawings do not.
- On Mac, ScreenPen may not show on top of full-screen apps. Use a normal window instead.
- Drawings are not saved when you close ScreenPen.


## Common problems

- "python is not recognized" on Windows: try py instead of python, or reinstall Python with "Add Python to PATH" ticked.
- "command not found: python3" on Mac: install Python from python.org.
- "No module named _tkinter": install Python from python.org.
- "No such file" or "can't open file": you are in the wrong folder. Use cd to go to the folder with the file first.
- It does not open at all: make sure you are using the right file for your computer.


## Made by

Manu Gupta
