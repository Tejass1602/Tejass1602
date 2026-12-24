"""Frame the existing animated Sakura/Sylveon GIF in the profile console shell."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets" / "sakura-banner.gif"
OUTPUT = ROOT / "assets" / "sakura-scene.gif"
SIZE = (880, 532)


def main():
    source = Image.open(SOURCE)
    frames = []
    durations = []
    for index in range(source.n_frames):
        source.seek(index)
        frame = source.convert("RGB").resize((846, 476), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", SIZE, "#10091b")
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((16, 16, 863, 531), fill="#160d23", outline="#c5a4ff", width=1)
        draw.line((16, 54, 863, 54), fill="#5d496f", width=1)
        draw.ellipse((32, 29, 42, 39), fill="#ef789e")
        draw.ellipse((50, 29, 60, 39), fill="#c9a4e8")
        draw.ellipse((68, 29, 78, 39), fill="#8f82ba")
        canvas.paste(frame, (17, 55))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((17, 55, 862, 530), outline="#805b98", width=1)
        frames.append(canvas.quantize(colors=256, method=Image.Quantize.MEDIANCUT))
        durations.append(source.info.get("duration", 100))
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=durations,
                   loop=source.info.get("loop", 0), disposal=2, optimize=True)
    print(f"wrote {OUTPUT} ({len(frames)} frames, {SIZE[0]}x{SIZE[1]})")


if __name__ == "__main__":
    main()
