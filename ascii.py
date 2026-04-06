from ctypes import resize
import PIL.Image as img

def resize_(image, percent = 0.5):
    old_w, old_h = image.size
    #new_height = new_width * old_h / old_w
    new_w = old_w * (percent + 0.3)
    new_h = old_h * percent
    return image.resize((int(new_w), int(new_h)))

def to_greyscale(image):
    return image.convert("L")

def generate_ascii(image, ascii_chars):
    pixels = image.getdata()
    ascii_str = ""
    for pixel in pixels:
        ascii_str += ascii_chars[pixel//25] # 25
    return ascii_str

if __name__ == "__main__":
    #ASCII_CHARS = ["░", "▒", "▓", "█"]
    ASCII_CHARS = ["@", "#", "$", "%", "?", "*", "+", ";", ":", ",", "."]

    path = "C:\\Users\\nepel\\Selbststudium\\ascii_art_gen\\snow-leopard-cub.png"
    resize_factor = 0.5
    try:
        image = img.open(path)
    except:
        print(path, "Unable to find image ")
    
    # resize image
    image = resize_(image)
    # greyscale
    image = to_greyscale(image)
    # get ascii string
    ascii_str = generate_ascii(image, ASCII_CHARS)

    ascii_img = ""
    for i in range(0, len(ascii_str), image.width):
        ascii_img += ascii_str[i:i+image.width] + "\n"
    print(ascii_img)

    with open("out.txt", "w") as f:
        f.write(ascii_img)