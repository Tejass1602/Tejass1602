"""Frame the existing animated Sakura/Sylveon GIF in the profile console shell."""

from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets" / "sakura-banner.gif"
OUTPUT = ROOT / "assets" / "sakura-scene.gif"
SIZE = (880, 496)


def main():
    source = Image.open(SOURCE)
    frames = []
    durations = []
    for index in range(source.n_frames):
        source.seek(index)
        # Trim the source's pale blue edge band so the art finishes cleanly
        # inside the violet rails instead of reading as a spill.
        frame = source.convert("RGB").crop((0, 0, source.width, source.height - 6))
        frame = frame.resize((846, 476), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", SIZE, "#10091b")
        draw = ImageDraw.Draw(canvas)
        canvas.paste(frame, (17, 17))
        # One top edge and continuous side rails; the artwork ends just inside
        # them and the open bottom joins the whoami panel without a divider.
        draw.line((16, 16, 864, 16), fill="#c5a4ff", width=1)
        draw.line((16, 16, 16, 495), fill="#c5a4ff", width=1)
        draw.line((864, 16, 864, 495), fill="#c5a4ff", width=1)
        frames.append(canvas.quantize(colors=256, method=Image.Quantize.MEDIANCUT))
        durations.append(source.info.get("duration", 100))
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=durations,
                   loop=source.info.get("loop", 0), disposal=2, optimize=True)
    print(f"wrote {OUTPUT} ({len(frames)} frames, {SIZE[0]}x{SIZE[1]})")


if __name__ == "__main__":
    main()
