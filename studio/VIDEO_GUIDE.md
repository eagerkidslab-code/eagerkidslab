# Video guide

1. Read [topic-agent/AGENT.md](../topic-agent/AGENT.md) and write `stories/YYYY-MM-DD/story.json`.
2. Check the story:

```bash
python3 topic-agent/check_story.py stories/YYYY-MM-DD/story.json
```

3. Render the video:

```bash
python3 studio/render.py stories/YYYY-MM-DD/story.json
```

The video is written to `stories/YYYY-MM-DD/video.mp4`.

The story has to pass the check before it is rendered. The check rejects the old repeated lines and requires a guess, an answer, and an ending action.
