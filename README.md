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
image2ascii /path/to/image.png --chars "@#$%?*+;:,."
```

Run without installing by using uv:

```bash
uv run image2ascii /path/to/image.png --chars "@#$%?*+;:,."
```

Custom output path:

```bash
uv run image2ascii /path/to/image.png --out_path output/out.txt --chars "@#$%?*+;:,."
```

You can also run the package as a module:

```bash
python -m image2ascii /path/to/image.png --chars "@#$%?*+;:,."
```

The legacy wrapper still works too:

```bash
python ascii.py /path/to/image.png --chars "@#$%?*+;:,."
```

Windows notes:

- `pip install .` creates `image2ascii.exe` in the active environment's Scripts directory.
- If you are using a virtual environment, activate it first and then run `image2ascii`.

macOS and Linux notes:

- `pip install .` creates an `image2ascii` command in the active environment's bin directory.
- If installing with `pip install --user .`, ensure that your user-level Python bin directory is on `PATH`.

Optional arguments:

- `--out_path`, `-o`: Optional output path. If omitted, the script writes next to the input image using the name `<image>_ascii.txt`.
- `--scale`: Resize factor before conversion. Default is `0.5`.
- `--columns`, `-w`: Maximum ASCII width in characters. If omitted, the CLI fits the output to the current terminal width.
- `--gamma`: Gamma correction value. Default is `1.0` (no change).
- `--invert`: Invert brightness before converting to ASCII.
- `--equalize-hist`: Apply histogram equalization to increase contrast.
- `--edge-enhance`: Strength of Laplacian edge enhancement. `0` disables it.
- `--edge-only`: Use Canny edge output only (line-art style ASCII).

OpenCV augmentation examples:

```bash
# Stronger contrast in darker images
image2ascii images/snow-leopard-cub.png --equalize-hist --gamma 1.2

# Sketch-like output
image2ascii images/snow-leopard-cub.png --edge-only --chars "@#S%?*+;:,."

# Sharper details while keeping grayscale tones
image2ascii images/snow-leopard-cub.png --edge-enhance 0.8

# Inverted style
image2ascii images/snow-leopard-cub.png --invert
```

The `--chars` value is read from darkest to lightest. The output file path can include both a directory and file name, and missing directories are created automatically.

GIF and video examples:

```bash
# Convert every frame from a GIF into one ASCII text output (with frame separators)
image2ascii input/animation.gif --out_path output/animation_ascii.txt

# Sample every 3rd frame and stop after 120 sampled frames
image2ascii input/clip.mp4 --frame-step 3 --max-frames 120 --out_path output/clip_ascii.txt

# Play ASCII animation directly in the terminal
image2ascii input/clip.mp4 --frame-step 2 --max-frames 200 --animate --fps 15
```

Frame-related options:

- `--max-frames`: Maximum number of sampled frames to convert for GIF/video input.
- `--frame-step`: Convert every N-th frame.
- `--animate`: Play the converted ASCII frames in the terminal.
- `--fps`: Playback frame rate used with `--animate`.

If `uv` is not installed yet, install it first:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

TODO: Always animate or show the ascii art in the console as default. If the user is happy with the result, --export can be used to save the result as png, gif or text. Add color.