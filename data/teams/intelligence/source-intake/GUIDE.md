# How to send sources for the Team Intelligence Pack

Send whatever you have. Missing fields are fine — do not block intake because a row is incomplete.

## Easiest format (copy/paste in chat or email)

For each source, fill what you know:

```text
Person / outlet:
Link:
Teams or players covered:
Time period (e.g. 2020 draft, 2022 season, 2026 FA):
Why I value or distrust it:
Audience type (national / local beat / film / analytics / podcast / YouTube / Substack / Reddit / social / other):
Known viewpoint or bias:
Useful for (facts / film / analytics / culture / fan reaction / entertainment):
Specific takes worth preserving:
Clickbait or unreliable? (yes/no + why):
```

You can also paste a messy list of links with one-line notes. The intake parser/human reviewer will normalize later.

## Structured JSON (optional)

Add rows to `watchlist.json` using `watchlist-template.json` as the shape. Every field except a stable `intake_id` (auto-ok if missing) is optional.

Useful fields:

- `person_or_outlet`
- `link`
- `teams` / `players` (ids or plain names)
- `time_period`
- `why_valued_or_distrusted`
- `audience_type`
- `known_viewpoint_or_bias`
- `useful_for` (array)
- `specific_takes_to_preserve`
- `unreliable_or_clickbait`
- `notes`

## What helps most

1. Local beat writers for Priority A teams.
2. Film/analytics voices that disagreed with mainstream draft-night takes.
3. Fan communities with *patterns* of reaction (not one viral comment).
4. Sources you personally distrust — mark them so we do not over-weight engagement bait.
5. Specific articles/posts that capture a hinge moment (trade night, extension, firing, destination).

## What we will not do with your links

- Store full article text.
- Treat one Reddit post as “fan consensus.”
- Treat aggregator copies as independent reporting.
- Auto-activate new lead chains from intake alone.
