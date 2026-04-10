import argparse
from pathlib import Path
import shutil
import sys
import time
import PIL.Image as img
from image2ascii.ascii import build_ascii_image
from image2ascii.media import is_gif, is_video, iter_gif_frames, iter_video_frames


def resolve_output_path(input_path, out_path):
    if out_path:
        return Path(out_path)

    return input_path.with_name(f"{input_path.stem}_ascii.txt")


def resolve_columns():
    if sys.stdout.isatty():
        terminal_width = shutil.get_terminal_size(fallback=(80, 24)).columns
        return max(1, terminal_width - 1)

    return 80


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert a local image into ASCII art and save it to a text file."
    )
    parser.add_argument("image_path", help="Path to the local input image.")
    parser.add_argument(
        "--out_path",
        "-o",
        default=None,
        help="Path to the output text file. Default: same folder as the image, named <image>_ascii.txt.",
    )
    parser.add_argument(
        "--mode",
        "-m",
        default="default",
        help="ASCII character sequence from darkest to lightest, for example '@#$%%?*+;:,.'.",
    )
    parser.add_argument(
        "--scale",
        "-s",
        type=float,
        default=0.5,
        help="Resize factor applied before conversion. Default: 0.5.",
    )
    parser.add_argument(
        "--invert",
        action="store_true",
        help="Invert grayscale values before ASCII conversion.",
    )
    parser.add_argument(
        "--equalize-hist",
        action="store_true",
        help="Apply histogram equalization to improve contrast.",
    )
    parser.add_argument(
        "--edge-enhance",
        type=float,
        default=0.0,
        help="Strength of Laplacian edge enhancement. 0 disables it.",
    )
    parser.add_argument(
        "--max-frames",
        type=int,
        default=None,
        help="Maximum number of sampled frames to convert for GIF/video input.",
    )
    parser.add_argument(
        "--frame-step",
        type=int,
        default=1,
        help="Only convert every N-th frame for GIF/video input.",
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=12.0,
        help="Playback frame rate for terminal animation when --animate is used.",
    )
    parser.add_argument(
        "--animate",
        action="store_true",
        help="Animate sampled ASCII frames in the terminal for GIF/video input.",
    )
    return parser.parse_args()


def _render_ascii_frame(image, args, char_set):
    columns = resolve_columns()
    return build_ascii_image(
        image,
        char_set,
        resize_factor=None,
        max_width=columns,
        invert=args.invert,
        equalize_hist=args.equalize_hist,
        edge_enhance=args.edge_enhance,
        debug=False,
    )


def _write_ascii_frames(output_path, frames):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        for i, frame in enumerate(frames):
            file.write(f"--- FRAME {i} ---\n")
            file.write(frame)
            file.write("\n")


def _animate_ascii_frames(frames, fps):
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


def main():
    ascii_char_sets = {
        "default": "@%#*+=-:. ",
        "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,^`'. ",
        "blocks": "█▓▒░ ",
        "dots": "Oo:. ",
    }

    args = parse_args()
    input_path = Path(args.image_path)
    output_path = resolve_output_path(input_path, args.out_path)
    char_set = ascii_char_sets[args.mode]

    if args.edge_enhance < 0:
        raise SystemExit("--edge-enhance must be >= 0.")
    if args.frame_step < 1:
        raise SystemExit("--frame-step must be >= 1.")
    if args.max_frames is not None and args.max_frames < 1:
        raise SystemExit("--max-frames must be >= 1 when provided.")

    if is_gif(input_path) or is_video(input_path):
        try:
            if is_gif(input_path):
                frame_iter = iter_gif_frames(
                    input_path,
                    max_frames=args.max_frames,
                    frame_step=args.frame_step,
                )
            else:
                frame_iter = iter_video_frames(
                    input_path,
                    max_frames=args.max_frames,
                    frame_step=args.frame_step,
                )

            ascii_frames = [
                _render_ascii_frame(frame, args, char_set) for frame in frame_iter
            ]
        except FileNotFoundError as exc:
            raise SystemExit(f"Unable to find input: {input_path}") from exc
        except OSError as exc:
            raise SystemExit(f"Unable to open input: {input_path}") from exc

        if not ascii_frames:
            raise SystemExit("No frames were decoded from the input.")

        _write_ascii_frames(output_path, ascii_frames)
        print(f"Saved {len(ascii_frames)} ASCII frames to {output_path}")

        if args.animate:
            _animate_ascii_frames(ascii_frames, args.fps)

        return

    try:
        image = img.open(input_path)
    except FileNotFoundError as exc:
        raise SystemExit(f"Unable to find image: {input_path}") from exc
    except OSError as exc:
        raise SystemExit(f"Unable to open image: {input_path}") from exc

    ascii_img = build_ascii_image(
        image,
        char_set,
        args.scale,
        invert=args.invert,
        equalize_hist=args.equalize_hist,
        edge_enhance=args.edge_enhance,
        debug=False,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        file.write(ascii_img)

    ascii_img_print = _render_ascii_frame(image, args, char_set)
    print(ascii_img_print)
    print(f"Saved ASCII art to {output_path}")