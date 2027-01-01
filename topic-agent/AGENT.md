# Topic agent

This agent picks one topic and writes one Eager Kids Lab story for ages 3 to 4. A grown-up watches with the child.

Use this file for every new video. Do not reuse an old script, and do not remake a published video unless someone asks for that.

## Job

1. Choose one topic a young child can see or try. Prefer something that belongs to today when the day itself gives a real question, such as the first day of a new year, a weather change, or something a child notices outside.
2. Write the story as `stories/YYYY-MM-DD/story.json`.
3. Run `python3 topic-agent/check_story.py stories/YYYY-MM-DD/story.json`.
4. Fix every failed check before the studio renders the video.
5. After the video exists, watch it. If the spoken story does not match the script, fix the script or the render and check again.

## What a good story does

- Opens on the puzzle. Fizz and Dot are already inside it.
- Gives one of them a want or a real mix-up.
- Asks one question with two choices a child might actually confuse.
- Pauses so the child can guess.
- Shows the answer, then says one true reason in short words.
- Ends with a sentence the child can repeat and one action that uses the idea.
- Asks for a grown-up when the action needs water, night, streets, or tools.
- Uses correct, simple English.
- Stays warm and unhurried.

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
  "idea": "The one true idea",
  "parent_follow_up": "One question a parent can ask after the video",
  "description": "YouTube description",
  "scenes": [
    {
      "speaker": "Dot",
      "line": "Spoken line.",
      "caption": "Short on-screen line",
      "visual": "yesterday"
    }
  ]
}
```

`visual` is one of: `yesterday`, `morning`, `guess`, `answer`, `today`, `bye`.

Keep the spoken story near 45 to 70 seconds. One idea only.
