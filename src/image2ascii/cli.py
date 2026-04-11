import argparse
from pathlib import Path
import PIL.Image as img
from image2ascii.ascii import (
    animate_ascii_frames,
    build_ascii_image,
    init_terminal_output,
    render_ascii_frame,
    save_ascii_frames_text,
    save_ascii_gif,
    save_ascii_image,
    save_ascii_text,
)
from image2ascii.media import is_gif, is_video, iter_gif_frames, iter_video_frames


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert local images/videos/GIFs into ASCII art with optional export."
    )
    parser.add_argument("image_path", help="Path to the local input image.")
    parser.add_argument(
        "--out_path",
        default=None,
        help="Optional export path. No file is written if omitted. Still images: .txt/.png/.jpg/.jpeg/.webp. GIF/video: .txt/.gif.",
    )
    parser.add_argument(
        "--mode",
        choices=["default", "detailed", "blocks", "dots"],
        default="default",
        help="ASCII character sequence modes.",
    )
    parser.add_argument(
        "--scale",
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
        "--fps",
        type=float,
        default=12.0,
        help="Playback frame rate for terminal animation when --animate is used.",
    )
    parser.add_argument(
        "--color",
        action="store_true",
        help="Enable colored ASCII output in terminal previews/animations.",
    )
    parser.add_argument(
        "--color-mode",
        choices=["ansi256", "truecolor"],
        default="truecolor",
        help="Color depth for --color. Default: truecolor.",
    )
    return parser.parse_args()


def main():
    ascii_char_sets = {
        "default": "@%#*+=-:. ",
        "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,^`'. ",
        "blocks": "█▓▒░ ",
        "dots": "Oo:. ",
    }
    args = parse_args()
    init_terminal_output()
    input_path = Path(args.image_path)
    out_path = Path(args.out_path) if args.out_path else None
    char_set = ascii_char_sets[args.mode]
    output_suffix = out_path.suffix.lower() if out_path else None

    if args.edge_enhance < 0:
        raise SystemExit("--edge-enhance must be >= 0.")
    if args.fps < 1:
        raise SystemExit("--fps must be >= 1.")
    if out_path and not output_suffix:
        raise SystemExit("--out_path must include a file extension such as .txt or .png.")

    if is_gif(input_path) or is_video(input_path):
        # gifs or videos

        if out_path and (not is_gif(out_path) or not is_video(out_path)):
            raise SystemExit(
                "For GIF/video input, supported export formats are .txt and .gif."
            )

        try:
            if is_gif(input_path):
                frame_iter = iter_gif_frames(input_path)
            else:
                frame_iter = iter_video_frames(input_path)

            preview_frames = []
            export_frames = []
            for frame in frame_iter:
                preview_frames.append(render_ascii_frame(frame, args, char_set))
                if out_path:
                    export_frames.append(
                        build_ascii_image(
                            frame,
                            char_set,
                            args.scale,
                            invert=args.invert,
                            equalize_hist=args.equalize_hist,
                            edge_enhance=args.edge_enhance,
                            color=False,
                        )
                    )
        except FileNotFoundError as exc:
            raise SystemExit(f"Unable to find input: {input_path}") from exc
        except OSError as exc:
            raise SystemExit(f"Unable to open input: {input_path}") from exc

        if not preview_frames:
            raise SystemExit("No frames were decoded from the input.")

        if out_path:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            if output_suffix == ".txt":
                save_ascii_frames_text(export_frames, out_path)
            else:
                save_ascii_gif(export_frames, out_path, fps=args.fps)
            print(f"Saved ASCII art to {out_path}")

        animate_ascii_frames(preview_frames, args.fps)
    else:
        # image

        if out_path and output_suffix not in {".txt", ".png", ".jpg", ".jpeg", ".webp"}:
            raise SystemExit(
                "For still images, supported export formats are .txt, .png, .jpg, .jpeg, .webp."
            )

        try:
            image = img.open(input_path)
        except FileNotFoundError as exc:
            raise SystemExit(f"Unable to find image: {input_path}") from exc
        except OSError as exc:
            raise SystemExit(f"Unable to open image: {input_path}") from exc

        ascii_export = None
        if out_path:
            # export ascii image
            ascii_export = build_ascii_image(
                image,
                char_set,
                args.scale,
                invert=args.invert,
                equalize_hist=args.equalize_hist,
                edge_enhance=args.edge_enhance,
                color=False,
            )

            out_path.parent.mkdir(parents=True, exist_ok=True)
            if output_suffix == ".txt":
                save_ascii_text(ascii_export, out_path)
            else:
                save_ascii_image(ascii_export, out_path)

            print(f"Saved ASCII art to {out_path}")

        else:
            # just display ascii image
            ascii_img_print = render_ascii_frame(image, args, char_set)
            print(ascii_img_print)
