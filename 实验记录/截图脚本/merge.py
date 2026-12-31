"""把同一实验的多张终端截图纵向合并成模板要求的 Sxx.png（仅用于实验记录截图）。"""
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent.parent / "截图"
PARTS = BASE / "分图"
GROUPS = {
    "S00": ["S00a", "S00b"],
    "S01": ["S01a", "S01b"],
    "S02": ["S02"],
    "S04": ["S04"],
    "S05": ["S05a", "S05b"],
    "S06": ["S06"],
    "S07": ["S07a", "S07b"],
    "S08": ["S08"],
    "S10": ["S10a", "S10b", "S10c"],
    "S11": ["S11"],
}


def trim_blank_bottom(img: Image.Image) -> Image.Image:
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    bg = px[w // 2, h - 5]
    last = 70
    for y in range(h - 1, 70, -1):
        for x in range(20, w - 20, 2):
            r, g, b = px[x, y]
            if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 30:
                last = y
                break
        else:
            continue
        break
    return rgb.crop((0, 0, w, min(h, last + 14)))


def main():
    for target, names in GROUPS.items():
        imgs = [trim_blank_bottom(Image.open(PARTS / f"{n}.png")) for n in names]
        width = max(i.width for i in imgs)
        height = sum(i.height for i in imgs) + 6 * (len(imgs) - 1)
        canvas = Image.new("RGB", (width, height), (30, 30, 30))
        y = 0
        for im in imgs:
            canvas.paste(im, (0, y))
            y += im.height + 6
        canvas.save(BASE / f"{target}.png")
        print(target, canvas.size)


if __name__ == "__main__":
    main()
