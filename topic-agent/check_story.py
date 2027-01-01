#!/usr/bin/env python3
"""Check that a story is ready to render."""

import json
import sys
from pathlib import Path

BANNED = [
    "hello friends",
    "let's learn together",
    "look this",
    "hmm, what do you think",
    "say it with me",
    "great job, friends",
]
CARD_KINDS = {"note", "sun", "choice", "answer", "action"}
SPEAKERS = {"Fizz", "Dot", "Both"}


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: check_story.py stories/YYYY-MM-DD/story.json")
        return 2

    path = Path(sys.argv[1])
    story = json.loads(path.read_text())
    errors = []

    for key in ("date", "title", "youtube_title", "idea", "parent_follow_up", "scenes"):
        if not story.get(key):
            errors.append(f"missing {key}")

    scenes = story.get("scenes") or []
    if len(scenes) < 6:
        errors.append("story needs at least 6 scenes")

    spoken = " ".join(scene.get("line", "") for scene in scenes).lower()
    for phrase in BANNED:
        if phrase in spoken:
            errors.append(f"banned phrase: {phrase}")

    kinds = []
    for index, scene in enumerate(scenes, start=1):
        if scene.get("speaker") not in SPEAKERS:
            errors.append(f"scene {index} speaker must be Fizz, Dot, or Both")
        if not scene.get("line") or not scene.get("caption"):
            errors.append(f"scene {index} needs a spoken line and a caption")
        card = scene.get("card") or {}
        kind = card.get("kind")
        kinds.append(kind)
        if kind not in CARD_KINDS:
            errors.append(f"scene {index} card kind must be one of {', '.join(sorted(CARD_KINDS))}")
        if kind == "choice" and not (card.get("left") and card.get("right")):
            errors.append(f"scene {index} choice card needs two choices")
        if kind == "answer" and not (card.get("big") and card.get("label")):
            errors.append(f"scene {index} answer card needs the answer and a short label")
        if kind in {"note", "action", "sun"} and not (card.get("title") or card.get("label")):
            errors.append(f"scene {index} card needs a title or label")

    if "choice" not in kinds:
        errors.append("story never pauses for a guess")
    if "answer" not in kinds:
        errors.append("story never shows the answer")
    if "action" not in kinds:
        errors.append("story has no ending action that uses the idea")

    words = len(spoken.split())
    if words < 55:
        errors.append(f"story is too thin: {words} words")
    if words > 140:
        errors.append(f"story is too long: {words} words")

    idea = (story.get("idea") or "").strip()
    if idea and idea.lower().rstrip(".") not in spoken:
        errors.append("the spoken story never says the idea")

    meaning = path.parent / "MEANING.md"
    if not meaning.exists():
        errors.append("missing MEANING.md")
    else:
        text = meaning.read_text().lower()
        for number in range(1, 7):
            if f"{number}." not in meaning.read_text():
                errors.append(f"MEANING.md is missing question {number}")
        if "no" == text.strip():
            errors.append("MEANING.md does not answer the check")

    if errors:
        print(f"{path}: not ready")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"{path}: ready ({words} spoken words)")
    print(f"idea: {story['idea']}")
    print(f"parent follow-up: {story['parent_follow_up']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
