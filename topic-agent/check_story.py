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

    visuals = [scene.get("visual") for scene in scenes]
    if "guess" not in visuals:
        errors.append("story never pauses for a guess")
    if "answer" not in visuals:
        errors.append("story never shows the answer")
    if "today" not in visuals and "try" not in visuals:
        errors.append("story has no ending action that uses the idea")

    words = len(spoken.split())
    if words < 55:
        errors.append(f"story is too thin: {words} words")
    if words > 140:
        errors.append(f"story is too long: {words} words")

    idea_words = [word for word in (story.get("idea") or "").lower().replace(".", "").split() if len(word) > 3]
    if idea_words and sum(word in spoken for word in idea_words) < max(1, len(idea_words) // 2):
        errors.append("spoken story does not carry the idea")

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
