import os
from PIL import Image, ImageDraw

TRANS_KEY = (255, 0, 255)


def generate_sabaody_sea_128():
    """Sabaody Archipelago sea view helper (128x64)."""
    pal = [
        TRANS_KEY,
        (248, 248, 248),
        (184, 240, 248),
        (112, 200, 232),
        (200, 232, 128),
        (144, 200, 96),
        (88, 152, 80),
        (56, 112, 64),
        (104, 168, 88),
        (40, 80, 56),
        (192, 144, 88),
        (120, 72, 48),
        (248, 208, 72),
        (168, 104, 200),
        (64, 136, 200),
        (32, 24, 48),
    ]
    img = Image.new("RGB", (128, 64), TRANS_KEY)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 57, 125, 62], fill=pal[3])
    d.line([(6, 57), (120, 57)], fill=pal[1], width=2)
    return img, pal


def main():
    os.makedirs("src", exist_ok=True)
    os.makedirs("tools", exist_ok=True)


if __name__ == "__main__":
    main()
