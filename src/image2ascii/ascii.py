from image2ascii.transform import resize, apply_augmentations


def generate_ascii(image, ascii_chars):
    if not ascii_chars:
        raise ValueError("ASCII sequence must not be empty.")

    pixels = image.getdata()
    max_index = len(ascii_chars) - 1

    return "".join(ascii_chars[pixel * max_index // 255] for pixel in pixels)


def build_ascii_image(
    image,
    ascii_chars,
    resize_factor=None,
    max_width=None,
    invert=False,
    equalize_hist=False,
    edge_enhance=0.0,
    debug=False,
):
    image = resize(image, resize_factor, max_width)
    if debug:
        image.save("images/resized.png")

    image = apply_augmentations(
        image,
        invert=invert,
        equalize_hist=equalize_hist,
        edge_enhance=edge_enhance,
    )
    # convert to grayscale
    image = image.convert("L")

    if debug:
        image.save("images/augmented.png")

    ascii_str = generate_ascii(image, ascii_chars)

    ascii_img = ""
    for i in range(0, len(ascii_str), image.width):
        ascii_img += ascii_str[i:i + image.width] + "\n"

    return ascii_img