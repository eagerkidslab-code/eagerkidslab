#!/usr/bin/env python3
"""Render one Eager Kids Lab story into a vertical video."""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 1080, 1920
VOICE = "en-US-JennyNeural"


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
    return lines


def draw_fizz(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    s = scale
    draw.ellipse((x + 70 * s, y + 250 * s, x + 250 * s, y + 310 * s), fill=(210, 232, 220))
    draw.polygon(
        [(x + 78 * s, y + 92 * s), (x + 168 * s, y + 28 * s), (x + 250 * s, y + 92 * s), (x + 292 * s, y + 250 * s), (x + 28 * s, y + 250 * s)],
        fill=(245, 185, 66),
    )
    draw.rounded_rectangle((x + 118 * s, y + 8 * s, x + 210 * s, y + 48 * s), radius=12, fill=(227, 148, 18))
    draw.ellipse((x + 108 * s, y + 118 * s, x + 148 * s, y + 158 * s), fill="white")
    draw.ellipse((x + 178 * s, y + 118 * s, x + 218 * s, y + 158 * s), fill="white")
    draw.ellipse((x + 120 * s, y + 130 * s, x + 140 * s, y + 150 * s), fill=(28, 45, 74))
    draw.ellipse((x + 190 * s, y + 130 * s, x + 210 * s, y + 150 * s), fill=(28, 45, 74))
    draw.arc((x + 128 * s, y + 158 * s, x + 200 * s, y + 210 * s), 20, 160, fill=(28, 45, 74), width=6)
    draw.line((x + 40 * s, y + 150 * s, x + 8 * s, y + 188 * s), fill=(18, 58, 107), width=10)
    draw.line((x + 280 * s, y + 150 * s, x + 318 * s, y + 120 * s), fill=(18, 58, 107), width=10)
    draw.line((x + 120 * s, y + 250 * s, x + 108 * s, y + 292 * s), fill=(18, 58, 107), width=10)
    draw.line((x + 200 * s, y + 250 * s, x + 214 * s, y + 292 * s), fill=(18, 58, 107), width=10)


def draw_dot(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    s = scale
    draw.ellipse((x + 40 * s, y + 250 * s, x + 200 * s, y + 300 * s), fill=(210, 232, 220))
    draw.ellipse((x + 28 * s, y + 78 * s, x + 212 * s, y + 262 * s), fill=(78, 179, 240))
    draw.polygon([(x + 120 * s, y + 8 * s), (x + 196 * s, y + 128 * s), (x + 44 * s, y + 128 * s)], fill=(78, 179, 240))
    draw.ellipse((x + 78 * s, y + 118 * s, x + 112 * s, y + 152 * s), fill="white")
    draw.ellipse((x + 132 * s, y + 118 * s, x + 166 * s, y + 152 * s), fill="white")
    draw.ellipse((x + 88 * s, y + 128 * s, x + 104 * s, y + 144 * s), fill=(28, 45, 74))
    draw.ellipse((x + 142 * s, y + 128 * s, x + 158 * s, y + 144 * s), fill=(28, 45, 74))
    draw.arc((x + 96 * s, y + 150 * s, x + 150 * s, y + 190 * s), 20, 160, fill=(28, 45, 74), width=5)
    draw.line((x + 48 * s, y + 160 * s, x + 16 * s, y + 198 * s), fill=(18, 58, 107), width=8)
    draw.line((x + 196 * s, y + 160 * s, x + 228 * s, y + 198 * s), fill=(18, 58, 107), width=8)
    draw.line((x + 96 * s, y + 248 * s, x + 88 * s, y + 286 * s), fill=(18, 58, 107), width=8)
    draw.line((x + 146 * s, y + 248 * s, x + 156 * s, y + 286 * s), fill=(18, 58, 107), width=8)


def draw_scene(story: dict, scene: dict, path: Path) -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT), (255, 248, 236))
    draw = ImageDraw.Draw(image)
    draw.ellipse((-180, -220, 520, 420), fill=(255, 232, 186))
    draw.ellipse((700, 1480, 1280, 2060), fill=(214, 236, 248))

    category = story.get("category", "Eager Kids Lab")
    badge = font("Nunito.ttf", 42)
    badge_w = draw.textlength(category, font=badge)
    draw.rounded_rectangle((540 - badge_w / 2 - 28, 90, 540 + badge_w / 2 + 28, 168), radius=36, fill=(18, 58, 107))
    draw.text((540, 128), category, font=badge, fill="white", anchor="mm")

    title_font = font("Fredoka.ttf", 72)
    y = 230
    for line in wrap(draw, story["title"], title_font, 900):
        draw.text((540, y), line, font=title_font, fill=(18, 58, 107), anchor="mm")
        y += 86

    visual = scene["visual"]
    if visual == "yesterday":
        draw.rounded_rectangle((190, 620, 890, 1080), radius=40, fill="white")
        draw.text((540, 760), "Yesterday", font=font("Fredoka.ttf", 78), fill=(91, 107, 130), anchor="mm")
        draw.line((300, 860, 780, 980), fill=(255, 122, 89), width=14)
        draw.text((540, 1020), "done", font=font("Fredoka.ttf", 56), fill=(18, 58, 107), anchor="mm")
    elif visual == "morning":
        draw.ellipse((390, 640, 690, 940), fill=(245, 185, 66))
        draw.text((540, 1020), "Morning", font=font("Fredoka.ttf", 72), fill=(18, 58, 107), anchor="mm")
    elif visual == "guess":
        draw.rounded_rectangle((90, 640, 500, 1040), radius=36, fill="white")
        draw.rounded_rectangle((580, 640, 990, 1040), radius=36, fill="white")
        draw.text((295, 800), "One day", font=font("Fredoka.ttf", 64), fill=(18, 58, 107), anchor="mm")
        draw.text((785, 800), "All days", font=font("Fredoka.ttf", 64), fill=(18, 58, 107), anchor="mm")
        draw.text((540, 1120), "What do you think?", font=font("Nunito.ttf", 48), fill=(42, 82, 136), anchor="mm")
    elif visual == "answer":
        draw.rounded_rectangle((240, 640, 840, 1100), radius=48, fill="white")
        draw.text((540, 800), "1", font=font("Fredoka.ttf", 180), fill=(227, 148, 18), anchor="mm")
        draw.text((540, 1000), "First day", font=font("Fredoka.ttf", 64), fill=(18, 58, 107), anchor="mm")
    elif visual == "today":
        draw.rounded_rectangle((180, 680, 900, 1080), radius=40, fill="white")
        draw.text((540, 880), "Look around", font=font("Fredoka.ttf", 72), fill=(18, 58, 107), anchor="mm")
    else:
        draw.rounded_rectangle((180, 680, 900, 1080), radius=40, fill="white")
        draw.text((540, 880), "Next day", font=font("Fredoka.ttf", 72), fill=(18, 58, 107), anchor="mm")

    draw_fizz(draw, 120, 1180, 1.15)
    draw_dot(draw, 680, 1220, 1.2)

    speaker = scene.get("speaker", "")
    if speaker:
        draw.text((540, 1628), speaker, font=font("Fredoka.ttf", 40), fill=(18, 58, 107), anchor="mm")

    caption_font = font("Nunito.ttf", 46)
    caption_lines = wrap(draw, scene["caption"], caption_font, 900)
    box_top = 1668
    draw.rounded_rectangle((70, box_top, 1010, box_top + 70 + 58 * len(caption_lines)), radius=32, fill=(18, 58, 107))
    text_y = box_top + 48
    for line in caption_lines:
        draw.text((540, text_y), line, font=caption_font, fill="white", anchor="mm")
        text_y += 56

    image.save(path)


async def speak(text: str, path: Path) -> None:
    communicate = edge_tts.Communicate(text, VOICE, rate="-8%")
    await communicate.save(str(path))


def duration(path: Path) -> float:
    result = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    )
    return float(result.strip())


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: render.py stories/YYYY-MM-DD/story.json")

    story_path = Path(sys.argv[1])
    story = json.loads(story_path.read_text())
    work = story_path.parent / "render"
    work.mkdir(exist_ok=True)

    clips = []
    for index, scene in enumerate(story["scenes"], start=1):
        frame = work / f"scene-{index:02d}.png"
        audio = work / f"scene-{index:02d}.mp3"
        clip = work / f"scene-{index:02d}.mp4"
        draw_scene(story, scene, frame)
        asyncio.run(speak(scene["line"], audio))
        spoken = work / f"scene-{index:02d}.wav"
        pad = 2.2 if scene["visual"] == "guess" else 0.45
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
