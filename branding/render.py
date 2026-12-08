"""Render original Fold wallpapers, boot mark, and short session chime."""

from pathlib import Path
import math
import struct
import wave
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def wallpaper(name, sky, bands):
    w, h = 1920, 1200
    image = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(image)

    def blend(a, b, ratio):
        return tuple(round(x + (y - x) * ratio) for x, y in zip(a, b))

    for y in range(h):
        draw.line((0, y, w, y), fill=blend(*sky, y / h))
    for i, (light, dark) in enumerate(bands):
        contour = []
        for x in range(w):
            u = x / w
            y = h * (
                0.21 + i * 0.116 + 0.27 * math.sin(u * 3.6 + i * 0.23) + 0.12 * math.cos(7.8 * u - i * 0.15)
            )
            contour.append((x, round(y)))
            for j in range(40):
                top = round(y + j * 6)
                draw.line((x, top, x, top + 6), fill=blend(light, dark, (j / 39) ** 0.65))
            draw.line((x, round(y) + 240, x, h), fill=dark)
        draw.line(contour, fill=blend(light, (222, 245, 232), 0.25), width=2)
    image.save(HERE / "wallpapers" / (name + ".png"), optimize=True)


if __name__ == "__main__":
    for folder in ("wallpapers", "sounds", "plymouth"):
        (HERE / folder).mkdir(exist_ok=True)
    wallpaper(
        "Estuary",
        [(9, 24, 32), (29, 65, 69)],
        [
            ((58, 100, 98), (14, 41, 48)),
            ((84, 141, 129), (24, 59, 60)),
            ((135, 188, 165), (37, 83, 78)),
            ((59, 119, 112), (13, 44, 54)),
            ((40, 79, 86), (9, 26, 38)),
        ],
    )
    wallpaper(
        "Daybreak",
        [(230, 225, 206), (184, 206, 195)],
        [
            ((204, 192, 159), (129, 148, 136)),
            ((192, 206, 175), (108, 150, 140)),
            ((230, 225, 188), (135, 171, 150)),
            ((158, 188, 172), (76, 127, 126)),
            ((111, 157, 149), (48, 100, 103)),
        ],
    )
    mark = Image.new("RGBA", (192, 192))
    ink = ImageDraw.Draw(mark)
    for points, color in [
        ([(16, 72), (16, 48), (36, 18), (49, 37), (39, 52), (35, 46)], "#c3efe0"),
        ([(35, 60), (50, 37), (61, 53), (80, 24), (80, 48), (60, 78), (47, 59), (43, 65)], "#72cfbc"),
    ]:
        ink.polygon([(2 * x, 2 * y) for x, y in points], fill=color)
    mark.save(HERE / "plymouth/mark.png")
    with wave.open(str(HERE / "sounds/login.wav"), "wb") as audio:
        audio.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        frames = bytearray()
        for i in range(26400):
            t = i / 24000
            envelope = min(1, t / 0.035) * math.exp(-4.5 * t) * min(1, (1.1 - t) / 0.08)
            tone = sum(math.sin(2 * math.pi * f * t) * a for f, a in [(330, 0.5), (495, 0.3), (660, 0.2)])
            frames.extend(struct.pack("<h", int(4800 * envelope * tone)))
        audio.writeframes(frames)
