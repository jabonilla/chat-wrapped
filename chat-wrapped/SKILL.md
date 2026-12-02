---
name: chat-wrapped
description: Turns the user's AI chat history into an interactive, tap-through year-in-review page. Use when they ask for their Wrapped, a year in review, a recap of their chats or chat stats.
---

# Chat Wrapped

Turn a person's year of AI chats into a year-in-review story, like a music app's yearly recap: one self-contained HTML page with 10 to 18 full-screen cards they tap through. Every card is something to play with: a dot per chat they can tap, a mixing board of their genres, a music player of their most-asked questions, a receipt for their busiest day, a quiz, a coin that flips. The look, motion and 3D styling are already built and tested in `assets/template.html`. Your job is the part only you can do: read their chats, find the true and funny stories in them, and fill in one JSON block.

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

If you can run code, list the year's chats with `python scripts/parse_export.py <export file>` (it handles all three formats).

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

The page is `assets/template.html`. Opened as is, it shows a sample user. Don't retype or edit it: it's about 78 KB of tested code, and one slip breaks the page. Only its data block changes.

- **If you can run code**, save your JSON as `wrapped.json` and run `python scripts/fill.py assets/template.html wrapped.json wrapped-<name>-<year>.html`. Give the user the finished file. If your environment can also publish or preview a web page (an artifact, a canvas), do that too, so they can tap through it straight away.
- **If you can't run code but can create files**, copy the template exactly and replace everything between `<script id="wrapped-data" type="application/json">` and the next `</script>` with your JSON. Inside the JSON, write any `</` as `<\/`.
- **If you can only reply in text**, send the finished HTML in one code block and tell them to save it as `wrapped.html` and open it in a browser. If it's too long for one message, send the template first and your JSON second, and tell them which block to paste it over.

## 8. Check before you hand it over

- Genre counts add up to `total`, the 12 `months` add up to `total`, and `dots` has one entry per chat you could read.
- Weekdays match their dates. Check them; it's easy to get wrong.
- Nothing from a private chat shows up anywhere: no quotes, names, jokes or dot titles.
- Every quote is real and every joke points to a real chat.
- Text stays within the length limits.
- The JSON parses. A syntax error shows a "could not load its data" message instead of the page.

Then tell them in two or three sentences how many chats it covers, which cards it includes, and what was left out and why, for example missing months or private chats. Mention that they can tap right to advance, tap the objects to play, and use "See all" for a grid of every card.
