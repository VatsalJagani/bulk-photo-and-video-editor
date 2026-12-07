# Bulk Photo Editor

A small desktop app that fixes a whole folder of photos at once. It was first built to get wedding photos ready for an LED screen.

![Bulk Photo Editor](https://github.com/VatsalJagani/bulk-photo-and-video-editor/blob/develop/docs/screenshot.png?raw=true)

## What it does

- **Fix rotation with AI:** turns sideways and upside-down photos upright.
- **Resize:** crops, stretches or adds borders to reach a size or ratio such as `1920x1080` or `16:9`. Portrait photos get the portrait version.
- **Sort landscape and portrait:** adds `h_` or `v_` to the start of each file name.
- **Change capture date:** sets the date the photo was taken and keeps its time of day. JPEG only, and the picture itself is not re-compressed.
- **Reduce size:** shrinks width and height by the same scale, never below 200 px.

Edits replace the original files, so work on a copy of the folder. Each file is written to a temporary file first and swapped in, so a crash never leaves a half-written photo. A photo that can't be read is skipped and listed in the log file.

## Set up

Python 3.10 or newer, with Tk (included in the python.org installers).

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

For AI rotation also install the model packages (PyTorch is a large download):

```
python -m pip install -r requirements-ai.txt
```

## Run

```
python app.py
```

Drop a folder on the window or press **Choose folder…**, then press the button for the edit you want.

## Test

```
python -m pip install -r requirements-dev.txt
python -m pytest
RUN_AI_TESTS=1 python -m pytest   # also checks AI rotation on a sample photo
```
