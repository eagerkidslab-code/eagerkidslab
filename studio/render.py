#!/usr/bin/env python3
"""Render one Eager Kids Lab story into a vertical video."""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1080, 1920
VOICE = "en-US-JennyNeural"
NAVY = (18, 58, 107)
CREAM = (255, 248, 236)
CARD_KINDS = {"note", "sun", "choice", "answer", "action"}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(ROOT / "studio" / "fonts" / name), size)


def wrap(draw: ImageDraw.ImageDraw, text: str, face: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def load_character(name: str) -> Image.Image:
    path = ROOT / "studio" / "assets" / f"{name}.png"
    if not path.exists():
        raise SystemExit(f"missing character art: {path}")
    return Image.open(path).convert("RGBA")


def paste_character(canvas: Image.Image, sprite: Image.Image, cx: int, feet_y: int, height: int) -> None:
    scale = height / sprite.height
    size = (max(1, int(sprite.width * scale)), max(1, int(sprite.height * scale)))
    art = sprite.resize(size, Image.Resampling.LANCZOS)
    art = art.filter(ImageFilter.UnsharpMask(radius=1.4, percent=90, threshold=2))
    x = cx - art.width // 2
    y = feet_y - art.height
    shadow = Image.new("RGBA", (art.width, 36), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((18, 8, art.width - 18, 30), fill=(18, 58, 107, 38))
    canvas.alpha_composite(shadow, (x, feet_y - 22))
    canvas.alpha_composite(art, (x, y))


def draw_centered_lines(draw: ImageDraw.ImageDraw, lines: list[str], y: int, face: ImageFont.FreeTypeFont, fill, gap: int, x: int = 540) -> None:
    for line in lines:
        draw.text((x, y), line, font=face, fill=fill, anchor="mm")
        y += gap


def draw_card(draw: ImageDraw.ImageDraw, card: dict) -> None:
    kind = card.get("kind")
    if kind == "choice":
        draw.rounded_rectangle((90, 640, 500, 1040), radius=36, fill="white")
        draw.rounded_rectangle((580, 640, 990, 1040), radius=36, fill="white")
        left = font("Fredoka.ttf", 56)
        right = font("Fredoka.ttf", 56)
        draw_centered_lines(draw, wrap(draw, card.get("left", ""), left, 340), 800, left, NAVY, 64, 295)
        draw_centered_lines(draw, wrap(draw, card.get("right", ""), right, 340), 800, right, NAVY, 64, 785)
        draw.ellipse((500, 800, 580, 880), fill=(227, 148, 18))
        draw.text((540, 840), "or", font=font("Fredoka.ttf", 36), fill="white", anchor="mm")
        prompt = card.get("prompt") or "Which one?"
        draw.text((540, 1088), prompt, font=font("Nunito.ttf", 44), fill=(42, 82, 136), anchor="mm")
        return

    draw.rounded_rectangle((160, 640, 920, 1100), radius=44, fill="white")
    if kind == "sun":
        draw.ellipse((400, 700, 680, 980), fill=(245, 185, 66))
        draw.text((540, 840), card.get("label", "Morning"), font=font("Fredoka.ttf", 64), fill="white", anchor="mm")
        return
    if kind == "answer":
        big = card.get("big", "")
        draw.text((540, 800), big, font=font("Fredoka.ttf", 160 if len(big) < 4 else 84), fill=(227, 148, 18), anchor="mm")
        label = card.get("label", "")
        draw_centered_lines(draw, wrap(draw, label, font("Fredoka.ttf", 58), 680), 980, font("Fredoka.ttf", 58), NAVY, 68)
        return

    title = card.get("title") or card.get("label") or ""
    title_font = font("Fredoka.ttf", 72)
    lines = wrap(draw, title, title_font, 680)
    start = 820 if not card.get("subtitle") else 780
    draw_centered_lines(draw, lines, start, title_font, NAVY, 82)
    if card.get("strike"):
        draw.line((300, 860, 780, 980), fill=(255, 122, 89), width=14)
    subtitle = card.get("subtitle")
    if subtitle:
        draw.text((540, 1000), subtitle, font=font("Fredoka.ttf", 52), fill=NAVY, anchor="mm")


def draw_scene(story: dict, scene: dict, path: Path, fizz: Image.Image, dot: Image.Image) -> None:
    image = Image.new("RGBA", (WIDTH, HEIGHT), CREAM + (255,))
    draw = ImageDraw.Draw(image)
    draw.ellipse((-180, -220, 520, 420), fill=(255, 232, 186))
    draw.ellipse((700, 1480, 1280, 2060), fill=(214, 236, 248))

    category = story.get("category", "Eager Kids Lab")
    badge = font("Nunito.ttf", 42)
    badge_w = draw.textlength(category, font=badge)
    draw.rounded_rectangle((540 - badge_w / 2 - 28, 90, 540 + badge_w / 2 + 28, 168), radius=36, fill=NAVY)
    draw.text((540, 128), category, font=badge, fill="white", anchor="mm")

    title_font = font("Fredoka.ttf", 68)
    y = 230
    for line in wrap(draw, story["title"], title_font, 900):
        draw.text((540, y), line, font=title_font, fill=NAVY, anchor="mm")
        y += 80

    draw_card(draw, scene["card"])

    speaker = scene.get("speaker", "")
    fizz_h = 390 if speaker in {"Fizz", "Both"} else 350
    dot_h = 360 if speaker in {"Dot", "Both"} else 320
    paste_character(image, fizz, 300, 1558, fizz_h)
    paste_character(image, dot, 790, 1558, dot_h)

    draw = ImageDraw.Draw(image)
    if speaker == "Fizz":
        draw.text((300, 1608), speaker, font=font("Fredoka.ttf", 40), fill=NAVY, anchor="mm")
    elif speaker == "Dot":
        draw.text((790, 1608), speaker, font=font("Fredoka.ttf", 40), fill=NAVY, anchor="mm")
    elif speaker:
        draw.text((540, 1608), speaker, font=font("Fredoka.ttf", 40), fill=NAVY, anchor="mm")

    caption_font = font("Nunito.ttf", 46)
    caption_lines = wrap(draw, scene["caption"], caption_font, 900)
    box_top = 1650
    draw.rounded_rectangle((70, box_top, 1010, box_top + 56 + 58 * len(caption_lines)), radius=32, fill=NAVY)
    text_y = box_top + 46
    for line in caption_lines:
        draw.text((540, text_y), line, font=caption_font, fill="white", anchor="mm")
        text_y += 56

    image.convert("RGB").save(path)


async def speak(text: str, path: Path) -> None:
    communicate = edge_tts.Communicate(text, VOICE, rate="-8%")
    await communicate.save(str(path))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: render.py stories/YYYY-MM-DD/story.json")

    story_path = Path(sys.argv[1])
    story = json.loads(story_path.read_text())
    work = story_path.parent / "render"
    work.mkdir(exist_ok=True)
    fizz = load_character("fizz")
    dot = load_character("dot")

    clips = []
    for index, scene in enumerate(story["scenes"], start=1):
        if scene.get("card", {}).get("kind") not in CARD_KINDS:
            raise SystemExit(f"scene {index} needs a card the studio can draw")
        frame = work / f"scene-{index:02d}.png"
        audio = work / f"scene-{index:02d}.mp3"
        clip = work / f"scene-{index:02d}.mp4"
        draw_scene(story, scene, frame, fizz, dot)
        asyncio.run(speak(scene["line"], audio))
        spoken = work / f"scene-{index:02d}.wav"
        pad = 2.2 if scene["card"]["kind"] == "choice" else 0.45
        subprocess.check_call(
            ["ffmpeg", "-y", "-i", str(audio), "-af", f"apad=pad_dur={pad}", str(spoken)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.check_call(
            [
                "ffmpeg", "-y", "-loop", "1", "-i", str(frame), "-i", str(spoken),
                "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-shortest",
                str(clip),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        clips.append(clip)

    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{clip.resolve()}'\n" for clip in clips))
    output = story_path.parent / "video.mp4"
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            str(output),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(output)


if __name__ == "__main__":
    main()
