# Topic agent

This agent picks one topic and writes one Eager Kids Lab story for ages 3 to 4. A grown-up watches with the child.

Use this file for every new video. Do not reuse an old script, and do not remake a published video unless someone asks for that.

The studio already knows how to draw Fizz and Dot. Do not invent new characters, and do not ask the renderer to draw a flask or a water drop from shapes. The channel characters are `studio/assets/fizz.png` and `studio/assets/dot.png`, cut from the published video art.

## Job

1. Choose one topic a young child can see or try. Prefer something that belongs to today when the day itself gives a real question.
2. Write the story as `stories/YYYY-MM-DD/story.json`.
3. Write `stories/YYYY-MM-DD/MEANING.md` and answer all six questions below. If any answer is no, rewrite the story before checking it.
4. Run `python3 topic-agent/check_story.py stories/YYYY-MM-DD/story.json`.
5. Fix every failed check. Then run `python3 studio/render.py stories/YYYY-MM-DD/story.json`.
6. Look at the opening, guess, answer, and ending frames. Fizz and Dot must be the channel characters. The card text must match the spoken line. If either is wrong, fix the story or the studio and render again.

## What a good story does

- Opens on the puzzle. Fizz and Dot are already inside it.
- Gives one of them a want or a real mix-up.
- Asks one question with two choices a child might actually confuse.
- Pauses so the child can guess.
- Shows the answer, then says one true reason in short words.
- Says the idea in a sentence the child can repeat.
- Ends with one action that uses the idea.
- Asks for a grown-up when the action needs water, night, streets, or tools.
- Uses correct, simple English.
- Stays warm and unhurried.
- Changes the card for each beat. A new day needs its own pictures, not yesterday's cards.

## What to leave out

These lines made the older videos feel the same, and they do not teach the idea:

- “Hello friends. Let’s learn together.”
- “Look this.”
- “Hmm, what do you think?” as the only pause, used the same way every day.
- “Say it with me.”
- “Great job, friends. Bye-bye.”
- A fact with no reason, such as “Ice is cold” after a floating question.
- An ending action that does not use the idea, such as reaching up after a lesson about floating.
- A choice that is not a real puzzle, such as moon or rock.
- A renderer change just to show today's picture. Put the picture words on the scene card.

## Meaningfulness check

A story is ready only when every answer is yes.

1. Can a 3- or 4-year-old see the problem in the first few seconds?
2. Is the question a real puzzle?
3. Does the answer include one true reason?
4. Does the ending action use that idea?
5. Could a parent ask one follow-up question and get a real answer?
6. Is every spoken fact accurate?

If the story only names a fact, rewrite it. The child should be able to watch the idea happen, then try it.

## story.json

```json
{
  "date": "YYYY-MM-DD",
  "title": "Short title a parent can read",
  "youtube_title": "Title for YouTube",
  "category": "Nature Walk",
  "idea": "The one true idea, said in the story.",
  "parent_follow_up": "One question a parent can ask after the video",
  "description": "YouTube description",
  "scenes": [
    {
      "speaker": "Dot",
      "line": "Spoken line.",
      "caption": "Short on-screen line",
      "card": {
        "kind": "note",
        "title": "Yesterday",
        "subtitle": "done",
        "strike": true
      }
    }
  ]
}
```

`speaker` is `Fizz`, `Dot`, or `Both`.

Each scene needs a `card`. The studio draws the card. Do not add a new card kind for one video.

- `note`: `title`, optional `subtitle`, optional `strike`
- `sun`: `label`
- `choice`: `left`, `right`, optional `prompt`
- `answer`: `big`, `label`
- `action`: `title`

The guess scene uses `choice`. The reason uses `answer`. The last try uses `action`.

Keep the spoken story near 45 to 70 seconds. One idea only. The spoken lines must include the idea sentence.
