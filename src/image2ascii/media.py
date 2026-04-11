from __future__ import annotations
from pathlib import Path
from typing import Iterable
import cv2
import numpy as np
import PIL.Image as img
from PIL import ImageSequence


def is_gif(path: Path) -> bool:
    return path.suffix.lower() == ".gif"


def is_video(path: Path) -> bool:
    return path.suffix.lower() in {
        ".mp4",
        ".mov",
        ".avi",
        ".mkv",
        ".webm",
        ".m4v",
    }


def iter_gif_frames(path: Path) -> Iterable[img.Image]:

    with img.open(path) as gif:
        for frame in ImageSequence.Iterator(gif):
            # Copy+convert detaches frame data from the source file handle.
            yield frame.convert("RGB").copy()


def iter_video_frames(path: Path) -> Iterable[img.Image]:
    
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise OSError(f"Unable to open video: {path}")

    try:
        while True:
            success, frame = capture.read()
            if not success:
                break

            # OpenCV reads BGR arrays; convert to RGB for Pillow.
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            yield img.fromarray(np.asarray(rgb), mode="RGB")
    finally:
        capture.release()