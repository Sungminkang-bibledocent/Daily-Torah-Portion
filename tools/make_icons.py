#!/usr/bin/env python3
"""매일 토라포션 아이콘 생성기

순백색(#FFFFFF) 바탕 가운데 검정색(#000000) 히브리어 알레프 א 한 글자만 배치한
미니멀 아이콘을 만든다. FreeType 폴백 등으로 글자가 두부(□)로 깨지지 않도록
글리프 잉크 영역(bbox)을 직접 잘라서 배치한다.

사용법:
    python3 tools/make_icons.py
필요: Python 3 + Pillow, FreeSerifBold(또는 FreeSansBold) 폰트
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ALEF = "\u05D0"  # 히브리어 알레프 א
BG = (255, 255, 255)
FG = (0, 0, 0)

HEBREW_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSerif.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    "/usr/share/fonts/opentype/unifont/unifont.otf",
]
KOREAN_FONT_CANDIDATES = [
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansKR-Regular.otf",
]


def pick_font(candidates):
    for path in candidates:
        if Path(path).exists():
            return path
    raise FileNotFoundError("사용할 수 있는 폰트를 찾지 못했습니다: " + ", ".join(candidates))


def alef_mask(target_height: int, font_path: str) -> Image.Image:
    """알레프 글리프의 잉크 영역만 잘라 target_height 높이로 리샘플한 L 마스크."""
    # 넉넉한 해상도에서 렌더링한 뒤 잉크 영역(bbox)을 잘라낸다.
    base = 800
    font = ImageFont.truetype(font_path, 600)
    canvas = Image.new("L", (base, base), 0)
    ImageDraw.Draw(canvas).text((base // 2, base // 2), ALEF, font=font, fill=255, anchor="mm")
    bbox = canvas.getbbox()
    if bbox is None:  # 글리프가 없으면 두부/공백이 된다 -> 실패로 처리
        raise RuntimeError(f"폰트에서 알레프 글리프를 렌더링하지 못했습니다: {font_path}")
    glyph = canvas.crop(bbox)
    scale = target_height / glyph.height
    size = (max(1, round(glyph.width * scale)), target_height)
    return glyph.resize(size, Image.LANCZOS)


def make_icon(size: int, glyph_ratio: float, font_path: str, *, opaque_rgba: bool = False) -> Image.Image:
    """흰 바탕 + 가운데 검정 알레프 아이콘 (size x size)."""
    mask = alef_mask(round(size * glyph_ratio), font_path)
    canvas_mask = Image.new("L", (size, size), 0)
    canvas_mask.paste(mask, ((size - mask.width) // 2, (size - mask.height) // 2))
    icon = Image.new("RGB", (size, size), BG)
    icon.paste(FG, mask=canvas_mask)
    if opaque_rgba:
        return icon.convert("RGBA")
    return icon


def make_feature_graphic(font_path: str, korean_font: str) -> Image.Image:
    """Google Play 피처 그래픽 1024x500 (흰 바탕 + 알레프 + 앱 이름)."""
    w, h = 1024, 500
    img = Image.new("RGB", (w, h), BG)
    glyph = alef_mask(300, font_path)
    img.paste(FG, (150 - glyph.width // 2, (h - glyph.height) // 2), mask=glyph)

    draw = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(korean_font, 86)
    sub_font = ImageFont.truetype(korean_font, 34)
    x = 330
    draw.text((x, 170), "매일 토라포션", font=title_font, fill=FG)
    draw.text((x, 292), "유대력과 주간 토라포션을 한눈에", font=sub_font, fill=(70, 74, 80))
    return img


def make_android_legacy(size: int, glyph_ratio: float, font_path: str, *, round_shape: bool) -> Image.Image:
    """Android 레거시 런처 아이콘(둥근 모서리 또는 원형, 바깥은 투명)."""
    scale = 4  # 가장자리 계단 현상을 줄이려고 4배로 그린 뒤 줄인다
    big = size * scale
    shape = Image.new("L", (big, big), 0)
    sd = ImageDraw.Draw(shape)
    if round_shape:
        sd.ellipse((0, 0, big - 1, big - 1), fill=255)
    else:
        sd.rounded_rectangle((0, 0, big - 1, big - 1), radius=int(big * 0.16), fill=255)
    mask = shape.resize((size, size), Image.LANCZOS)
    icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    icon.paste(Image.new("RGBA", (size, size), BG + (255,)), mask=mask)
    glyph = alef_mask(round(size * glyph_ratio), font_path)
    glyph_canvas = Image.new("L", (size, size), 0)
    glyph_canvas.paste(glyph, ((size - glyph.width) // 2, (size - glyph.height) // 2))
    # 아이콘 모양 밖으로 글리프가 삐져나가지 않도록 교집합
    from PIL import ImageChops

    glyph_canvas = ImageChops.multiply(glyph_canvas, mask)
    icon.paste(Image.new("RGBA", (size, size), FG + (255,)), mask=glyph_canvas)
    return icon


def make_android_foreground(size: int, glyph_ratio: float, font_path: str) -> Image.Image:
    """Android 적응형 아이콘 전경(108dp 캔버스, 배경 투명, 안전 영역 안에 알레프)."""
    icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    glyph = alef_mask(round(size * glyph_ratio), font_path)
    glyph_canvas = Image.new("L", (size, size), 0)
    glyph_canvas.paste(glyph, ((size - glyph.width) // 2, (size - glyph.height) // 2))
    icon.paste(Image.new("RGBA", (size, size), FG + (255,)), mask=glyph_canvas)
    return icon


def main() -> None:
    hebrew_font = pick_font(HEBREW_FONT_CANDIDATES)
    korean_font = pick_font(KOREAN_FONT_CANDIDATES)
    print("히브리어 폰트:", hebrew_font)
    print("한국어 폰트:", korean_font)

    icons_dir = ROOT / "www" / "icons"
    assets_dir = ROOT / "store-assets"
    icons_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    # 일반 아이콘: 알레프가 아이콘 높이의 56% 정도로 크게
    make_icon(192, 0.56, hebrew_font, opaque_rgba=True).save(icons_dir / "icon-192.png", optimize=True)
    make_icon(512, 0.56, hebrew_font, opaque_rgba=True).save(icons_dir / "icon-512.png", optimize=True)
    # iOS apple-touch-icon: 알파 없이 꽉 찬 흰 바탕 (iOS가 둥근 마스크를 씌운다)
    make_icon(180, 0.56, hebrew_font).save(icons_dir / "apple-touch-icon.png", optimize=True)
    # maskable: 안전 영역(가운데 원형 80%)을 넘지 않도록 알레프를 40%로
    make_icon(512, 0.40, hebrew_font, opaque_rgba=True).save(icons_dir / "icon-maskable-512.png", optimize=True)
    # Google Play 스토어 아이콘: 512x512, 32비트 PNG(알파 채널 포함)
    make_icon(512, 0.56, hebrew_font, opaque_rgba=True).save(assets_dir / "play-store-icon-512.png", optimize=True)
    # Apple App Store 아이콘: 1024x1024, 알파 없음 (Xcode AppIcon 자리에 교체)
    make_icon(1024, 0.56, hebrew_font).save(assets_dir / "app-store-icon-1024.png", optimize=True)
    # Google Play 피처 그래픽 1024x500
    make_feature_graphic(hebrew_font, korean_font).save(assets_dir / "feature-graphic-1024x500.png", optimize=True)

    # Android 런처 아이콘 (Capacitor android 템플릿의 res/mipmap-* 구조 그대로)
    # 레거시 ic_launcher(48dp)·ic_launcher_round(48dp)·적응형 전경(108dp)
    densities = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
    android_res = assets_dir / "android-res"
    for density, factor in densities.items():
        folder = android_res / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        legacy_px = round(48 * factor)
        make_android_legacy(legacy_px, 0.56, hebrew_font, round_shape=False).save(folder / "ic_launcher.png", optimize=True)
        make_android_legacy(legacy_px, 0.46, hebrew_font, round_shape=True).save(folder / "ic_launcher_round.png", optimize=True)
        fg_px = round(108 * factor)
        make_android_foreground(fg_px, 0.40, hebrew_font).save(folder / "ic_launcher_foreground.png", optimize=True)

    for p in [
        icons_dir / "icon-192.png",
        icons_dir / "icon-512.png",
        icons_dir / "icon-maskable-512.png",
        icons_dir / "apple-touch-icon.png",
        assets_dir / "play-store-icon-512.png",
        assets_dir / "app-store-icon-1024.png",
        assets_dir / "feature-graphic-1024x500.png",
        *sorted(android_res.glob("mipmap-*/*.png")),
    ]:
        with Image.open(p) as im:
            print(f"{p.relative_to(ROOT)}  {im.size[0]}x{im.size[1]}  {im.mode}  {p.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
