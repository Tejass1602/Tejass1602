"""Frame the existing animated Sakura/Sylveon GIF in the profile console shell."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets" / "sakura-banner.gif"
OUTPUT = ROOT / "assets" / "sakura-scene.gif"
SIZE = (880, 520)


def main():
    source = Image.open(SOURCE)
    frames = []
    durations = []
    for index in range(source.n_frames):
        source.seek(index)
        frame = source.convert("RGB").resize((772, 434), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", SIZE, "#0d0918")
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((16, 16, 863, 519), fill="#100b1c", outline="#bda7ff", width=1)
        draw.line((16, 54, 863, 54), fill="#5d496f", width=1)
        draw.ellipse((32, 29, 42, 39), fill="#ef789e")
        draw.ellipse((50, 29, 60, 39), fill="#c9a4e8")
        draw.ellipse((68, 29, 78, 39), fill="#8f82ba")
        draw.text((440, 31), "SAKURA / NIGHT SIGNAL", anchor="mm", fill="#c9b5eb", font=ImageFont.load_default())
        canvas.paste(frame, (54, 60))
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((54, 60, 825, 493), outline="#6a507e", width=1)
        if index in (0, source.n_frames // 3, 2 * source.n_frames // 3):
            draw.rectangle((833, 76, 836, 79), fill="#f28bc7")
        frames.append(canvas.quantize(colors=256, method=Image.Quantize.MEDIANCUT))
        durations.append(source.info.get("duration", 100))
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=durations,
                   loop=source.info.get("loop", 0), disposal=2, optimize=True)
    print(f"wrote {OUTPUT} ({len(frames)} frames, {SIZE[0]}x{SIZE[1]})")


if __name__ == "__main__":
    main()
