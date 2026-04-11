# Image2Ascii-Art
A small program that converts an input image into ASCII art.

It also supports GIF and video input by converting sampled frames into ASCII art.

Install locally with pip:

```bash
pip install .
```

Install in editable mode while developing:

```bash
pip install -e .
```

Install with uv:

```bash
uv sync
```

After installation, run the CLI from your shell:

```bash
uv run image2ascii /path/to/image.png
```
or
```bash
python src/image2ascii/main.py /path/to/image.png
```

Windows notes:

- If you are using a virtual environment, activate it first and then run `image2ascii`.

macOS and Linux notes:

- `pip install .` creates an `image2ascii` command in the active environment's bin directory.
- If installing with `pip install --user .`, ensure that your user-level Python bin directory is on `PATH`.

Optional arguments:

- `--out_path`, `-o`: Optional export path. If omitted, no file is written and the result is only shown in the terminal.
	- Still images support: `.txt`, `.png`, `.jpg`, `.jpeg`, `.webp`
	- GIF/video support: `.txt`, `.gif`
- `--scale`: Resize factor before conversion. Default is `0.5`.
- `--invert`: Invert brightness before converting to ASCII.
- `--equalize-hist`: Apply histogram equalization to increase contrast.
- `--edge-enhance`: Strength of Laplacian edge enhancement. `0` disables it.

OpenCV augmentation examples:

```bash
# Stronger contrast in darker images
image2ascii path/to/image.png --equalize-hist --mode detailed

# Sharper details while keeping grayscale tones
image2ascii path/to/image.png --edge-enhance 0.8

# Inverted style
image2ascii path/to/image.png --invert

# Export the generated ASCII art as a PNG
image2ascii path/to/image.png -o output/ascii-art.png

# Preview only (no export file)
image2ascii path/to/image.png --mode detailed --scale 0.5
```

The `--mode` value sets the character set for ascii convertion. Available options are: `default`, `detailed`, `blocks` and `dots`.

GIF and video examples:

```bash
# Convert every frame from a GIF into one ASCII text output (with frame separators)
image2ascii input/animation.gif --out_path output/animation_ascii.txt

# Export GIF/video input as an animated ASCII GIF
image2ascii input/clip.mp4 --out_path output/clip_ascii.gif --fps 15

# Play ASCII animation directly in the terminal
image2ascii input/clip.mp4 --frame-step 2 --max-frames 200 --animate --fps 15
```

Frame-related options:

- `--max-frames`: Maximum number of sampled frames to convert for GIF/video input.
- `--frame-step`: Convert every N-th frame.
- `--animate`: Play the converted ASCII frames in the terminal.
- `--fps`: Playback frame rate used with `--animate`.
- `--color`: Enable colored ASCII output in terminal previews and animations.
- `--no-color`: Force monochrome output even when `--color` is set.
- `--color-mode`: Color depth for `--color`: `ansi16`, `ansi256`, or `truecolor` (default).

Color output examples:

```bash
# Truecolor terminal preview
image2ascii path/to/image.png --color --color-mode truecolor

# 256-color animation for broader terminal compatibility
image2ascii path/to/clip.mp4 --color --color-mode ansi256 --fps 15
```

If `uv` is not installed yet, install it first:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

TODO: Always animate or show the ascii art in the console as default. If the user is happy with the result, --export can be used to save the result as png, gif or text. Add color.