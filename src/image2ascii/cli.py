import argparse
from pathlib import Path
import shutil
import sys
import PIL.Image as img
from image2ascii.ascii import build_ascii_image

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
        help="ASCII character sequence from darkest to lightest, for example '@#$%?*+;:,.'.",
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
    return parser.parse_args()


def main():
    ascii_char_sets = {
        "default": "@%#*+=-:. ",
        "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\|()1{}[]?-_+~<>i!lI;:,^`'. ",
        "blocks": "█▓▒░ ",
    }

    args = parse_args()
    input_path = Path(args.image_path)
    output_path = resolve_output_path(input_path, args.out_path)
    char_set = ascii_char_sets[args.mode]

    if args.edge_enhance < 0:
        raise SystemExit("--edge-enhance must be >= 0.")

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
        debug=True
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        file.write(ascii_img)

    # build seperate ascii image for console printing
    columns = resolve_columns()
    ascii_img_print = build_ascii_image(
        image,
        char_set,
        resize_factor=None,
        max_width=columns,
        invert=args.invert,
        equalize_hist=args.equalize_hist,
        edge_enhance=args.edge_enhance,
        debug=False
    )
    print(ascii_img_print)
    print(f"Saved ASCII art to {output_path}")