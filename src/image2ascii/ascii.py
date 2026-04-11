import shutil
import sys
import time
from pathlib import Path
from colorama import Style, just_fix_windows_console
from PIL import Image, ImageDraw, ImageFont
from image2ascii.transform import apply_augmentations, resize


def init_terminal_output():
    just_fix_windows_console()


def resolve_columns():
    if sys.stdout.isatty():
        terminal_width = shutil.get_terminal_size(fallback=(80, 24)).columns
        return max(1, terminal_width - 1)

    return 80


def generate_ascii(image, ascii_chars):
    if not ascii_chars:
        raise ValueError("ASCII sequence must not be empty.")

    pixels = image.getdata()
    max_index = len(ascii_chars) - 1

    return "".join(ascii_chars[pixel * max_index // 255] for pixel in pixels)


def _rgb_to_ansi(r, g, b, color_mode):

    if color_mode == "ansi256":
        r6 = round(r / 255 * 5)
        g6 = round(g / 255 * 5)
        b6 = round(b / 255 * 5)
        code = 16 + (36 * r6) + (6 * g6) + b6
        ansi_code = f"\x1b[38;5;{code}m"
    else:
        ansi_code = f"\x1b[38;2;{r};{g};{b}m"

    return ansi_code


def colored_ascii(image_rgb, ascii_str, color_mode):
    # Normalize input modes (e.g. RGBA, P) so pixel tuples are always (r, g, b).
    image_rgb = image_rgb.convert("RGB")
    pixels = list(image_rgb.getdata())
    width = image_rgb.width
    rows = []

    for i in range(0, len(ascii_str), width):
        row_chars = ascii_str[i:i + width]
        row_pixels = pixels[i:i + width]
        row = []

        for char, (r, g, b) in zip(row_chars, row_pixels):
            row.append(_rgb_to_ansi(r, g, b, color_mode))
            row.append(char)

        row.append(Style.RESET_ALL)
        rows.append("".join(row))

    return "\n".join(rows) + "\n"


def build_ascii_image(
    image,
    ascii_chars,
    resize_factor=None,
    max_width=None,
    invert=False,
    equalize_hist=False,
    edge_enhance=0.0,
    color=False,
    color_mode="truecolor",
):
    image = resize(image, resize_factor, max_width)
    image_gray = apply_augmentations(
        image.convert("L"),
        invert=invert,
        equalize_hist=equalize_hist,
        edge_enhance=edge_enhance,
    )
    ascii_str = generate_ascii(image_gray, ascii_chars)

    if color:
        return colored_ascii(image, ascii_str, color_mode)
    else:
        ascii_img = ""
        for i in range(0, len(ascii_str), image_gray.width):
            ascii_img += ascii_str[i:i + image_gray.width] + "\n"

        return ascii_img


def _load_monospace_font(font_size):
    # Prefer FreeMono when it exists locally, then try common mono fallbacks.
    candidates = [
        "FreeMono.ttf",
        "/usr/share/fonts/truetype/freefont/FreeMono.ttf",
        "/usr/share/fonts/gnu-free/FreeMono.ttf",
        "DejaVuSansMono.ttf",
        "LiberationMono-Regular.ttf",
    ]

    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=font_size)
        except OSError:
            continue

    return ImageFont.load_default()


def _ascii_text_to_image(
    ascii_text,
    font_size=12
):
    """
    Convert ascii text to a rendered image using a monospace font.
    """

    lines = ascii_text.splitlines() or [""]
    font = _load_monospace_font(font_size)

    # For both default and custom fonts, use 'getbbox' to measure 'X'
    left, top, right, bottom = font.getbbox("X")
    char_width = right - left
    char_height = bottom - top

    # Determine the required image size
    max_line_width = max(len(line) for line in lines)
    img_width = char_width * max_line_width
    img_height = char_height * len(lines)

    # Create a transparent RGBA image
    img = Image.new("RGBA", (img_width, img_height), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)

    # Draw each line of ASCII text
    y_offset = 0
    for line in lines:
        draw.text((0, y_offset), line, fill=(0, 0, 0), font=font)
        y_offset += char_height

    return img


def save_ascii_text(ascii_text, output_path):
    with output_path.open("w", encoding="utf-8") as file:
        file.write(ascii_text)


def save_ascii_frames_text(ascii_frames, output_path):
    with output_path.open("w", encoding="utf-8") as file:
        for index, frame in enumerate(ascii_frames, start=1):
            file.write(f"--- frame {index} ---\n")
            file.write(frame)
            if not frame.endswith("\n"):
                file.write("\n")
            file.write("\n")


def save_ascii_image(
    ascii_text,
    output_path,
    font_size=12
):
    rendered = _ascii_text_to_image(
        ascii_text,
        font_size=font_size
    )

    rendered.save(output_path)


def save_ascii_gif(
    ascii_frames,
    output_path,
    fps=12.0,
    font_size=12,
    foreground="black",
    background="white",
    padding=12,
):
    if not ascii_frames:
        raise ValueError("No frames to export.")

    rendered_frames = [
        _ascii_text_to_image(
            frame,
            font_size=font_size
        )
        for frame in ascii_frames
    ]

    duration_ms = max(1, int(round(1000 / fps)))
    rendered_frames[0].save(
        output_path,
        save_all=True,
        append_images=rendered_frames[1:],
        duration=duration_ms,
        loop=0,
    )


def render_ascii_frame(image, args, char_set):
    columns = resolve_columns()
    return build_ascii_image(
        image,
        char_set,
        resize_factor=None,
        max_width=columns,
        invert=args.invert,
        equalize_hist=args.equalize_hist,
        edge_enhance=args.edge_enhance,
        color=args.color,
        color_mode=args.color_mode,
    )


def animate_ascii_frames(frames, fps):
    if fps <= 0:
        raise SystemExit("--fps must be > 0.")

    delay = 1.0 / fps

    if not sys.stdout.isatty():
        for frame in frames:
            print(frame)
            time.sleep(delay)
        return

    # Hide cursor and redraw in place to reduce flicker.
    next_tick = time.perf_counter()
    sys.stdout.write("\x1b[?25l\x1b[2J")
    sys.stdout.flush()
    try:
        for frame in frames:
            now = time.perf_counter()
            if now < next_tick:
                time.sleep(next_tick - now)

            sys.stdout.write("\x1b[H")
            sys.stdout.write(frame)
            sys.stdout.write("\x1b[J")
            sys.stdout.flush()
            next_tick += delay
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[?25h\n")
        sys.stdout.flush()