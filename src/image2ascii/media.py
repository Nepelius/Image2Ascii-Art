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


def _take_frame(index: int, max_frames: int | None, frame_step: int) -> bool:
    if index % frame_step != 0:
        return False

    if max_frames is None:
        return True

    sampled_index = index // frame_step
    return sampled_index < max_frames


def iter_gif_frames(
    path: Path,
    max_frames: int | None = None,
    frame_step: int = 1,
) -> Iterable[img.Image]:
    if frame_step < 1:
        raise ValueError("frame_step must be >= 1")

    with img.open(path) as gif:
        for i, frame in enumerate(ImageSequence.Iterator(gif)):
            if not _take_frame(i, max_frames, frame_step):
                if max_frames is not None and (i // frame_step) >= max_frames:
                    break
                continue

            # Copy+convert detaches frame data from the source file handle.
            yield frame.convert("RGB").copy()


def iter_video_frames(
    path: Path,
    max_frames: int | None = None,
    frame_step: int = 1,
) -> Iterable[img.Image]:
    if frame_step < 1:
        raise ValueError("frame_step must be >= 1")

    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise OSError(f"Unable to open video: {path}")

    try:
        index = 0
        sampled = 0
        while True:
            if max_frames is not None and sampled >= max_frames:
                break

            success, frame = capture.read()
            if not success:
                break

            if index % frame_step != 0:
                index += 1
                continue

            # OpenCV reads BGR arrays; convert to RGB for Pillow.
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            yield img.fromarray(np.asarray(rgb), mode="RGB")
            sampled += 1
            index += 1
    finally:
        capture.release()