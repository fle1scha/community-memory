from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from search import IMAGE, TEXT

WIDTH, HEIGHT = 800, 480
MARGIN = 40
FONT_SIZE = 24
LINE_GAP = 6

# First path that exists wins.
FONT_PATHS = [
    "/System/Library/Fonts/Supplemental/Courier New.ttf",  # macOS
    "/System/Library/Fonts/Courier.ttc",                   # macOS
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",  # Raspberry Pi OS
]


def load_font(size: int = FONT_SIZE) -> ImageFont.FreeTypeFont:
    for path in FONT_PATHS:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise FileNotFoundError("No monospace font found. Add a path to FONT_PATHS.")


def wrap(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split(" "):
            candidate = f"{line} {word}" if line else word
            if font.getlength(candidate) <= max_width:
                line = candidate
                continue
            if line:
                lines.append(line)
            # A single word wider than the screen gets broken.
            while font.getlength(word) > max_width:
                cut = len(word)
                while font.getlength(word[:cut]) > max_width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            line = word
        lines.append(line)
    return lines


def render_text(body: str) -> Image.Image:
    font = load_font()
    ascent, descent = font.getmetrics()
    line_height = ascent + descent + LINE_GAP
    max_width = WIDTH - 2 * MARGIN
    max_lines = (HEIGHT - 2 * MARGIN) // line_height

    lines = wrap(body, font, max_width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while font.getlength(last + "...") > max_width:
            last = last[:-1]
        lines[-1] = last + "..."

    image = Image.new("1", (WIDTH, HEIGHT), 1)  # 1-bit, white
    draw = ImageDraw.Draw(image)
    for i, line in enumerate(lines):
        draw.text((MARGIN, MARGIN + i * line_height), line, font=font, fill=0)
    return image


def render_image(file_path: str) -> Image.Image:
    photo = ImageOps.exif_transpose(Image.open(file_path))
    photo = ImageOps.autocontrast(ImageOps.grayscale(photo))
    photo = ImageOps.contain(photo, (WIDTH, HEIGHT))
    photo = photo.convert("1")  # dithered down to black and white

    image = Image.new("1", (WIDTH, HEIGHT), 1)
    image.paste(photo, ((WIDTH - photo.width) // 2, (HEIGHT - photo.height) // 2))
    return image


def render(entry: dict) -> Image.Image:
    if entry["medium"] == TEXT:
        return render_text(entry["content"][0])
    if entry["medium"] == IMAGE:
        return render_image(entry["content"][0])
    raise NotImplementedError(f"No renderer for medium: {entry['medium']}")