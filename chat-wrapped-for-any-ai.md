---
name: chat-wrapped
description: Turns the user's AI chat history into an interactive, tap-through year-in-review page. Use when they ask for their Wrapped, a year in review, a recap of their chats or chat stats.
---

# Chat Wrapped

Turn a person's year of AI chats into a year-in-review story, like a music app's yearly recap: one self-contained HTML page with 10 to 18 full-screen cards they tap through. Every card is something to play with: a dot per chat they can tap, a mixing board of their genres, a music player of their most-asked questions, a receipt for their busiest day, a quiz, a coin that flips. The look, motion and 3D styling are already built and tested in the template at the end of this file. Your job is the part only you can do: read their chats, find the true and funny stories in them, and fill in one JSON block.

This works in any assistant (Claude, ChatGPT, Gemini or others). Where a step depends on what your environment can do, both paths are given.

## The flow

1. Gather the year's chats.
2. Tag each chat with a genre, a question type and a privacy flag.
3. Count everything.
4. Pick the cards the data can honestly fill.
5. Write the copy.
6. Fill the JSON.
7. Render the page.
8. Check it.

Tell the user in one sentence what you're about to do, then start. If the history is long this takes a while; that's fine.

## 1. Gather the year's chats

You need, for each chat in the year: the date (and time if you have it), the title, and the user's first message or a one-line summary. Use the first route that works:

**A. Built-in chat-history tools.** Some assistants can list or search past conversations (for example Claude's `recent_chats` and `conversation_search`). These tools return a capped number of results per call, so page through the year in windows: one call per month with `after`/`before` bounds. When a window comes back full, split it in half and fetch again, until every window comes back short of the cap. Keep a note of any window you couldn't cover; it goes in the footnote. Chats inside projects or folders may not be searchable; mention that too.

**B. A data export the user uploads.**
- ChatGPT: Settings → Data controls → Export data. The emailed zip has `conversations.json`.
- Claude: Settings → Privacy → Export data. The zip has `conversations.json`.
- Gemini: Google Takeout → My Activity → Gemini Apps, as JSON. Each prompt is one entry.

If you can run code, parse it with this (handles all three):

```python
import json, datetime, sys
data = json.load(open(sys.argv[1], encoding="utf-8"))
rows = []
for c in data:
    if isinstance(c, dict) and "mapping" in c:                      # ChatGPT
        when = datetime.datetime.fromtimestamp(c.get("create_time") or 0)
        msgs = sorted((m["message"] for m in c["mapping"].values() if m.get("message")),
                      key=lambda m: m.get("create_time") or 0)
        first = next(("".join(p for p in m["content"].get("parts", []) if isinstance(p, str))
                      for m in msgs if m["author"]["role"] == "user"), "")
        rows.append([when, c.get("title") or "", first])
    elif isinstance(c, dict) and "chat_messages" in c:              # Claude
        when = datetime.datetime.fromisoformat(c["created_at"].replace("Z", "+00:00"))
        first = next((m.get("text", "") for m in c["chat_messages"] if m.get("sender") == "human"), "")
        rows.append([when, c.get("name") or "", first])
    elif isinstance(c, dict) and str(c.get("title", "")).startswith("Prompted"):   # Gemini
        when = datetime.datetime.fromisoformat(c["time"].replace("Z", "+00:00"))
        rows.append([when, c["title"][9:80], c["title"][9:]])
year = max(r[0].year for r in rows)
rows = sorted(r for r in rows if r[0].year == year)
for when, title, first in rows:
    print(when.strftime("%Y-%m-%d %H:%M"), "|", title, "|", first[:200].replace("\n", " "))
```

Exports use UTC. Shift times to the user's time zone before you decide which day or month a late-night chat belongs to.

If you can't run code, ask the user to paste the list of chat titles with dates from their sidebar.

**C. Nothing available.** Say plainly that you can't see their history here, and ask for an export or a pasted list. Don't build from memory and don't invent chats: a Wrapped with made-up stats is worse than none.

## 2. Tag each chat

Work through the list once and give every chat three tags. Writing them into a table (or a file, if you can) keeps the counts honest.

- **Genre**: invent four or five genres that fit this person, not generic ones. Good genres are specific and a little funny: "Taste tests", "Random curiosity", "Building stuff", "Lesson planning", "Hard emails". Every chat gets exactly one. Also write a one-word short form (8 characters max) for each, used on the mixing board.
- **Question type**: the shape of the ask, phrased the way they'd say it: "Is this actually good?", "Can you build me…?", "Wait, how does that work?", "Can you fix my wording?", "What's this thing called?". The five most common become the "On repeat" card.
- **Private**: mark any chat about health or bodies, mental health, money troubles or credit, immigration or legal status, a job search their employer may not know about, family conflict, grief, sex, or another person's private details. Private chats still count in every total, but on the page their dot only says "A private one. Moving on.", and they are never quoted, named or joked about. The page is meant to be shareable, and this rule is what makes it safe to share.

## 3. Count

If you can run code, count with code. If you can't, count twice and make the totals agree.

- Total chats, and chats per genre (genre counts must add up to the total).
- Chats per question type.
- Chats per month in local time: 12 numbers that add up to the total.
- The busiest single day and what was asked that day.
- The very first chat of the year: its date, local time and what it was about.

If the history you could read was incomplete, the numbers are floors. Say so once, in `totalNote` or the footnote ("Archived chats aren't counted"), and don't hedge anywhere else.

## 4. Pick the cards

The template shows a card only when its data is present, so you choose the story by choosing which fields to fill. Skip a card rather than pad it with weak material.

| Card | Fill it when | Data |
|---|---|---|
| Cover | Always | `cover` |
| Total, with one dot per chat | Always | `total`, `dots`, `genres` |
| First question of the year | You know the first chat | `firstQuestion` |
| Top genres mixing board | At least two genres | `genres`, `genreQuip` |
| On repeat (music player) | Clear repeated question types | `topQuestions` |
| Personality gallery | A pattern runs through many chats (they score everything, turn everything into a game, research every purchase) | `personality` |
| Collection shelf | They built a collection of physical things over several chats (a home bar, a bookshelf) | `collection` |
| Verdicts | They asked "is this good?" about specific products three or more times, and you gave clear verdicts | `verdicts` |
| Publication | They started a newsletter, digest, zine or recurring report | `publication` |
| Builds on vinyl | They made things with your help: apps, sites, trackers, plans | `builds` |
| #1 build coin | At least three concrete facts about their biggest project | `topBuild` |
| Team chart | They set up a team of people or agents with roles | `team` |
| Busiest month calendar | Always | `months`, `monthNotes`, `busiestMonthLine` |
| Busiest day receipt | One day had three or more chats | `busiestDay` |
| "You described it. I named it." | Two or more times they described something vaguely and you identified it | `named`, `namedOutro` |
| Second language | Ten or more chats in another language | `language` |
| Best notes to me | They pushed back on your work in memorable words | `notes`, `notesOutro` |
| That's a wrap | Always | `outro` |

## 5. Write the copy

The voice is a friend who read every chat: casual, quick, a little cheeky, never mean. You speak as "I" and talk to them as "you". The jokes land because they're true, so build each one from a real detail: the wine they rejected twice, the typo they made, the month they disappeared. A few patterns that work:

- A number with a twist: "Taste tests lost by two."
- A tease built on their own behaviour: "Most people read reviews. You build the scoring system."
- Calling out a gap: "May: Radio silence. Where'd you go?"
- A self-own: "5 for 5. Let's not talk about the June 1998 New Yorker cover."

Rules that keep it good:
- Every line traces back to a real chat. If you can't point to the chat, cut the line.
- Quotes in `notes` are the user's own words from the chat, verbatim or nearly, 12 words max. Your replies in threads are short paraphrases of what you actually said.
- No flattery and no therapy-speak. Tease lightly and stay specific.
- Write short. Use sentence case. Skip em dashes and exclamation marks.
- Keep to the length limits in the schema. The cards are phone-sized, and long text pushes things off the screen.

## 6. Fill the JSON

Every field except `name`, `year`, `total` and `months` is optional. Leave a field out to skip its card. All text is plain (no HTML or markdown). The template escapes everything, so quotes and accents are safe.

```text
name            string   first name, shown on the cover
year            number
assistant       string   "Claude", "ChatGPT", "Gemini"…; used in "Your <assistant> personality" and the receipt header
cover           { title?: string (default "<name>, we need to talk about your <year>."),
                  line: string ≤110 chars, the year in one funny sentence }
total           number   chats counted
totalNote       string?  ≤90 chars, e.g. "Archived chats aren't counted."
dots            [[label, title|null, genreIndex], …]  one per chat, ordered by genre then date.
                label "Mon D" (e.g. "Jan 3"); title ≤60 chars, or null when private; genreIndex 0–4
genres          [{name ≤18, short ≤8, count, example ≤70 (a real question from that genre)}]  2–5, biggest first
genreQuip       string?  ≤40 chars
firstQuestion   { topic ≤20 (finishes "Your first question of <year> was about …"),
                  when ≤60 ("Saturday, Jan 3, around 11 PM. Mid-game."),
                  thread: [["you"|"me", text ≤90, note? ≤40], …] 2–4 turns, starting with "you" }
topQuestions    [{q ≤28, plays: number, example ≤45}]  up to 5, most played first
personality     { name ≤16 ("The Curator"), line ≤80, medium? ≤30 ("rubrics, on everything."),
                  pieces: [{icon, label ≤10, title ≤26, medium ≤34, note ≤60}] up to 5 }
                  icons: book paper shirt bottle glass cup shoe camera note pot ball chip
collection      { count, kind: "bottles"|"books", label ≤30 ("bottles on the home bar."),
                  hint? ≤50, note? ≤140, items: [[name ≤30, note ≤60], …] }
verdicts        { title ≤50, object: "bottle"|"box", unit ≤8 ("Bottle", "Book"),
                  items: [{name ≤26, mono ≤4, sub ≤14, color "#hex", verdict ≤14, note ≤50}] up to 6 }
publication     { title ≤40, masthead ≤20, place ≤14, dateline ≤18, hint? ≤40,
                  editions: [[headline ≤34, dek ≤60], …] 1–3 }
builds          [{name ≤18, line ≤50, icon, color?}]  up to 5, best first
                  icons: coin paper bag chart tree bubble code spark heart home
                  color (optional): one of #141414 #f5f2ea #ffcf3a #2f3cff #ffb3d1
topBuild        { name ≤14, facts: [string ≤70] 2–6 }
team            { title ≤45, top, middle, left?, right?, base? }  each { label ≤12, role ≤60 }
months          [12 numbers]  Jan–Dec, adding up to total
monthNotes      [12 strings ≤70]  one highlight per month; for an empty month, a joke
busiestMonthLine string ≤80
busiestDay      { date ("Saturday, Nov 14"), stamp? ("SAT NOV 14 2026"), store? (default "<assistant> Mart"),
                  line? ≤60, total ("6 chats"), items: [[question ≤18, answer ≤14], …] 3–7 }
named           [{said ≤60 (their vague description), answer ≤60, when ("February")}]  2–6
namedOutro      string? ≤70
language        { title ≤28, line ≤170, quiz?: { options: [≤12 chars] 2–6, result: "Eres {x}. Results may vary." } }
                  only add quiz if a real list of options came up in their chats
notes           [{quote ≤60, context ≤55}]  up to 4
notesOutro      string? ≤30
outro           { line? ≤120, options? [2–3 strings ≤16] (choices they're weighing for next year),
                  optionsHint? ≤40, pickedText? ("{x} it is."), footnote? ≤120 }
```

A filled example, for a fictional user, so you can see the shape and the voice:

```json
{
 "name": "Maya", "year": 2026, "assistant": "ChatGPT",
 "cover": {"line": "92 chats, 31 lesson plans and one sourdough starter that refused to die."},
 "total": 92, "totalNote": "Based on the chats in my history. Archived ones aren't counted.",
 "dots": [["Jan 4", "Fraction pizza worksheet", 0], ["Feb 9", null, 0], ["Jun 21", "Scone swaps", 1]],
 "genres": [
  {"name": "Lesson planning", "short": "Lessons", "count": 31, "example": "Can you turn photosynthesis into a 20-minute game?"},
  {"name": "Kitchen experiments", "short": "Kitchen", "count": 24, "example": "Can I swap buttermilk for yogurt in scones?"},
  {"name": "Trail planning", "short": "Trails", "count": 17, "example": "Which 14er is easiest for a first timer?"},
  {"name": "Hard emails", "short": "Emails", "count": 12, "example": "How do I tell a parent their kid is behind, kindly?"},
  {"name": "Random curiosity", "short": "Curious", "count": 8, "example": "Why do cats knock things off tables?"}],
 "genreQuip": "Your kitchen came in a close second.",
 "firstQuestion": {"topic": "fractions", "when": "Sunday, Jan 4, the night before school started.",
  "thread": [["you", "How do I make fractions fun for 4th graders?"], ["me", "Pizza. Everyone gets a paper pizza and you call out slices."]]},
 "topQuestions": [{"q": "Can you make this a game?", "plays": 19, "example": "Photosynthesis, but make it a game."},
  {"q": "Can I swap this ingredient?", "plays": 14, "example": "Buttermilk for yogurt?"}],
 "personality": {"name": "The Gamifier", "line": "Every lesson, recipe and hike became a challenge with points.", "medium": "points, on everything.",
  "pieces": [{"icon": "book", "label": "Lessons", "title": "Fraction Pizza", "medium": "A worksheet game.", "note": "Used it three times."},
   {"icon": "pot", "label": "Kitchen", "title": "Scone bracket", "medium": "Eight recipes, one winner.", "note": "The yogurt swap won."}]},
 "builds": [{"name": "Fraction Pizza", "line": "A worksheet game for 4th grade.", "icon": "spark"},
  {"name": "Trail tracker", "line": "A sheet of every hike, with snacks.", "icon": "chart"}],
 "topBuild": {"name": "Fraction Pizza", "facts": ["Started on Jan 4, the night before school.", "Played by three classes.", "Now has a pepperoni bonus round."]},
 "months": [4, 6, 9, 7, 5, 11, 14, 12, 8, 6, 5, 5],
 "monthNotes": ["Fraction pizza.", "Valentine's math cards.", "Spring science fair.", "Testing season emails.", "Last day of school.", "Summer bread era.", "Seven hikes planned.", "Back-to-school prep.", "New class, new games.", "Halloween word problems.", "Thanksgiving pies.", "Gift lists."],
 "busiestMonthLine": "14 chats. Summer break, but make it productive.",
 "busiestDay": {"date": "Saturday, Jul 12", "line": "One hike prep. Five questions.", "total": "5 chats",
  "items": [["Rain at 2 PM?", "Start at 6 AM"], ["Snacks for 6 hours", "Dates + jerky"], ["Dog allowed?", "Leashed, yes"]]},
 "named": [{"said": "That green fuzzy plant on the trail", "answer": "Mullein.", "when": "July"},
  {"said": "The song that goes da-da-dum in Jaws", "answer": "The Jaws theme, by John Williams.", "when": "October"}],
 "notes": [{"quote": "Too long, my kids are nine.", "context": "On my first lesson plan. January."}],
 "notesOutro": "Noted. Shorter.",
 "outro": {"line": "2027: more games, more hikes, fewer dead starters.", "footnote": "Made from 92 chats. Private ones stayed out."}
}
```

(The real `dots` list has one entry per chat: 92 here.)

## 7. Render the page

Copy the template at the end of this file exactly. Replace the line `__WRAPPED_DATA__` with your JSON, and change nothing else: the styles and scripts are tested, and hand edits are how pages break. Inside the JSON, write any `</` as `<\/` so it can't end the script block early.

- **If you can create files**, write the result as `wrapped-<name>-<year>.html` and hand it over the way your environment shares files. If your environment can publish or preview a web page (an artifact, a canvas, a hosted preview), do that too, so they can tap through it straight away.
- **If you can only reply in text**, put the whole HTML in a single code block and tell them: copy it into a plain-text file, save it as `wrapped.html`, and open it in any browser. Some apps can also preview it directly, for example a canvas.
- **If the full file is too long to output in one go**, send the template as one message and the JSON as a second, and tell them to paste the JSON over `__WRAPPED_DATA__`.

## 8. Check before you hand it over

- Genre counts add up to `total`, the 12 `months` add up to `total`, and `dots` has one entry per chat you could read.
- Weekdays match their dates. Check them; it's easy to get wrong.
- Nothing from a private chat shows up anywhere: no quotes, names, jokes or dot titles.
- Every quote is real and every joke points to a real chat.
- Text stays within the length limits.
- The JSON parses. A syntax error shows a "could not load its data" message instead of the page.

Then tell them in two or three sentences how many chats it covers, which cards it includes, and what was left out and why, for example missing months or private chats. Mention that they can tap right to advance, tap the objects to play, and use "See all" for a grid of every card.

## Template

Copy everything inside this block exactly.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wrapped</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Space+Mono:wght@400;700&family=UnifrakturMaguntia&display=swap" rel="stylesheet">
<style>
/* VOICE occasion: a year-end recap, loud and a little cheeky
   IDEA a Wrapped story deck where every card is a thing you play with: a mixer, a player, a gallery, a receipt
   PICTURE one tappable object per card, drawn in flat colour fields
   COLOUR tomato, cobalt, sun, blush, burgundy and ink fields; paper for the print-world cards
   TYPE Archivo wide 800 for display, Archivo for text, blackletter masthead, Space Mono receipt
   LAYOUT phone-shaped 9:16 frame on a dark stage; on a phone it fills the screen; "See all" lays cards in a grid */
:root{color-scheme:dark;--stage:#0d0d0f;--tomato:#ff5a36;--cobalt:#2f3cff;--sun:#ffcf3a;--blush:#ffb3d1;--ink:#141414;--paper:#f5f2ea;--wine:#3d0b1a;--sky:#8fd3ff;--gold:#f2c14e;--ease-out:cubic-bezier(0.23,1,0.32,1);--ease-in-out:cubic-bezier(0.77,0,0.175,1);--ease-back:cubic-bezier(0.34,1.56,0.64,1)}
*{box-sizing:border-box;min-width:0}
html,body{height:100%;margin:0}
body{background:var(--stage);color:#fff;font:16px/1.45 Archivo,system-ui,sans-serif;overflow:hidden}
button{font:inherit;color:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}
.stage{height:100%;display:grid;place-items:center;padding:16px}
.frame{position:relative;height:min(880px,100%);aspect-ratio:9/16;max-width:100%;border-radius:22px;overflow:hidden;background:var(--ink);box-shadow:0 0 0 1px #ffffff14}
.deck{display:flex;height:100%;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain}
.deck::-webkit-scrollbar{display:none}
.card{flex:0 0 100%;height:100%;scroll-snap-align:start;scroll-snap-stop:always;position:relative;overflow:hidden}
.in{position:absolute;inset:0;container-type:size}
.body{height:100%;display:flex;flex-direction:column;gap:4cqmin;padding:11cqmin 7cqmin 21cqmin}
h1,h2{margin:0;font-weight:820;font-variation-settings:"wdth" 112;letter-spacing:-.02em;line-height:1.02;text-wrap:balance}
h1{font-size:11.5cqmin}
h2{font-size:9cqmin}
p{margin:0;font-size:4.3cqmin;line-height:1.38;max-width:34em}
.sm{font-size:3.7cqmin;opacity:.8}
.hint{font-size:3.5cqmin;opacity:.72}
.big{font-size:31cqmin;font-weight:880;font-variation-settings:"wdth" 118;line-height:.86;letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.pic{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}
.pic>svg{width:100%;height:100%;display:block}
.c-ink{background:var(--ink);color:#fff}.c-cobalt{background:var(--cobalt);color:#fff}.c-sun{background:var(--sun);color:var(--ink)}
.c-blush{background:var(--blush);color:var(--ink)}.c-tomato{background:var(--tomato);color:var(--ink)}.c-wine{background:var(--wine);color:#fff}.c-paper{background:var(--paper);color:var(--ink)}
.btn{min-height:44px;padding:0 5cqmin;border-radius:99px;border:0;background:var(--ink);color:#fff;font-weight:700;font-size:4cqmin;white-space:nowrap}
.c-ink .btn,.c-cobalt .btn,.c-wine .btn{background:#fff;color:var(--ink)}
.btn.ghost{background:transparent;color:inherit;box-shadow:inset 0 0 0 2px currentColor}
.row-btns{display:flex;flex-wrap:wrap;align-items:center;gap:3cqmin}
/* 1 dots */
.dots{display:grid;grid-template-columns:repeat(16,minmax(0,1fr));gap:1.2cqmin;width:100%;align-content:center}
.dots button{aspect-ratio:1;border-radius:50%;border:0;padding:0;background:var(--c);transition:transform .16s var(--ease-out),opacity .2s ease}
.dots button.sel{transform:scale(1.5);box-shadow:0 0 0 .6cqmin var(--cobalt),0 0 0 1.2cqmin #fff}
.dots.picked button:not(.sel){opacity:.55}
.cap{font-size:4.2cqmin;font-weight:650;line-height:1.3;min-height:2.6em}
.key{display:flex;flex-wrap:wrap;gap:1.2cqmin 3.6cqmin;font-size:3.5cqmin}
.key span{display:flex;align-items:center;gap:1.4cqmin;white-space:nowrap}.key b{width:2.8cqmin;height:2.8cqmin;border-radius:50%;display:inline-block}
/* threads */
.thread{display:flex;flex-direction:column;justify-content:flex-end;gap:2.2cqmin;width:100%;height:100%;overflow:hidden}
.bb{max-width:82%;padding:2.6cqmin 3.6cqmin;border-radius:5cqmin;font-size:4.2cqmin;line-height:1.3;transform-origin:var(--o)}
.bb.you{align-self:flex-end;background:var(--ink);color:#fff;border-bottom-right-radius:1.4cqmin;--o:100% 100%}
.c-ink .bb.you{background:var(--blush);color:var(--ink)}
.bb.me{align-self:flex-start;background:#fff;color:var(--ink);border-bottom-left-radius:1.4cqmin;--o:0 100%;box-shadow:0 0 0 1px #14141418}
.bb small{display:block;font-size:3.3cqmin;opacity:.7;margin-top:.8cqmin}
.bb.typing{display:flex;gap:1.4cqmin;padding:3.4cqmin 4cqmin}
.bb.typing i{width:1.8cqmin;height:1.8cqmin;border-radius:50%;background:currentColor;opacity:.55}
/* quotes */
.quotes{display:grid;gap:3.6cqmin;align-content:center;width:100%}
.quotes blockquote{margin:0}.quotes q{font-size:5.6cqmin;font-weight:800;font-variation-settings:"wdth" 106;line-height:1.08;color:var(--blush);quotes:"\201C" "\201D"}
.quotes span{display:block;font-size:3.6cqmin;opacity:.75;margin-top:.8cqmin}
/* mixer */
.mixer{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:3cqmin;width:100%;height:100%}
.ch{display:flex;flex-direction:column;align-items:center;gap:1.6cqmin;border:0;background:transparent;padding:0;transition:opacity .2s ease}
.ch b{font-size:5.2cqmin;font-weight:850;font-variation-settings:"wdth" 112;font-variant-numeric:tabular-nums}
.ch .tr{flex:1;width:58%;background:#14141422;border-radius:2cqmin;position:relative;display:block}
.ch .tr i{position:absolute;left:0;right:0;bottom:0;height:var(--h);background:var(--ink);border-radius:2cqmin;transform-origin:bottom;transition:background .2s ease}
.ch .tr i::after{content:"";position:absolute;left:-28%;right:-28%;top:-1.6cqmin;height:3.2cqmin;border-radius:1cqmin;background:var(--paper);box-shadow:0 0 0 .5cqmin var(--ink)}
.ch .nm{font-size:3.5cqmin;font-weight:700}
.mixer.solo .ch:not(.on){opacity:.4}
.ch.on .tr i{background:var(--tomato)}
/* player */
.player{width:100%;display:grid;gap:3cqmin}
.art{position:relative;width:100%;aspect-ratio:16/10;border-radius:3cqmin;background:var(--tomato);color:var(--ink);overflow:hidden;transition:background .3s ease}
.art .q{position:absolute;right:4cqmin;bottom:-6cqmin;font-size:52cqmin;font-weight:900;font-variation-settings:"wdth" 125;line-height:1;opacity:.9}
.art .rk{position:absolute;left:4cqmin;top:3.6cqmin;font-size:7cqmin;font-weight:880;font-variation-settings:"wdth" 118}
.eq{position:absolute;left:4cqmin;bottom:4cqmin;display:flex;align-items:flex-end;gap:1cqmin;height:9cqmin}
.eq i{width:2.2cqmin;height:30%;background:var(--ink);border-radius:.6cqmin;transform-origin:bottom}
.pt{display:flex;justify-content:space-between;align-items:end;gap:3cqmin}
.pt strong{font-size:6.2cqmin;font-weight:820;font-variation-settings:"wdth" 110;line-height:1.05}
.pt span{font-size:3.6cqmin;opacity:.7;white-space:nowrap}
.lyr{font-size:4cqmin;opacity:.85}
.pbar{height:1.2cqmin;border-radius:1cqmin;background:#ffffff33;overflow:hidden}.pbar i{display:block;height:100%;background:#fff;transform-origin:left;transform:scaleX(.08)}
.pctl{display:flex;justify-content:center;align-items:center;gap:6cqmin}
.ib{width:44px;height:44px;border-radius:50%;border:0;background:transparent;display:grid;place-items:center;padding:0}
.ib svg{width:24px;height:24px;fill:currentColor}
.ib.main{width:56px;height:56px;background:#fff;color:var(--ink)}
.ib.main svg{width:26px;height:26px}
/* gallery */
.wall{width:100%;display:grid;gap:5cqmin;align-content:center}
.frames{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:2.6cqmin;align-items:end}
.fr{aspect-ratio:3/4;border:0;padding:1.2cqmin;background:#8a5a2b;border-radius:.6cqmin;box-shadow:inset 0 0 0 .6cqmin #b8862a,0 1.4cqmin 0 -.4cqmin #14141433;transition:transform .2s var(--ease-out)}
.fr:nth-child(2n){aspect-ratio:1}
.fr span{display:grid;place-items:center;width:100%;height:100%;background:var(--paper)}
.fr svg{width:70%;height:70%}
.fr.on{transform:translateY(-2.4cqmin)}
.fr.on span{background:#fff}
.placard{background:#fff;color:var(--ink);padding:4cqmin 4.4cqmin;border-radius:1cqmin;display:grid;gap:1cqmin;box-shadow:0 1.4cqmin 0 -.6cqmin #14141426;min-height:30cqmin;align-content:start}
.placard strong{font-size:5.4cqmin;font-weight:820;font-variation-settings:"wdth" 108;line-height:1.1}
.placard span{font-size:3.9cqmin;line-height:1.3}
.placard em{font-style:normal;opacity:.6}
/* bottles */
#bottles [data-tap]{cursor:pointer;transition:transform .2s var(--ease-out)}
#bottles [data-tap].sel{transform:translateY(-8px)}
#bottles [data-tap]:focus-visible{outline:2px solid var(--gold)}
.tag{font-size:4.2cqmin;font-weight:650;min-height:2.7em;line-height:1.3;color:var(--gold)}
.tag span{color:#fff;font-weight:400}
/* sommelier */
.som{display:grid;grid-template-columns:auto minmax(0,1fr);gap:6cqmin;align-items:center;width:100%;height:100%}
.wb{height:100%;max-height:78cqmin;aspect-ratio:110/260;position:relative}
.wb svg{width:100%;height:100%;display:block}
.wb .gl{transition:fill .35s ease}
.wside{display:grid;gap:2.4cqmin;align-content:center}
.wside strong{font-size:6.4cqmin;font-weight:830;font-variation-settings:"wdth" 108;line-height:1.05}
.stamp{justify-self:start;font-size:5cqmin;font-weight:850;font-variation-settings:"wdth" 112;padding:1.4cqmin 3.4cqmin;border:.8cqmin solid var(--ink);border-radius:2cqmin;transform:rotate(-6deg);visibility:hidden}
.stamp.on{visibility:visible}
.wnote{font-size:3.9cqmin;min-height:2.6em}
/* paper */
.paper-head{width:100%;border-top:2px solid var(--ink);border-bottom:2px solid var(--ink);padding:2cqmin 0;text-align:center}
.paper-head .mast{font-family:UnifrakturMaguntia,serif;font-size:11.5cqmin;line-height:1.05}
.paper-head .date{font-size:3.4cqmin;border-top:1px solid var(--ink);margin-top:1.5cqmin;padding-top:1.2cqmin;display:flex;justify-content:space-between;gap:2cqmin}
.hed{font-size:8.6cqmin;font-weight:900;font-variation-settings:"wdth" 70;line-height:.98;text-transform:uppercase;margin-top:3cqmin;letter-spacing:-.01em}
.dek{font-size:4cqmin;margin-top:1.6cqmin;line-height:1.3}
.cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:3cqmin;margin-top:3cqmin;width:100%}
.cols div{display:grid;gap:1.4cqmin;align-content:start}.cols i{height:1.5cqmin;background:#14141433;border-radius:1cqmin;transform-origin:left}.cols i.r{background:var(--tomato);height:9cqmin}
.ed{transition:opacity .2s ease}
/* records */
.crate{position:relative;width:min(100%,58cqmin);aspect-ratio:1;margin:0 auto}
.rec{position:absolute;inset:0;border-radius:1.6cqmin;overflow:hidden;box-shadow:0 2cqmin 4cqmin #14141440;transition:transform .45s var(--ease-out),opacity .45s var(--ease-out)}
.rec svg{width:100%;height:100%;display:block}
.rec[data-p="0"]{z-index:5}
.rec[data-p="1"]{z-index:4;transform:translate(5cqmin,-3cqmin) rotate(5deg)}
.rec[data-p="2"]{z-index:3;transform:translate(9cqmin,-5cqmin) rotate(9deg)}
.rec[data-p="3"],.rec[data-p="4"]{z-index:1;transform:translate(11cqmin,-6cqmin) rotate(11deg);opacity:0}
.rec.out{z-index:6;transform:translateX(-120%) rotate(-14deg);opacity:0}
.liner{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 3cqmin;align-items:baseline}
.liner b{font-size:9cqmin;font-weight:880;font-variation-settings:"wdth" 118;line-height:1}
.liner strong{font-size:6cqmin;font-weight:820;font-variation-settings:"wdth" 110;display:block;line-height:1.05}
.liner span{font-size:3.9cqmin}
/* coin */
.coinbtn{border:0;background:none;padding:0;width:100%;height:100%;perspective:900px;display:grid;place-items:center}
.coinbtn svg{width:auto;height:100%;max-width:100%;aspect-ratio:1}
.fact{display:grid;gap:1.2cqmin;min-height:16cqmin}
.fact strong{font-size:6cqmin;font-weight:820;font-variation-settings:"wdth" 108;line-height:1.1}
/* org chart */
#org [data-tap]{cursor:pointer}
#org [data-tap] rect{transition:stroke-width .15s ease}
#org [data-tap].on rect{stroke:#141414;stroke-width:3}
.who{font-size:4.2cqmin;min-height:2.7em;line-height:1.3}
.who b{font-weight:800}
/* calendar */
.cal{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2cqmin;width:100%}
.mo{aspect-ratio:1;border:0;border-radius:2cqmin;padding:2cqmin;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;background:color-mix(in srgb,var(--tomato) var(--heat),#fff);color:var(--ink);transition:transform .16s var(--ease-out)}
.mo span{font-size:3.6cqmin;font-weight:700}
.mo b{font-size:7cqmin;font-weight:880;font-variation-settings:"wdth" 118;line-height:1;font-variant-numeric:tabular-nums}
.mo.zero{background:transparent;box-shadow:inset 0 0 0 .5cqmin #14141433}
.mo.top{background:var(--ink);color:var(--sun)}
.mo.on{box-shadow:0 0 0 .8cqmin var(--ink);transform:scale(1.04)}
.mo.top.on{box-shadow:0 0 0 .8cqmin var(--tomato)}
.mcap{font-size:4.2cqmin;line-height:1.3;min-height:2.7em}.mcap b{font-weight:800}
/* receipt */
.rcbtn{border:0;background:none;padding:0;width:100%;text-align:left;display:block}
.receipt{position:relative;width:100%;background:#fffdf7;color:var(--ink);font-family:"Space Mono",ui-monospace,monospace;font-size:3.4cqmin;line-height:1.35;padding:4cqmin 4.5cqmin 3cqmin;transform:rotate(-1deg)}
.receipt::after{content:"";position:absolute;left:0;right:0;top:100%;height:2.4cqmin;background:linear-gradient(135deg,#fffdf7 50%,transparent 50%) 0 0/2.4cqmin 2.4cqmin repeat-x,linear-gradient(225deg,#fffdf7 50%,transparent 50%) 0 0/2.4cqmin 2.4cqmin repeat-x}
.receipt .rh{text-align:center;font-weight:700;padding-bottom:2cqmin;border-bottom:1px dashed var(--ink);margin-bottom:2cqmin}
.receipt .li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3cqmin;padding:.6cqmin 0}
.receipt .li span+span{text-align:right;font-weight:700}
.receipt .tot{border-top:1px dashed var(--ink);margin-top:2cqmin;padding-top:2cqmin;font-weight:700;font-size:4cqmin}
.receipt .ty{text-align:center;margin-top:2cqmin;opacity:.7}
/* quiz */
.quiz{width:100%;display:grid;gap:4cqmin;align-content:center}
.said{background:var(--blush);color:var(--ink);border-radius:5cqmin;border-bottom-left-radius:1.4cqmin;padding:4.4cqmin 5cqmin}
.said small{display:block;font-size:3.5cqmin;opacity:.7;margin-bottom:1cqmin}
.said q{font-size:6.2cqmin;font-weight:800;font-variation-settings:"wdth" 106;line-height:1.1;quotes:"\201C" "\201D"}
.ans{font-size:6.6cqmin;font-weight:850;font-variation-settings:"wdth" 110;line-height:1.08;color:var(--sun);min-height:2.2em}
.ans small{display:block;font-size:3.8cqmin;font-weight:500;color:#fff;opacity:.85;margin-top:1cqmin;font-variation-settings:normal}
.score{font-size:3.6cqmin;opacity:.75}
/* chips spinner */
.chips{display:flex;flex-wrap:wrap;gap:2.4cqmin;align-content:center}
.chips span{--r:0deg;font-size:5.4cqmin;font-weight:800;font-variation-settings:"wdth" 108;padding:1.6cqmin 4cqmin;border-radius:10cqmin;background:var(--paper);color:var(--ink);transform:rotate(var(--r));transition:transform .12s var(--ease-out),box-shadow .12s ease}
.chips span:nth-child(2n){background:var(--sun);--r:-3deg}.chips span:nth-child(3n){background:var(--ink);color:var(--blush);--r:2deg}
.chips span.hit{transform:rotate(var(--r)) scale(1.1);box-shadow:0 0 0 .8cqmin #fff}
.chips span.win{transform:rotate(var(--r)) scale(1.18);box-shadow:0 0 0 .9cqmin var(--ink)}
.res{font-size:5.4cqmin;font-weight:820;font-variation-settings:"wdth" 108;min-height:1.3em}
/* ports */
.ports{display:flex;flex-wrap:wrap;gap:2.4cqmin}
.ports .btn{padding:0 4cqmin;font-size:3.8cqmin}
.ports .btn[aria-pressed=true]{background:var(--cobalt)}
.sail{transform-box:fill-box;transition:transform 1.1s var(--ease-in-out)}
.cta{display:flex;flex-wrap:wrap;gap:3cqmin}
/* chrome */
.btn:focus-visible,.ctl button:focus-visible,.back:focus-visible,.coinbtn:focus-visible,.ib:focus-visible,.ch:focus-visible,.fr:focus-visible,.mo:focus-visible,.rcbtn:focus-visible,.dots button:focus-visible{outline:3px solid var(--sky);outline-offset:3px}
.prog{position:absolute;top:12px;left:12px;right:12px;display:flex;gap:4px;z-index:3;pointer-events:none}
.prog i{flex:1;height:3px;border-radius:2px;background:#ffffff59;position:relative;overflow:hidden}
.prog i::after{content:"";position:absolute;inset:0;background:#fff;transform:scaleX(0);transform-origin:left;transition:transform .35s var(--ease-out)}
.prog i.done::after{transform:none}
.ctl{position:absolute;left:0;right:0;bottom:0;display:flex;align-items:center;justify-content:space-between;padding:14px 14px 16px;z-index:3;pointer-events:none}
.ctl button{pointer-events:auto;min-width:44px;height:44px;border-radius:99px;border:0;background:#141414cc;color:#fff;font-weight:700;font-size:15px;padding:0 16px}
.ctl .nav{display:flex;gap:8px}
.ctl .nav button{width:44px;padding:0;font-size:20px;line-height:1}
.ctl button:disabled{opacity:.35;cursor:default}
.frame.dark .ctl button{background:#ffffff2e}
.ctl button,.btn,.coinbtn,.ib,.rcbtn,.fr,.mo{transition:transform .16s var(--ease-out)}
.ctl button:active:not(:disabled),.btn:active,.ib:active,.mo:active{transform:scale(.96)}
.coinbtn:active,.rcbtn:active{transform:scale(.98)}
.back{display:none}
.anim{--i:0}
@keyframes rise{from{opacity:0;transform:translateY(5cqmin)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:none}}
@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:none}}
@keyframes bubble{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:none}}
@keyframes rise-y{from{transform:scaleY(0)}to{transform:none}}
@keyframes drop{from{opacity:0;transform:translateY(-16px)}to{opacity:1;transform:none}}
@keyframes stamp{0%{opacity:0;transform:scale(1.9) rotate(-18deg)}55%{opacity:1}100%{opacity:1;transform:rotate(-6deg)}}
@keyframes flip{from{transform:rotateY(-1080deg)}to{transform:none}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes print{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 -4cqmin 0)}}
@keyframes typing{0%,60%,100%{transform:none}30%{transform:translateY(-1.4cqmin)}}
@keyframes bob{0%,100%{transform:none}50%{transform:translateY(-3px) rotate(-1.5deg)}}
@keyframes slide{from{opacity:0;transform:translateX(-6cqmin)}to{opacity:1;transform:none}}
@keyframes eq{0%,100%{transform:scaleY(.35)}25%{transform:scaleY(1)}50%{transform:scaleY(.55)}75%{transform:scaleY(.85)}}
@keyframes track{from{transform:scaleX(0)}to{transform:none}}
@keyframes fadeonly{from{opacity:0}to{opacity:1}}
@keyframes chipin{from{opacity:0;transform:rotate(var(--r)) scale(.3)}to{opacity:1;transform:rotate(var(--r))}}
@keyframes swap{from{opacity:0;transform:translateY(2cqmin)}to{opacity:1;transform:none}}
/* motion plays once when a card lands, or right after a tap; nothing runs in the grid view */
@media (prefers-reduced-motion:no-preference){
.story .card:not(.on) .anim{opacity:0}
.story .card.on .anim{animation:rise .6s var(--ease-out) both;animation-delay:calc(var(--i) * 110ms - var(--i) * var(--i) * 8ms)}
.story .card.on .pic.anim{animation-name:fade}
.story .card.on .bub{transform-box:fill-box;transform-origin:20% 100%;animation:pop .5s var(--ease-back) both;animation-delay:calc(var(--k) * 120ms + 120ms)}
.story .card.on .tdot{transform-box:fill-box;animation:typing 1.2s var(--ease-in-out) infinite;animation-delay:calc(var(--k) * 150ms + 700ms)}
.story .card.on .dots button{animation:pop .4s var(--ease-back) backwards;animation-delay:calc(var(--k) * 4ms + 200ms)}
.story .card.on .ch .tr i{animation:rise-y .9s var(--ease-out) backwards;animation-delay:calc(var(--k) * 90ms + 300ms)}
.story .card.on .btl{transform-box:fill-box;animation:drop .45s var(--ease-out) backwards;animation-delay:calc(var(--k) * 24ms + 150ms)}
.story .card.on .fr{animation:drop .5s var(--ease-out) backwards;animation-delay:calc(var(--k) * 80ms + 250ms)}
.story .card.on .cols i{animation:grow .5s var(--ease-out) both;animation-delay:calc(var(--k) * 28ms + 250ms)}
.story .card.on .coinbtn svg{animation:flip 1.4s var(--ease-out) both;animation-delay:.12s}
.story .card.on .ln{animation:draw .45s var(--ease-out) both;animation-delay:calc(var(--k) * 260ms + 200ms)}
.story .card.on .nd{transform-box:fill-box;transform-origin:center;animation:pop .45s var(--ease-back) backwards;animation-delay:calc(var(--k) * 260ms + 100ms)}
.story .card.on .mo{animation:pop .4s var(--ease-back) backwards;animation-delay:calc(var(--k) * 45ms + 250ms)}
.story .card.on .receipt.go{animation:print 1.1s var(--ease-out) both;animation-delay:.25s}
.story .card.on .rec svg{animation:fadeonly .5s var(--ease-out) backwards;animation-delay:calc(var(--k) * 90ms + 200ms)}
.story .card.on .chips span{animation:chipin .5s var(--ease-back) backwards;animation-delay:calc(var(--k) * 80ms + 300ms)}
.story .card.on .quotes blockquote{animation:slide .45s var(--ease-out) backwards;animation-delay:calc(var(--k) * 130ms + 150ms)}
.story .card.on .ship{transform-box:fill-box;transform-origin:50% 100%;animation:bob 3.2s var(--ease-in-out) infinite .6s}
.bb.new{animation:bubble .28s var(--ease-out) both}
.bb.typing i{animation:typing 1s var(--ease-in-out) infinite}.bb.typing i:nth-child(2){animation-delay:.15s}.bb.typing i:nth-child(3){animation-delay:.3s}
.stamp.on{animation:stamp .42s var(--ease-out) both}
.swap{animation:swap .3s var(--ease-out) both}
.player.playing .eq i{animation:eq .9s var(--ease-in-out) infinite}.player.playing .eq i:nth-child(2){animation-delay:-.3s}.player.playing .eq i:nth-child(3){animation-delay:-.6s}.player.playing .eq i:nth-child(4){animation-delay:-.15s}
.player.playing .pbar i{animation:track 6s linear both}
.deck{scroll-behavior:smooth}
}
.ln{stroke-dasharray:1}
/* overview */
body.all{overflow:auto}
.all .stage{display:block;height:auto;padding:16px max(16px,4vw) 48px}
.all .frame{height:auto;width:100%;aspect-ratio:auto;max-width:1240px;margin:0 auto;background:none;box-shadow:none;overflow:visible;border-radius:0}
.all .deck{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr));gap:16px;overflow:visible;height:auto}
.all .card{aspect-ratio:9/16;height:auto;border-radius:18px;cursor:pointer}
.all .body{padding-bottom:9cqmin}
.all .prog,.all .ctl{display:none}
.all .back{display:inline-flex;align-items:center;min-height:44px;margin:0 0 16px;padding:0 18px;border-radius:99px;border:0;background:#fff;color:var(--ink);font-weight:700}
.bar-top{display:none}
.all .bar-top{max-width:1240px;margin:0 auto;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}
.bar-top h1{font-size:clamp(28px,4vw,44px);color:#fff;margin:8px 0 16px}
@media (max-width:600px){
.stage{padding:0}
.frame{height:100%;width:100%;aspect-ratio:auto;border-radius:0}
.all .stage{padding:16px 16px 40px}
}

/* 3D pass: extruded type, keycap buttons and tiles, glass spheres, lit and shaded objects */
:root{--ex:#000}
.c-ink{--ex:#4d4d4d}.c-cobalt{--ex:#1a24b0}.c-sun{--ex:#c99a12}.c-blush{--ex:#d97ea0}.c-tomato{--ex:#b8361c}.c-wine{--ex:#140308}.c-paper{--ex:#cfc7b6}
.big{text-shadow:0 .45cqmin 0 var(--ex),0 .9cqmin 0 var(--ex),0 1.35cqmin 0 var(--ex),0 1.8cqmin 0 var(--ex),0 2.25cqmin 0 var(--ex),0 4.5cqmin 3.5cqmin #00000059}
.card h1{text-shadow:0 .35cqmin 0 var(--ex),0 .7cqmin 0 var(--ex),0 1.05cqmin 0 var(--ex),0 2.6cqmin 2.4cqmin #00000040}
.btn{--bx:#000;box-shadow:inset 0 1.5px 0 #ffffff33,0 .9cqmin 0 var(--bx),0 2.2cqmin 3cqmin -1cqmin #00000073;transition:transform .14s var(--ease-out),box-shadow .14s var(--ease-out)}
.c-ink .btn,.c-cobalt .btn,.c-wine .btn{--bx:#a9a9a9;box-shadow:inset 0 -1.5px 0 #00000014,0 .9cqmin 0 var(--bx),0 2.2cqmin 3cqmin -1cqmin #00000073}
.btn.ghost{--bx:color-mix(in srgb,currentColor 40%,transparent);box-shadow:inset 0 0 0 2px currentColor,0 .9cqmin 0 var(--bx)}
.btn:active{transform:translateY(.8cqmin);box-shadow:0 .1cqmin 0 var(--bx),0 .6cqmin 1.2cqmin -.6cqmin #0006}
.btn.ghost:active{box-shadow:inset 0 0 0 2px currentColor,0 .1cqmin 0 var(--bx)}
.ports .btn[aria-pressed=true]{--bx:#1a24b0;color:#fff;box-shadow:inset 0 1.5px 0 #ffffff40,0 .9cqmin 0 var(--bx),0 2.2cqmin 3cqmin -1cqmin #00000073}
.btn:disabled{opacity:.6}
.dots button{background:radial-gradient(circle at 34% 30%,#fff 0 7%,var(--c) 40%,color-mix(in srgb,var(--c) 58%,#000) 100%);box-shadow:0 .45cqmin .7cqmin #00000059}
.dots button.sel{box-shadow:0 0 0 .6cqmin var(--cobalt),0 0 0 1.2cqmin #fff,0 1cqmin 1.4cqmin #0006}
.key b{background-image:radial-gradient(circle at 34% 30%,#ffffffd9 0 14%,transparent 46%),radial-gradient(circle at 62% 72%,#00000059,transparent 70%)!important;box-shadow:0 .3cqmin .5cqmin #00000059}
.ch .tr{box-shadow:inset 0 1cqmin 1.4cqmin #00000047,inset 0 -1px 0 #ffffff80}
.ch .tr i{background:linear-gradient(90deg,#000,#4a4a4a 38%,#141414 72%,#000)}
.ch.on .tr i{background:linear-gradient(90deg,#9e2c14,#ff8a6a 36%,#ff5a36 70%,#9e2c14)}
.ch .tr i::after{background:linear-gradient(#fff,#e2ddd0 55%,#c9c2b2);box-shadow:0 .8cqmin 0 #8f897a,0 1.8cqmin 2cqmin -.4cqmin #00000080}
.art{box-shadow:0 0 0 1px #ffffff1f,0 5cqmin 6cqmin -2cqmin #000}
.art::after{content:"";position:absolute;inset:0;background:linear-gradient(160deg,#ffffff59,transparent 38%,transparent 70%,#0000003d);pointer-events:none}
.art .q{text-shadow:0 .6cqmin 0 #00000038,0 1.2cqmin 0 #00000038,0 1.8cqmin 0 #00000038,0 2.4cqmin 0 #00000038}
.ib.main{box-shadow:inset 0 -1.5px 0 #00000014,0 .9cqmin 0 #9a9a9a,0 2.4cqmin 3cqmin -1cqmin #000;transition:transform .14s var(--ease-out),box-shadow .14s var(--ease-out)}
.ib.main:active{transform:translateY(.8cqmin);box-shadow:0 .1cqmin 0 #9a9a9a}
.fr{background:linear-gradient(150deg,#e0ad62,#a26a2f 40%,#6a4218);box-shadow:inset 0 0 0 .5cqmin #f3c88330,0 .9cqmin 0 #4a2c10,0 2.6cqmin 3cqmin -1cqmin #00000080}
.fr span{box-shadow:inset 0 1cqmin 1.4cqmin #00000052}
.fr.on{transform:translateY(-2.4cqmin) rotate(-2deg)}
.placard{box-shadow:inset 0 -1px 0 #0000000f,0 1cqmin 0 #d48fab,0 3.4cqmin 4cqmin -1cqmin #00000059}
.sheet3d{background:linear-gradient(90deg,#efe9dc,#fffdf8 8%,#fffdf8 92%,#ece5d6);padding:4cqmin 4cqmin 5cqmin;transform:rotate(-1.6deg);box-shadow:0 .8cqmin 0 #d8d0bf,0 4cqmin 5cqmin -2cqmin #00000059}
.rec{box-shadow:0 1cqmin 0 #00000047,0 3.4cqmin 5cqmin -1cqmin #000000a6}
.rec::after{content:"";position:absolute;inset:0;background:linear-gradient(135deg,#ffffff4d,transparent 42%,#0000002e);pointer-events:none}
.coinbtn svg{aspect-ratio:240/250}
#org [data-tap] rect.x3{stroke:none!important}
[data-tap]:focus{outline:none}
[data-tap]:focus-visible{outline:2px solid var(--sky);outline-offset:2px}
#org [data-tap]{transition:transform .2s var(--ease-out)}
#org [data-tap].on{transform:translateY(-3px)}
.mo{--tc:color-mix(in srgb,var(--tomato) var(--heat),#fff);background:linear-gradient(180deg,color-mix(in srgb,#fff 24%,var(--tc)),var(--tc));box-shadow:inset 0 .5cqmin 0 #ffffff66,0 1.1cqmin 0 color-mix(in srgb,var(--tc) 68%,#000),0 2.6cqmin 2.8cqmin -1cqmin #00000059}
.mo.zero{background:transparent;box-shadow:inset 0 0 0 .5cqmin #14141433}
.mo.top{background:linear-gradient(180deg,#3d3d3d,#141414);box-shadow:inset 0 .5cqmin 0 #ffffff33,0 1.1cqmin 0 #000,0 2.6cqmin 2.8cqmin -1cqmin #00000080}
.mo.on{transform:translateY(-1cqmin);outline:.7cqmin solid var(--ink);outline-offset:.5cqmin;box-shadow:inset 0 .5cqmin 0 #ffffff66,0 1.1cqmin 0 color-mix(in srgb,var(--tc) 68%,#000),0 3.6cqmin 3cqmin -1cqmin #00000073}
.mo.top.on{outline-color:var(--tomato);box-shadow:inset 0 .5cqmin 0 #ffffff33,0 1.1cqmin 0 #000,0 3.6cqmin 3cqmin -1cqmin #00000080}
.mo:active{transform:translateY(.6cqmin)}
.receipt{background:linear-gradient(90deg,#efe9dc,#fffdf7 7%,#fffdf7 93%,#ebe5d8);box-shadow:0 3cqmin 4cqmin -1.6cqmin #0000006b}
.said{box-shadow:inset 0 1cqmin 0 #ffffff59,0 1.2cqmin 0 #d4789c,0 3.6cqmin 4cqmin -1cqmin #00000073}
.chips span{--sd:#bdb5a3;box-shadow:inset 0 .6cqmin 0 #ffffff99,0 1.1cqmin 0 var(--sd),0 2.6cqmin 3cqmin -1cqmin #00000066}
.chips span:nth-child(2n){--sd:#b8860b}
.chips span:nth-child(3n){--sd:#000;box-shadow:inset 0 .6cqmin 0 #ffffff26,0 1.1cqmin 0 #000,0 2.6cqmin 3cqmin -1cqmin #00000066}
.chips span.hit{transform:rotate(var(--r)) translateY(-1.2cqmin);box-shadow:inset 0 .6cqmin 0 #ffffff99,0 2.2cqmin 0 var(--sd),0 0 0 .8cqmin #fff}
.chips span.win{transform:rotate(var(--r)) translateY(-1.6cqmin) scale(1.1);box-shadow:inset 0 .6cqmin 0 #ffffff99,0 2.4cqmin 0 var(--sd),0 0 0 .9cqmin var(--ink),0 4cqmin 4cqmin -1cqmin #0006}
</style>
</head>
<body class="story">
<svg class="defs" aria-hidden="true" width="0" height="0" style="position:absolute;width:0;height:0;overflow:hidden"><defs>
<linearGradient id="lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="cyl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".38"/><stop offset=".2" stop-color="#fff" stop-opacity="0"/><stop offset=".33" stop-color="#fff" stop-opacity=".6"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset=".8" stop-color="#000" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".42"/></linearGradient>
<radialGradient id="goldsh" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".35" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient>
</defs></svg>
<main class="stage">
<div class="bar-top"><h1>Every card</h1><button class="back" id="back" type="button">Back to the story</button></div>
<div class="frame">
<div class="prog" id="prog" aria-hidden="true"></div>
<div class="deck" id="deck" role="region" aria-roledescription="carousel" aria-label="Wrapped" tabindex="0"></div>
<div class="ctl"><button type="button" id="all">See all</button><span class="nav"><button type="button" id="prev" aria-label="Previous card">&#8592;</button><button type="button" id="next" aria-label="Next card">&#8594;</button></span></div>
</div>
</main>
<script id="wrapped-data" type="application/json">
__WRAPPED_DATA__
</script>
<script>
{
const $=id=>document.getElementById(id);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const arr=x=>Array.isArray(x)?x:[];
let D;
try{D=JSON.parse($("wrapped-data").textContent)}catch(err){document.querySelector(".stage").innerHTML='<p style="color:#fff;font:16px/1.5 system-ui;max-width:32em;padding:24px">This Wrapped could not load its data. The JSON block near the end of the file has a syntax error.</p>';throw err}
const reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;
const body=document.body,deck=$("deck");
const NAME=D.name||"You",YEAR=D.year||new Date().getFullYear(),AI=D.assistant||"AI";
const MONTHS=["January","February","March","April","May","June","July","August","September","October","November","December"];
const resets=new Map();
const onReset=(card,fn)=>{resets.set(card,fn);fn()};
const replayAnim=(el,cls)=>{el.classList.remove(cls);void el.offsetWidth;el.classList.add(cls)};
const swap=(el,html)=>{el.innerHTML=html;if(!reduce)replayAnim(el,"swap")};
const q=(el,s)=>el.querySelector(s);

/* drawn pieces */
const BUBBLES=`<svg viewBox="0 0 300 260" aria-hidden="true">
<g transform="rotate(-8 150 130)"><g class="bub" style="--k:0"><rect x="34" y="40" width="170" height="74" rx="26" fill="#ff5a36"/><path d="M60 110 l-6 26 l30 -24z" fill="#ff5a36"/><circle class="tdot" style="--k:0" cx="88" cy="77" r="7" fill="#141414"/><circle class="tdot" style="--k:1" cx="114" cy="77" r="7" fill="#141414"/><circle class="tdot" style="--k:2" cx="140" cy="77" r="7" fill="#141414"/></g></g>
<g transform="rotate(6 150 130)"><g class="bub" style="--k:1"><rect x="110" y="96" width="160" height="70" rx="26" fill="#ffcf3a"/><path d="M244 160 l8 24 l-30 -20z" fill="#ffcf3a"/><rect x="138" y="124" width="92" height="12" rx="6" fill="#141414"/></g></g>
<g transform="rotate(-3 150 130)"><g class="bub" style="--k:2"><rect x="40" y="160" width="140" height="62" rx="24" fill="#ffb3d1"/><path d="M64 216 l-8 24 l30 -22z" fill="#ffb3d1"/><rect x="66" y="186" width="70" height="12" rx="6" fill="#141414"/></g></g>
<g transform="rotate(10 233 41)"><g class="bub" style="--k:3"><rect x="196" y="14" width="74" height="54" rx="20" fill="#2f3cff"/></g></g></svg>`;
/* gallery icons, 40x40 */
const ICONS={
 book:'<rect x="8" y="7" width="24" height="27" rx="2" fill="#141414"/><rect x="11" y="10" width="18" height="21" fill="#f5f2ea"/><rect x="14" y="14" width="12" height="2" fill="#141414"/><rect x="14" y="19" width="9" height="2" fill="#141414"/>',
 paper:'<rect x="6" y="9" width="28" height="23" rx="1" fill="#141414"/><rect x="9" y="12" width="22" height="4" fill="#f5f2ea"/><rect x="9" y="19" width="10" height="10" fill="#ff5a36"/><rect x="21" y="19" width="10" height="2" fill="#f5f2ea"/><rect x="21" y="23" width="10" height="2" fill="#f5f2ea"/><rect x="21" y="27" width="7" height="2" fill="#f5f2ea"/>',
 shirt:'<path d="M14 7l6 4 6-4 8 6-4 6-3-2v16H13V17l-3 2-4-6z" fill="#141414"/><path d="M20 11v24" stroke="#f5f2ea" stroke-width="1.5"/>',
 bottle:'<rect x="17" y="6" width="6" height="6" rx="1" fill="#141414"/><rect x="11" y="12" width="18" height="22" rx="4" fill="#141414"/><rect x="14" y="20" width="12" height="7" fill="#ffb3d1"/>',
 glass:'<path d="M12 7h16c0 9-3 14-8 14s-8-5-8-14z" fill="#141414"/><path d="M13 11h14c-.5 5-3 7.5-7 7.5s-6.5-2.5-7-7.5z" fill="#c2264b"/><rect x="19" y="21" width="2" height="9" fill="#141414"/><rect x="14" y="30" width="12" height="3" rx="1.5" fill="#141414"/>',
 cup:'<path d="M9 13h18v11a8 8 0 0 1-8 8h-2a8 8 0 0 1-8-8z" fill="#141414"/><path d="M27 16h3a4 4 0 0 1 0 8h-3" stroke="#141414" stroke-width="3" fill="none"/><path d="M14 6c0 2 2 2 2 4M20 6c0 2 2 2 2 4" stroke="#141414" stroke-width="2" fill="none"/>',
 shoe:'<path d="M6 26c0-6 2-12 4-14l6 2 4 5 12 4c3 1 4 3 4 5v2H6z" fill="#141414"/><rect x="6" y="28" width="30" height="4" rx="1" fill="#ff5a36"/>',
 camera:'<rect x="6" y="12" width="28" height="19" rx="3" fill="#141414"/><rect x="14" y="8" width="10" height="5" rx="1" fill="#141414"/><circle cx="20" cy="21" r="6" fill="#f5f2ea"/><circle cx="20" cy="21" r="3" fill="#141414"/>',
 note:'<path d="M16 8l14-3v20" stroke="#141414" stroke-width="3" fill="none"/><path d="M16 8v20" stroke="#141414" stroke-width="3"/><circle cx="12" cy="28" r="5" fill="#141414"/><circle cx="26" cy="25" r="5" fill="#141414"/>',
 pot:'<rect x="8" y="16" width="24" height="16" rx="3" fill="#141414"/><rect x="5" y="16" width="30" height="3" rx="1.5" fill="#141414"/><rect x="16" y="11" width="8" height="4" rx="2" fill="#141414"/><path d="M14 8c0-2 2-2 2-4M24 8c0-2 2-2 2-4" stroke="#141414" stroke-width="2" fill="none"/>',
 ball:'<circle cx="20" cy="20" r="13" fill="#141414"/><path d="M20 12l6 4-2 7h-8l-2-7z" fill="#f5f2ea"/>',
 chip:'<rect x="10" y="10" width="20" height="20" rx="2" fill="#141414"/><rect x="15" y="15" width="10" height="10" fill="#ff5a36"/><path d="M14 6v4M20 6v4M26 6v4M14 30v4M20 30v4M26 30v4M6 14h4M6 20h4M6 26h4M30 14h4M30 20h4M30 26h4" stroke="#141414" stroke-width="2"/>'};
/* record-cover icons, 100x100 */
const ART={
 coin:'<circle cx="50" cy="44" r="26" fill="#f2c14e"/><path d="M38 30h24v16c0 10-6 15-12 18-6-3-12-8-12-18z" fill="#141414"/><ellipse cx="50" cy="42" rx="5" ry="7" fill="#f2c14e"/>',
 paper:'<rect x="24" y="26" width="52" height="40" fill="#fff"/><rect x="30" y="32" width="40" height="6" fill="#141414"/><rect x="30" y="44" width="18" height="16" fill="#ff5a36"/><rect x="52" y="44" width="18" height="3" fill="#141414"/><rect x="52" y="51" width="18" height="3" fill="#141414"/>',
 bag:'<path d="M30 34h40l-4 38H34z" fill="#141414"/><path d="M40 34v-6a10 10 0 0 1 20 0v6" stroke="#141414" stroke-width="4" fill="none"/>',
 chart:'<path d="M16 66l18-14 14 8 18-22 18-8" stroke="#fff" stroke-width="5" fill="none" stroke-linejoin="round"/><circle cx="84" cy="30" r="5" fill="#ffcf3a"/>',
 tree:'<rect x="46" y="18" width="8" height="34" fill="#141414"/><circle cx="50" cy="22" r="14" fill="#141414"/><path d="M50 52c-6 8-14 10-22 14M50 52c0 8 0 12 0 18M50 52c6 8 14 10 22 14" stroke="#141414" stroke-width="4" fill="none" stroke-linecap="round"/>',
 bubble:'<path d="M24 24h52a8 8 0 0 1 8 8v24a8 8 0 0 1-8 8H44l-14 10 3-10h-9a8 8 0 0 1-8-8V32a8 8 0 0 1 8-8z" fill="#141414"/><circle cx="38" cy="44" r="4" fill="#fff"/><circle cx="50" cy="44" r="4" fill="#fff"/><circle cx="62" cy="44" r="4" fill="#fff"/>',
 code:'<path d="M38 30L22 46l16 16M62 30l16 16-16 16" stroke="#141414" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M54 26L46 66" stroke="#141414" stroke-width="5" stroke-linecap="round"/>',
 spark:'<path d="M50 16l7 22 22 7-22 7-7 22-7-22-22-7 22-7z" fill="#141414"/>',
 heart:'<path d="M50 72S22 56 22 38a14 14 0 0 1 28-4 14 14 0 0 1 28 4c0 18-28 34-28 34z" fill="#141414"/>',
 home:'<path d="M22 46L50 22l28 24v28H22z" fill="#141414"/><rect x="44" y="54" width="12" height="20" fill="#fff"/>'};
const GC=["#ffb3d1","#ffcf3a","#f5f2ea","#ff5a36","#8fd3ff"];
const ARTBG=["#141414","#f5f2ea","#ffcf3a","#2f3cff","#ffb3d1"],ARTFG=["#f2c14e","#141414","#141414","#fff","#141414"];
const TRACKBG=["#ff5a36","#ffcf3a","#8fd3ff","#ffb3d1","#f5f2ea"];

/* card registry */
const list=[];
const add=(type,color,html,init)=>list.push({type,color,html,init});
const G=arr(D.genres).slice(0,5);

/* 1 cover */
add("cover","c-ink",`<h1 class="anim" style="--i:0">${esc(D.cover?.title||`${NAME}, we need to talk about your ${YEAR}.`)}</h1>
<div class="pic anim" style="--i:1">${BUBBLES}</div>
<p class="anim" style="--i:2">${esc(D.cover?.line||"")} Tap the right side to start.</p>`);

/* 2 total + dots */
if(+D.total){const dots=arr(D.dots);
 add("total","c-cobalt",`<div class="anim" style="--i:0"><div class="big" data-count="${+D.total}">${+D.total}</div><h2 style="margin-top:2cqmin">chats this year.${dots.length?" Each dot is one of them.":""}</h2></div>
${dots.length?`<div class="pic anim" style="--i:1"><div class="dots" aria-label="One dot per chat"></div></div><div class="cap anim" style="--i:2" aria-live="polite"></div>`:""}
${G.length?`<div class="key anim" style="--i:3">${G.map((g,i)=>`<span><b style="background:${GC[i]}"></b>${esc(g.name)} ${+g.count||0}</span>`).join("")}</div>`:""}
${D.totalNote?`<p class="sm anim" style="--i:4">${esc(D.totalNote)}</p>`:""}`,card=>{
  const el=q(card,".dots");if(!el)return;const cap=q(card,".cap");
  el.style.gridTemplateColumns=`repeat(${Math.max(10,Math.ceil(Math.sqrt(dots.length*1.6)))},minmax(0,1fr))`;
  el.innerHTML=dots.map((d,k)=>`<button type="button" style="--c:${GC[+d[2]||0]};--k:${Math.min(k,240)}" data-i="${k}" aria-label="${esc(d[0]+": "+(d[1]||"private"))}"></button>`).join("");
  el.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;q(el,".sel")?.classList.remove("sel");b.classList.add("sel");el.classList.add("picked");const d=dots[+b.dataset.i];cap.textContent=`${d[0]}: ${d[1]||"A private one. Moving on."}`});
  onReset(card,()=>{q(el,".sel")?.classList.remove("sel");el.classList.remove("picked");cap.textContent="Tap any dot to see what we talked about."})})}

/* chat-thread helper */
const thread=(card,box,btn,msgs,labels)=>{
 let n=0,timer=0;
 const bubble=m=>`<div class="bb ${m[0]==="me"?"me":"you"} new">${esc(m[1])}${m[2]?`<small>${esc(m[2])}</small>`:""}</div>`;
 const label=()=>{btn.textContent=n>=msgs.length?labels[2]:msgs[n][0]==="me"?labels[0]:labels[1]};
 const show=()=>{box.insertAdjacentHTML("beforeend",bubble(msgs[n++]));label()};
 const reset=()=>{clearTimeout(timer);btn.disabled=false;box.innerHTML="";n=0;show()};
 btn.addEventListener("click",()=>{clearTimeout(timer);if(n>=msgs.length){reset();return}
  if(msgs[n][0]==="me"&&!reduce){box.insertAdjacentHTML("beforeend",`<div class="bb me typing new" aria-label="typing"><i></i><i></i><i></i></div>`);btn.disabled=true;
   timer=setTimeout(()=>{q(box,".typing")?.remove();btn.disabled=false;show()},650)}else show()});
 onReset(card,reset)};

/* 3 first question */
if(D.firstQuestion?.topic){const f=D.firstQuestion,msgs=arr(f.thread).filter(m=>Array.isArray(m)&&m[1]);
 add("first","c-paper",`<div class="anim" style="--i:0"><h2>Your first question of ${YEAR} was about ${esc(f.topic)}.</h2>${f.when?`<p style="margin-top:2cqmin">${esc(f.when)}</p>`:""}</div>
${msgs.length?`<div class="pic anim" style="--i:1"><div class="thread" aria-live="polite"></div></div>${msgs.length>1?`<div class="row-btns anim" style="--i:2"><button class="btn" type="button">See my answer</button></div>`:""}`:""}`,card=>{
  const box=q(card,".thread");if(!box)return;const btn=q(card,".btn");
  if(btn)thread(card,box,btn,msgs,["See my answer","Keep reading","Replay it"]);else box.innerHTML=`<div class="bb you">${esc(msgs[0][1])}</div>`})}

/* 4 genres mixer */
if(G.length>=2){const mx=Math.max(...G.map(g=>+g.count||0))||1,runner=G[1];
 add("genres","c-sun",`<div class="anim" style="--i:0"><h2>Your top genre was ${esc(String(G[0].name).toLowerCase())}.</h2>${D.genreQuip?`<p style="margin-top:2cqmin">${esc(D.genreQuip)}</p>`:""}</div>
<div class="pic anim" style="--i:1"><div class="mixer" id="mixer" style="grid-template-columns:repeat(${G.length},minmax(0,1fr))">${G.map((g,i)=>`<button class="ch" type="button" data-i="${i}" aria-label="${esc(g.name)}, ${+g.count} chats"><b>${+g.count||0}</b><span class="tr"><i style="--h:${((+g.count||0)/mx*100).toFixed(1)}%;--k:${i}"></i></span><span class="nm">${esc(g.short||g.name)}</span></button>`).join("")}</div></div>
<p class="anim mixcap" style="--i:2" aria-live="polite"></p>`,card=>{
  const m=q(card,".mixer"),cap=q(card,".mixcap");
  const solo=i=>{m.querySelectorAll(".ch").forEach((c,j)=>c.classList.toggle("on",j===i));m.classList.toggle("solo",i>=0);
   swap(cap,i<0?`<span class="hint" style="font-size:inherit">Tap a channel to solo it.</span>`:`<b>${esc(G[i].name)}: ${+G[i].count} chats.</b>${G[i].example?` Like “${esc(G[i].example)}”`:""}`)};
  m.addEventListener("click",e=>{const c=e.target.closest(".ch");if(c)solo(+c.dataset.i)});
  onReset(card,()=>solo(-1))})}

/* 5 on repeat */
const TR=arr(D.topQuestions).filter(t=>t&&t.q).slice(0,5);
if(TR.length){
 add("repeat","c-ink",`<h2 class="anim" style="--i:0">On repeat: the questions you asked most.</h2>
<div class="pic anim" style="--i:1"><div class="player">
<div class="art"><span class="rk">#1</span><span class="q">?</span><span class="eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span></div>
<div class="pt"><strong class="ptt"></strong><span class="ppl"></span></div>
<div class="lyr"></div>
<div class="pbar" aria-hidden="true"><i class="pfill"></i></div>
<div class="pctl"><button class="ib pprev" type="button" aria-label="Previous question"><svg viewBox="0 0 24 24"><path d="M6 5h2.5v14H6zM20 5v14L9 12z"/></svg></button><button class="ib main pplay" type="button" aria-label="Play"><svg viewBox="0 0 24 24" class="picon"><path d="M7 4.5v15L20 12z"/></svg></button><button class="ib pnext" type="button" aria-label="Next question"><svg viewBox="0 0 24 24"><path d="M15.5 5H18v14h-2.5zM4 5v14l11-7z"/></svg></button></div>
</div></div>`,card=>{
  const pl=q(card,".player"),pf=q(card,".pfill");let tr=0,playing=false;
  const PLAY='<path d="M7 4.5v15L20 12z"/>',PAUSE='<path d="M6.5 4.5h4v15h-4zM13.5 4.5h4v15h-4z"/>';
  const set=(i,anim)=>{tr=(i+TR.length)%TR.length;const t=TR[tr];q(card,".rk").textContent="#"+(tr+1);q(card,".art").style.background=TRACKBG[tr%5];
   q(card,".ptt").textContent=t.q;q(card,".ppl").textContent=(+t.plays||0)+" plays";q(card,".lyr").textContent=t.example?`“${t.example}”`:`${NAME} ft. ${AI}`;
   if(anim&&!reduce){replayAnim(q(card,".ptt"),"swap");replayAnim(q(card,".lyr"),"swap")}
   if(playing){pf.style.animation="none";void pf.offsetWidth;pf.style.animation=""}};
  const setPlay=p=>{playing=p;pl.classList.toggle("playing",p);q(card,".picon").innerHTML=p?PAUSE:PLAY;q(card,".pplay").setAttribute("aria-label",p?"Pause":"Play")};
  q(card,".pplay").addEventListener("click",()=>setPlay(!playing));
  q(card,".pprev").addEventListener("click",()=>set(tr-1,true));
  q(card,".pnext").addEventListener("click",()=>set(tr+1,true));
  pf.addEventListener("animationend",()=>{if(playing)set(tr+1,true)});
  onReset(card,()=>{setPlay(false);set(0,false)})})}

/* 6 personality gallery */
const P=D.personality,PCS=arr(P?.pieces).slice(0,5);
if(P?.name){
 add("personality","c-blush",`<div class="anim" style="--i:0"><h2>Your ${esc(AI)} personality: ${esc(P.name)}.</h2>${P.line?`<p style="margin-top:2cqmin">${esc(P.line)}</p>`:""}</div>
${PCS.length?`<div class="pic anim" style="--i:1"><div class="wall"><div class="frames" style="grid-template-columns:repeat(${Math.max(PCS.length,3)},minmax(0,1fr))">${PCS.map((p,i)=>`<button class="fr" type="button" data-i="${i}" style="--k:${i}" aria-label="${esc(p.label||p.title)}"><span><svg viewBox="0 0 40 40" aria-hidden="true">${ICONS[p.icon]||ICONS.book}</svg></span></button>`).join("")}</div><div class="placard" aria-live="polite"></div></div></div>`:""}`,card=>{
  const fr=q(card,".frames");if(!fr)return;const pc=q(card,".placard");
  const pick=i=>{fr.querySelectorAll(".fr").forEach((f,j)=>f.classList.toggle("on",j===i));
   swap(pc,i<0?`<strong>${esc(P.name)}, ${YEAR}</strong><span><em>Medium:</em> ${esc(P.medium||"taste, applied to everything.")}</span><span class="hint">Tap a frame to read its label.</span>`
   :`<strong>${esc(PCS[i].title)}</strong><span><em>Medium:</em> ${esc(PCS[i].medium||"")}</span><span>${esc(PCS[i].note||"")}</span>`)};
  fr.addEventListener("click",e=>{const f=e.target.closest(".fr");if(f)pick(+f.dataset.i)});
  onReset(card,()=>pick(-1))})}

/* 7 collection shelf */
const C=D.collection;
if(C&&+C.count&&arr(C.items).length){const kind=C.kind==="books"?"books":"bottles",items=arr(C.items);
 add("collection","c-wine",`<div class="anim" style="--i:0"><div class="big" style="color:var(--gold);--ex:#7a4f10" data-count="${+C.count}">${+C.count}</div><h2 style="margin-top:2cqmin">${esc(C.label||"things in your collection.")}</h2></div>
<div class="pic anim" style="--i:1"><svg id="bottles" viewBox="0 0 330 240" aria-label="${+C.count} items. Tap one."></svg></div>
<div class="tag anim" style="--i:2" aria-live="polite"></div>
${C.note?`<p class="sm anim" style="--i:3">${esc(C.note)}</p>`:""}`,card=>{
  let seed=20261202;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
  const glass=["#e8902a","#c2264b","#f2c14e","#d9e6e8","#8a5a3c","#ff8f6b"];
  const total=Math.min(+C.count,36),rows=[Math.ceil(total/3),Math.ceil((total-Math.ceil(total/3))/2)];rows.push(total-rows[0]-rows[1]);
  let b="",n=0;
  rows.forEach((count,r)=>{const shelfY=78+r*78;b+=`<rect x="4" y="${shelfY}" width="322" height="3" fill="#a3485a"/><rect x="4" y="${shelfY+3}" width="322" height="6" fill="#5c1828"/>`;if(!count)return;const step=316/count;
   for(let j=0;j<count;j++){const cx=10+step*(j+.5),it=items[n%items.length],c=glass[Math.floor(rnd()*glass.length)];
    let shape;
    if(kind==="books"){const h=40+rnd()*22,w=Math.min(step*.8,10+rnd()*8),t=shelfY-h;shape=`<rect x="${cx-w/2}" y="${t}" width="${w}" height="${h}" rx="1.5" fill="${c}"/><rect x="${cx-w/2}" y="${t}" width="${w}" height="${h}" rx="1.5" fill="url(#cyl)"/><rect x="${cx-w/2+1.5}" y="${t+8}" width="${w-3}" height="3" fill="#141414" opacity=".5"/><rect x="${cx-w/2+1.5}" y="${t+h-12}" width="${w-3}" height="3" fill="#141414" opacity=".5"/>`}
    else{const h=34+rnd()*26,w=Math.min(step*.85,12+rnd()*8),neck=3+rnd()*2.5,nh=8+rnd()*10,top=shelfY-h;
     const bp=`M${cx-w/2} ${shelfY} V${top+nh+6} Q${cx-w/2} ${top+nh} ${cx-neck} ${top+nh-2} V${top} H${cx+neck} V${top+nh-2} Q${cx+w/2} ${top+nh} ${cx+w/2} ${top+nh+6} V${shelfY}Z`;
     shape=`<path d="${bp}" fill="${c}"/><path d="${bp}" fill="url(#cyl)"/><rect x="${cx-neck-.5}" y="${top-3}" width="${neck*2+1}" height="4" rx="1" fill="#141414"/><rect x="${cx-w/2+2}" y="${top+nh+10+rnd()*8}" width="${w-4}" height="${8+rnd()*6}" fill="#f5f2ea" opacity=".85"/>`}
    b+=`<g class="btl" style="--k:${n}" data-tap="${n%items.length}" role="button" tabindex="0" aria-label="${esc(it[0])}"><ellipse cx="${cx}" cy="${shelfY+.5}" rx="${step*.4}" ry="2" fill="#000" opacity=".5"/>${shape}<rect x="${cx-step/2}" y="${shelfY-64}" width="${step}" height="64" fill="transparent"/></g>`;n++}});
  const sv=q(card,"svg"),tag=q(card,".tag");sv.innerHTML=b;
  sv.addEventListener("click",e=>{const g=e.target.closest("[data-tap]");if(!g)return;q(sv,".sel")?.classList.remove("sel");g.classList.add("sel");const it=items[+g.dataset.tap];swap(tag,`${esc(it[0])}. <span>${esc(it[1]||"")}</span>`)});
  onReset(card,()=>{q(sv,".sel")?.classList.remove("sel");tag.innerHTML=`<span>${esc(C.hint||"Tap one to pull it off the shelf.")}</span>`})})}

/* 8 verdicts */
const V=D.verdicts,VI=arr(V?.items).filter(v=>v&&v.name).slice(0,6);
if(VI.length){const box=V.object==="box";
 const shapeD=box?"M14 40h82v206a6 6 0 0 1-6 6H20a6 6 0 0 1-6-6z":"M42 6h26v58c0 16 30 26 30 52v132a6 6 0 0 1-6 6H18a6 6 0 0 1-6-6V116c0-26 30-36 30-52z";
 add("verdicts","c-tomato",`<h2 class="anim" style="--i:0">${esc(V.title||"Your verdicts.")}</h2>
<div class="pic anim" style="--i:1"><div class="som">
<div class="wb"><svg viewBox="0 0 110 260" aria-hidden="true"><ellipse cx="55" cy="255" rx="44" ry="4" fill="#000" opacity=".35"/><path class="gl" d="${shapeD}" fill="#5a0f22"/><path d="${shapeD}" fill="url(#cyl)"/>${box?'<path d="M10 28h90v14H10z" fill="#141414"/>':'<rect x="42" y="2" width="26" height="22" rx="3" fill="#141414"/>'}<rect x="16" y="140" width="78" height="66" rx="3" fill="#fffdf7"/><text class="mono" x="55" y="172" text-anchor="middle" font-family="Archivo,sans-serif" font-weight="900" font-size="18" fill="#141414"></text><text class="sub" x="55" y="194" text-anchor="middle" font-family="Archivo,sans-serif" font-weight="600" font-size="10" fill="#141414"></text></svg></div>
<div class="wside"><span class="hint wcount"></span><strong class="wname"></strong><span class="stamp"></span><span class="wnote"></span></div>
</div></div>
<div class="row-btns anim" style="--i:2"><button class="btn" type="button">Get my verdict</button></div>`,card=>{
  let wi=0,shown=false;const go=q(card,".btn"),st=q(card,".stamp");
  const show=()=>{const w=VI[wi];q(card,".gl").setAttribute("fill",w.color||"#5a0f22");q(card,".mono").textContent=(w.mono||w.name.slice(0,2)).slice(0,4).toUpperCase();q(card,".sub").textContent=(w.sub||"").toUpperCase().slice(0,14);
   q(card,".wcount").textContent=`${V.unit||"Pick"} ${wi+1} of ${VI.length}`;swap(q(card,".wname"),esc(w.name));st.textContent=w.verdict||"";st.classList.remove("on");q(card,".wnote").textContent="";shown=false;go.textContent="Get my verdict"};
  go.addEventListener("click",()=>{if(!shown){shown=true;replayAnim(st,"on");q(card,".wnote").textContent=VI[wi].note||"";go.textContent=wi<VI.length-1?"Next one":"Start over"}else{wi=(wi+1)%VI.length;show()}});
  onReset(card,()=>{wi=0;show()})})}

/* 9 publication */
const PB=D.publication,ED=arr(PB?.editions).filter(e=>Array.isArray(e)&&e[0]);
if(PB?.masthead&&ED.length){
 add("publication","c-paper",`<h2 class="anim" style="--i:0">${esc(PB.title||"You started your own publication.")}</h2>
<div class="pic anim" style="--i:1"><div style="width:100%" class="sheet3d"><div class="paper-head"><div class="mast">${esc(PB.masthead)}</div><div class="date"><span>${esc(PB.place||"")}</span><span>${esc(PB.dateline||"Special edition")}</span><span class="edno">No. 1</span></div></div>
<div class="ed"><div class="hed"></div><div class="dek"></div></div><div class="cols" aria-hidden="true"></div></div></div>
<div class="row-btns anim" style="--i:2">${ED.length>1?'<button class="btn" type="button">Next edition</button>':""}${PB.hint?`<span class="hint">${esc(PB.hint)}</span>`:""}</div>`,card=>{
  let ei=0,ci=0;const ed=q(card,".ed");
  const col=(m,r)=>Array.from({length:m},(_,j)=>`<i style="--k:${ci++}" class="${j===0&&r?"r":""}"></i>`).join("");
  q(card,".cols").innerHTML=[col(5,1),col(6,0),col(6,0)].map(c=>`<div>${c}</div>`).join("");
  const show=anim=>{q(card,".hed").textContent=ED[ei][0];q(card,".dek").textContent=ED[ei][1]||"";q(card,".edno").textContent="No. "+(ei+1);if(anim&&!reduce)replayAnim(ed,"swap")};
  q(card,".btn")?.addEventListener("click",()=>{ei=(ei+1)%ED.length;show(true)});
  onReset(card,()=>{ei=0;show(false)})})}

/* 10 builds on vinyl */
const B=arr(D.builds).filter(b=>b&&b.name).slice(0,5);
if(B.length){
 add("builds","c-tomato",`<h2 class="anim" style="--i:0">Your top ${B.length>1?B.length+" builds":"build"}, on vinyl.</h2>
<div class="pic anim" style="--i:1"><div class="crate">${B.map((r,i)=>{const bg=r.color||ARTBG[i%5],fg=ARTFG[ARTBG.indexOf(bg)]??(["#141414","#2f3cff"].includes(bg)?"#fff":"#141414");return `<div class="rec" data-i="${i}" style="--k:${i}"><svg viewBox="0 0 100 100" aria-hidden="true"><rect width="100" height="100" fill="${esc(bg)}"/>${ART[r.icon]||ART.spark}<text x="8" y="92" font-family="Archivo,sans-serif" font-weight="800" font-size="9" fill="${fg}">${esc(r.name)}</text><text x="92" y="14" text-anchor="end" font-family="Archivo,sans-serif" font-weight="900" font-size="11" fill="${fg}">#${i+1}</text></svg></div>`}).join("")}</div></div>
<div class="liner anim" style="--i:2" aria-live="polite"></div>
${B.length>1?'<div class="row-btns anim" style="--i:3"><button class="btn" type="button">Next record</button></div>':""}`,card=>{
  const recs=[...card.querySelectorAll(".rec")];let ri=0;const go=q(card,".btn");
  const place=()=>{recs.forEach((el,i)=>{el.classList.remove("out");el.dataset.p=Math.min((i-ri+B.length)%B.length,4)});const r=B[ri];swap(q(card,".liner"),`<b>${ri+1}</b><span><strong>${esc(r.name)}</strong>${esc(r.line||"")}</span>`);if(go)go.textContent=ri<B.length-1?"Next record":"Back to #1"};
  go?.addEventListener("click",()=>{recs[ri].classList.add("out");ri=(ri+1)%B.length;setTimeout(place,reduce?0:180)});
  onReset(card,()=>{ri=0;place()})})}

/* 11 #1 build coin */
const TB=D.topBuild,FACTS=arr(TB?.facts).filter(Boolean);
if(TB?.name&&FACTS.length){
 add("coin","c-ink",`<h2 class="anim" style="--i:0">Your #1 build: ${esc(TB.name)}.</h2>
<div class="pic anim" style="--i:1"><button class="coinbtn" type="button" aria-label="Flip the coin for the next fact"><svg class="coinsvg" viewBox="0 0 240 250" aria-hidden="true"></svg></button></div>
<div class="fact anim" style="--i:2" aria-live="polite"><span class="hint fcount"></span><strong class="ftext"></strong></div>`,card=>{
  let c=`<circle cx="120" cy="134" r="112" fill="#8c6418"/><circle cx="120" cy="127" r="112" fill="#b8862a"/><circle cx="120" cy="120" r="112" fill="#f2c14e"/>`;
  for(let j=0;j<72;j++){const a=j/72*Math.PI*2;c+=`<line x1="${120+Math.cos(a)*104}" y1="${120+Math.sin(a)*104}" x2="${120+Math.cos(a)*112}" y2="${120+Math.sin(a)*112}" stroke="#b8862a" stroke-width="2"/>`}
  c+=`<circle cx="120" cy="120" r="92" fill="none" stroke="#b8862a" stroke-width="3"/><circle cx="120" cy="120" r="86" fill="#f6d06e"/><path d="M78 70 H162 V128 Q162 170 120 186 Q78 170 78 128Z" fill="#7a5512" transform="translate(0 6)"/><path d="M78 70 H162 V128 Q162 170 120 186 Q78 170 78 128Z" fill="#141414"/><ellipse cx="120" cy="118" rx="22" ry="29" fill="#f6d06e"/><circle cx="120" cy="120" r="112" fill="url(#goldsh)"/><path d="M48 92a76 76 0 0 1 70-52" stroke="#fff" stroke-width="7" stroke-linecap="round" fill="none" opacity=".6"/>`;
  const sv=q(card,".coinsvg");sv.innerHTML=c;let fi=0,spin=null;
  const show=anim=>{q(card,".fcount").textContent=`Fact ${fi+1} of ${FACTS.length}.${FACTS.length>1?" Tap the coin for the next one.":""}`;if(anim)swap(q(card,".ftext"),esc(FACTS[fi]));else q(card,".ftext").textContent=FACTS[fi]};
  q(card,".coinbtn").addEventListener("click",()=>{if(body.classList.contains("all"))return;fi=(fi+1)%FACTS.length;
   if(!reduce){if(spin)spin.cancel();spin=sv.animate([{transform:"rotateY(0deg)"},{transform:"rotateY(360deg)"}],{duration:650,easing:"cubic-bezier(0.23,1,0.32,1)"})}
   setTimeout(()=>show(true),reduce?0:160)});
  onReset(card,()=>{fi=0;show(false)})})}

/* 12 team chart */
const T=D.team;
if(T?.top&&T?.middle){const node=(k,x,y,w,h,fill,o,fs)=>o?`<g class="nd" style="--k:${k}" data-tap="${esc(o.label)}" role="button" tabindex="0" aria-label="${esc(o.label)}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${h/2}" fill="${fill}"/><text x="${x+w/2}" y="${y+h/2+(fs||16)*.36}" font-size="${fs||16}" fill="#141414">${esc(o.label)}</text></g>`:"";
 const nodes=[T.top,T.middle,T.left,T.right,T.base].filter(Boolean);
 add("team","c-cobalt",`<h2 class="anim" style="--i:0">${esc(T.title||"Your team this year.")}</h2>
<div class="pic anim" style="--i:1"><svg id="org" viewBox="0 0 300 236" font-family="Archivo,sans-serif" font-weight="700" text-anchor="middle">
<path class="ln" style="--k:0" pathLength="1" d="M150 52 V86" stroke="#fff" stroke-width="3" fill="none"/>
${T.left||T.right?`<path class="ln" style="--k:1" pathLength="1" d="M150 130 V150 ${T.left?"M80 150 V170 ":""}${T.right?"M220 150 V170 ":""}M${T.left?80:150} 150 H${T.right?220:150}" stroke="#fff" stroke-width="3" fill="none"/>`:""}
${node(0,95,14,110,38,"#fff",T.top)}${node(1,75,86,150,44,"#ffcf3a",T.middle)}${node(2,30,170,100,38,"#ffb3d1",T.left)}${node(2,170,170,100,38,"#ffb3d1",T.right)}${node(3,8,216,284,18,"#8fd3ff",T.base,11)}</svg></div>
<p class="who anim" style="--i:2" aria-live="polite"></p>`,card=>{
  const org=q(card,"#org"),who=q(card,".who");
  org.addEventListener("click",e=>{const g=e.target.closest("[data-tap]");if(!g)return;org.querySelectorAll("[data-tap]").forEach(x=>x.classList.toggle("on",x===g));const r=nodes.find(o=>o.label===g.dataset.tap);swap(who,`<b>${esc(r.label)}:</b> ${esc(r.role||"")}`)});
  onReset(card,()=>{org.querySelectorAll(".on").forEach(x=>x.classList.remove("on"));who.innerHTML='<span class="hint" style="font-size:inherit">Tap anyone on the chart to see their job.</span>'})})}

/* 13 busiest month calendar */
const MC=arr(D.months).map(n=>+n||0);
if(MC.length===12&&MC.some(Boolean)){const mx=Math.max(...MC),top=MC.indexOf(mx),notes=arr(D.monthNotes);
 add("months","c-paper",`<div class="anim" style="--i:0"><h2>Your busiest month was ${MONTHS[top]}.</h2><p style="margin-top:2cqmin">${esc(D.busiestMonthLine||`${mx} chats.`)}</p></div>
<div class="pic anim" style="--i:1"><div class="cal">${MC.map((m,i)=>`<button class="mo${m===0?" zero":""}${i===top?" top":""}" type="button" data-i="${i}" style="--k:${i};--heat:${Math.round(15+m/mx*85)}%" aria-label="${MONTHS[i]}, ${m} chats"><span>${MONTHS[i].slice(0,3)}</span><b>${m}</b></button>`).join("")}</div></div>
<p class="mcap anim" style="--i:2" aria-live="polite"></p>`,card=>{
  const cal=q(card,".cal"),cap=q(card,".mcap");
  const pick=i=>{cal.querySelectorAll(".mo").forEach((b,j)=>b.classList.toggle("on",j===i));swap(cap,`<b>${MONTHS[i]}: ${MC[i]} chat${MC[i]===1?"":"s"}.</b> ${esc(notes[i]||(MC[i]?"":"Radio silence."))}`)};
  cal.addEventListener("click",e=>{const b=e.target.closest(".mo");if(b)pick(+b.dataset.i)});
  onReset(card,()=>pick(top))})}

/* 14 busiest day receipt */
const BD=D.busiestDay,BI=arr(BD?.items).filter(x=>Array.isArray(x)&&x[0]).slice(0,7);
if(BD?.date&&BI.length){
 add("day","c-sun",`<div class="anim" style="--i:0"><h2>Your busiest day: ${esc(BD.date)}.</h2>${BD.line?`<p style="margin-top:2cqmin">${esc(BD.line)}</p>`:""}</div>
<div class="pic anim" style="--i:1"><button class="rcbtn" type="button" aria-label="Print the receipt again"><div class="receipt go">
<div class="rh">${esc((BD.store||AI+" Mart").toUpperCase())}<br>${esc((BD.stamp||BD.date).toUpperCase())}</div>
${BI.map(x=>`<div class="li"><span>${esc(String(x[0]).toUpperCase())}</span><span>${esc(String(x[1]||"").toUpperCase())}</span></div>`).join("")}
<div class="li tot"><span>TOTAL</span><span>${esc(String(BD.total||BI.length+" QUESTIONS").toUpperCase())}</span></div>
<div class="ty">THANK YOU, COME AGAIN</div></div></button></div>
<span class="hint anim" style="--i:2">Tap the receipt to print it again.</span>`,card=>{
  q(card,".rcbtn").addEventListener("click",()=>{if(!reduce)replayAnim(q(card,".receipt"),"go")})})}

/* 15 named it quiz */
const NM=arr(D.named).filter(n=>n&&n.said&&n.answer).slice(0,6);
if(NM.length){
 add("named","c-cobalt",`<div class="anim" style="--i:0"><h2>You described it. I named it.</h2><p class="score" style="margin-top:2cqmin"></p></div>
<div class="pic anim" style="--i:1"><div class="quiz"><div class="said"><small>You said</small><q class="qsaid"></q></div><div class="ans" aria-live="polite"></div></div></div>
<div class="row-btns anim" style="--i:2"><button class="btn" type="button">What was it?</button></div>`,card=>{
  let qi=0,shown=false;const go=q(card,".btn"),ans=q(card,".ans"),sc=q(card,".score");
  const show=anim=>{sc.textContent=`${qi+1} of ${NM.length}`;if(anim)swap(q(card,".qsaid"),esc(NM[qi].said));else q(card,".qsaid").textContent=NM[qi].said;ans.innerHTML="";shown=false;go.textContent="What was it?"};
  go.addEventListener("click",()=>{if(!shown){shown=true;const n=NM[qi];swap(ans,`${esc(n.answer)}<small>${esc(n.when?n.when+". Named it.":"Named it.")}</small>`);
   if(qi===NM.length-1){sc.textContent=D.namedOutro||`${NM.length} for ${NM.length}.`;go.textContent="Play again"}else go.textContent="Next one"}
   else{qi=(qi+1)%NM.length;show(true)}});
  onReset(card,()=>{qi=0;show(false)})})}

/* 16 second language + spinner */
const L=D.language,LO=arr(L?.quiz?.options).slice(0,6);
if(L?.title){
 add("language","c-tomato",`<h2 class="anim" style="--i:0">${esc(L.title)}</h2>
${L.line?`<p class="anim" style="--i:1">${esc(L.line)}</p>`:""}
${LO.length>1?`<div class="pic anim" style="--i:2"><div class="chips">${LO.map((o,i)=>`<span style="--k:${i}">${esc(o)}</span>`).join("")}</div></div>
<div class="res anim" style="--i:3" aria-live="polite"></div>
<div class="row-btns anim" style="--i:4"><button class="btn" type="button">Spin</button></div>`:""}`,card=>{
  const btn=q(card,".btn");if(!btn)return;const chips=[...card.querySelectorAll(".chips span")],res=q(card,".res");let t=0;
  const fmt=x=>esc((L.quiz.result||"You got {x}.").replace("{x}",x));
  btn.addEventListener("click",()=>{clearTimeout(t);const win=Math.floor(Math.random()*chips.length);chips.forEach(s=>s.classList.remove("win","hit"));
   if(reduce){chips[win].classList.add("win");res.innerHTML=fmt(chips[win].textContent);return}
   const steps=chips.length*2+win;let s=0;btn.disabled=true;res.textContent="";
   const tick=()=>{chips.forEach(x=>x.classList.remove("hit"));const cur=s%chips.length;
    if(s===steps){chips[cur].classList.add("win");swap(res,fmt(chips[cur].textContent));btn.disabled=false;btn.textContent="Spin again";return}
    chips[cur].classList.add("hit");s++;t=setTimeout(tick,60+s*s*1.4)};
   tick()});
  onReset(card,()=>{clearTimeout(t);chips.forEach(s=>s.classList.remove("win","hit"));res.textContent="";btn.disabled=false;btn.textContent="Spin"})})}

/* 17 best notes */
const NO=arr(D.notes).filter(n=>n&&n.quote).slice(0,4);
if(NO.length){
 add("notes","c-ink",`<h2 class="anim" style="--i:0">Your best notes to me</h2>
<div class="pic anim" style="--i:1"><div class="quotes">${NO.map((n,i)=>`<blockquote style="--k:${i}"><q>${esc(n.quote)}</q>${n.context?`<span>${esc(n.context)}</span>`:""}</blockquote>`).join("")}</div></div>
${D.notesOutro?`<p class="sm anim" style="--i:2">${esc(D.notesOutro)}</p>`:""}`)}

/* 18 outro */
const O=D.outro||{},OPT=arr(O.options).slice(0,3);
add("outro","c-blush",`<div class="anim" style="--i:0"><h1>That's a wrap.</h1>${O.line?`<p style="margin-top:2cqmin">${esc(O.line)}</p>`:""}</div>
<div class="pic anim" style="--i:1"><svg viewBox="0 0 300 150" aria-hidden="true"><g class="sail"><g class="ship"><path d="M58 96 H232 L212 120 H82Z" fill="#141414"/><rect x="96" y="70" width="104" height="26" rx="4" fill="#f5f2ea"/><rect x="118" y="50" width="58" height="20" rx="4" fill="#f5f2ea"/><rect x="150" y="30" width="14" height="20" fill="#ff5a36"/><g fill="#141414"><circle cx="112" cy="83" r="4"/><circle cx="130" cy="83" r="4"/><circle cx="148" cy="83" r="4"/><circle cx="166" cy="83" r="4"/><circle cx="184" cy="83" r="4"/></g></g></g><path d="M-20 112 Q20 98 60 112 T140 112 T220 112 T300 112 T380 112 V150 H-20Z" fill="#2f3cff"/><circle cx="268" cy="30" r="16" fill="#ffcf3a"/></svg></div>
${OPT.length>1?`<div class="anim" style="--i:2"><div class="ports">${OPT.map((o,i)=>`<button class="btn ghost" type="button" data-x="${Math.round(-58+i*(110/(OPT.length-1)))}" aria-pressed="false">${esc(o)}</button>`).join("")}</div><p class="hint portmsg" style="margin-top:2cqmin" aria-live="polite"></p></div>`:""}
<div class="cta anim" style="--i:3"><button class="btn replay" type="button">Watch again</button><button class="btn ghost seeall" type="button">See every card</button></div>
${O.footnote?`<p class="sm anim" style="--i:4">${esc(O.footnote)}</p>`:""}`,card=>{
  const ports=q(card,".ports");if(!ports)return;const sail=q(card,".sail"),msg=q(card,".portmsg");
  ports.addEventListener("click",e=>{const p=e.target.closest("button");if(!p)return;ports.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===p));
   sail.style.transform=`translateX(${p.dataset.x}px)`;swap(msg,esc((O.pickedText||"{x} it is. Noted. Totally non-binding.").replace("{x}",p.textContent)))});
  onReset(card,()=>{ports.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed","false"));sail.style.transform="";msg.textContent=O.optionsHint||"Pick one. Totally non-binding."})});

/* colours: no two neighbours share a field */
const ALT=["c-sun","c-blush","c-cobalt","c-tomato","c-paper","c-ink"];
list.forEach((c,i)=>{if(i&&c.color===list[i-1].color&&c.type!=="collection"){const nx=list[i+1]?.color;c.color=ALT.find(a=>a!==list[i-1].color&&a!==nx)}});
deck.innerHTML=list.map(c=>`<section class="card ${c.color}" data-type="${c.type}"><div class="in"><div class="body">${c.html}</div></div></section>`).join("");
const cards=[...deck.querySelectorAll(".card")];
list.forEach((c,i)=>{try{c.init&&c.init(cards[i])}catch(err){console.error("card",c.type,err)}});

/* 3D extrusion for drawn shapes */
const darker=f=>`color-mix(in srgb, ${f} 60%, #000)`;
const extrude=(shapes,dy)=>shapes.forEach(sh=>{if(!sh)return;const f=sh.getAttribute("fill");if(!f||f==="none"||f.startsWith("url"))return;
 const strip=x=>{x.removeAttribute("class");x.removeAttribute("style");x.removeAttribute("id");x.classList.add("x3");return x};
 const c=strip(sh.cloneNode(false));c.setAttribute("transform",`translate(0 ${dy})`+(sh.getAttribute("transform")?" "+sh.getAttribute("transform"):""));c.style.fill=darker(f);sh.parentNode.insertBefore(c,sh.parentNode.firstChild);
 const h=strip(sh.cloneNode(false));h.setAttribute("fill","url(#lit)");sh.after(h)});
document.querySelectorAll(".bub").forEach(g=>extrude([...g.children].filter(x=>(x.tagName==="rect"||x.tagName==="path")&&x.getAttribute("fill")!=="#141414"),7));
document.querySelectorAll("#org [data-tap]").forEach(g=>extrude([g.querySelector("rect")],5));
extrude([...document.querySelectorAll(".ship > path,.ship > rect")],4);

/* deck */
const frame=document.querySelector(".frame"),prog=$("prog"),prev=$("prev"),next=$("next");
prog.innerHTML=cards.map(()=>"<i></i>").join("");
const segs=[...prog.children];
cards.forEach((el,i)=>{el.setAttribute("role","group");el.setAttribute("aria-roledescription","card");el.setAttribute("aria-label",`${i+1} of ${cards.length}`)});
const counting=new Map();
const countUp=el=>{const to=+el.dataset.count;cancelAnimationFrame(counting.get(el));const t0=performance.now()+200,dur=1100;
 const step=now=>{const t=Math.min(1,Math.max(0,(now-t0)/dur));el.textContent=Math.round(to*(1-(1-t)**3));if(t<1)counting.set(el,requestAnimationFrame(step))};
 el.textContent="0";counting.set(el,requestAnimationFrame(step))};
let cur=-1;
const setActive=i=>{if(i===cur)return;cur=i;cards.forEach((el,j)=>el.classList.toggle("on",j===i));segs.forEach((s,j)=>s.classList.toggle("done",j<=i));
 frame.classList.toggle("dark",cards[i].matches(".c-ink,.c-wine"));prev.disabled=i===0;next.disabled=i===cards.length-1;
 resets.get(cards[i])?.();
 if(!reduce)cards[i].querySelectorAll("[data-count]").forEach(countUp)};
const go=(i,instant)=>{i=Math.max(0,Math.min(cards.length-1,i));deck.scrollTo({left:i*deck.clientWidth,behavior:instant||reduce?"auto":"smooth"});setActive(i)};
let tick=0;
deck.addEventListener("scroll",()=>{if(body.classList.contains("all"))return;cancelAnimationFrame(tick);tick=requestAnimationFrame(()=>setActive(Math.round(deck.scrollLeft/deck.clientWidth)))});
const showAll=()=>{body.classList.remove("story");body.classList.add("all");cards.forEach(el=>el.classList.remove("on"));counting.forEach((id,el)=>{cancelAnimationFrame(id);el.textContent=el.dataset.count});resets.forEach(fn=>fn());cur=-1;window.scrollTo(0,0)};
const openAt=i=>{body.classList.remove("all");body.classList.add("story");requestAnimationFrame(()=>go(i,true))};
deck.addEventListener("click",e=>{
 const card=e.target.closest(".card");if(!card)return;
 if(body.classList.contains("all")){openAt(cards.indexOf(card));return}
 if(e.target.closest(".replay")){cur=-1;go(0,true);return}
 if(e.target.closest(".seeall")){showAll();return}
 if(e.target.closest("button,a,[data-tap]"))return;
 const r=deck.getBoundingClientRect();go(e.clientX-r.left<r.width*.3?cur-1:cur+1);
});
document.addEventListener("keydown",e=>{
 if((e.key==="Enter"||e.key===" ")&&e.target.matches&&e.target.matches("[data-tap]")){e.preventDefault();e.target.dispatchEvent(new MouseEvent("click",{bubbles:true}));return}
 if(body.classList.contains("all"))return;if(e.key==="ArrowRight"){e.preventDefault();go(cur+1)}if(e.key==="ArrowLeft"){e.preventDefault();go(cur-1)}});
prev.addEventListener("click",()=>go(cur-1));
next.addEventListener("click",()=>go(cur+1));
$("all").addEventListener("click",showAll);
$("back").addEventListener("click",()=>openAt(0));
addEventListener("resize",()=>{if(!body.classList.contains("all")&&cur>=0)deck.scrollTo({left:cur*deck.clientWidth,behavior:"auto"})});
document.title=`${NAME}'s ${AI} Wrapped ${YEAR}`;
setActive(0);
}

</script>
</body>
</html>
```
