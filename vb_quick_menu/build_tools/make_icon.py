"""One-time script to generate a placeholder app icon in resources/icons/.

Usage:  python build_tools/make_icon.py
Creates app.png (256x256) and app.ico (multi-size).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def make_icon(size: int = 512) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Rounded square base
    pad = int(size * 0.06)
    d.rounded_rectangle(
        [(pad, pad), (size - pad, size - pad)],
        radius=int(size * 0.18),
        fill=(15, 18, 22, 255),
        outline=(212, 162, 76, 255),
        width=max(2, int(size * 0.015)),
    )
    # Speed-dial dots in a 3x3 grid
    dot_r = int(size * 0.055)
    step = int(size * 0.18)
    cx, cy = size // 2, size // 2
    for row in (-1, 0, 1):
        for col in (-1, 0, 1):
            x = cx + col * step
            y = cy + row * step
            color = (212, 162, 76, 255) if (row, col) == (0, 0) else (168, 156, 132, 255)
            d.ellipse((x - dot_r, y - dot_r, x + dot_r, y + dot_r), fill=color)
    # Accent triangle (play)
    tri_size = int(size * 0.11)
    d.polygon(
        [
            (cx - tri_size // 2, cy - tri_size),
            (cx - tri_size // 2, cy + tri_size),
            (cx + tri_size, cy),
        ],
        fill=(15, 18, 22, 255),
    )
    return img


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent.parent / "resources" / "icons"
    out_dir.mkdir(parents=True, exist_ok=True)

    png = make_icon(512)
    png.save(out_dir / "app.png", format="PNG")

    # Multi-size ICO
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    frames = [make_icon(max(s)).resize(s, Image.LANCZOS) for s in ico_sizes]
    frames[0].save(
        out_dir / "app.ico",
        format="ICO",
        sizes=ico_sizes,
        append_images=frames[1:],
    )
    print("Icons written to", out_dir)
