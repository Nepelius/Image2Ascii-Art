import cv2
import numpy as np
import PIL.Image as img


def resize(image, factor=0.5, max_width=None):
    old_w, old_h = image.size

    # stretch the image a bit to keep aspect ratio
    #old_w += old_w * 2

    if max_width:
        new_w = min(old_w, max_width)
        aspect_ratio = new_w / old_w
        new_h = round(old_h * aspect_ratio)
    else:
        new_w = old_w * factor
        new_h = old_h * factor

    return image.resize((int(new_w), int(new_h)))


def apply_augmentations(
    image,
    invert=False,
    equalize_hist=False,
    edge_enhance=0.0,
):
    gray = np.array(image.convert("L"), dtype=np.uint8)

    if equalize_hist:
        gray = cv2.equalizeHist(gray)

    if edge_enhance > 0:
        edges = cv2.Laplacian(gray, cv2.CV_16S, ksize=3)
        abs_edges = cv2.convertScaleAbs(edges)
        gray = cv2.addWeighted(gray, 1.0, abs_edges, edge_enhance, 0)

    if invert:
        gray = 255 - gray

    return img.fromarray(gray)