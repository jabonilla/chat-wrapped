# Chat Wrapped

Your year with AI, wrapped. This skill reads a year of your chats with Claude, ChatGPT or Gemini and turns it into one interactive page you tap through like a music-app recap.

**[See a sample](https://jabonilla.github.io/chat-wrapped/)** · **[Download the skill](https://github.com/jabonilla/chat-wrapped/raw/main/chat-wrapped.zip)** · **[One-file version for any AI](https://github.com/jabonilla/chat-wrapped/raw/main/chat-wrapped-for-any-ai.md)**

## What you get

- A dot for every chat you had this year
- Your first question of the year
- Your top "genres" of questions on a mixing board
- Your most-asked kinds of questions, on a music player
- Your busiest month, and your busiest day printed as a receipt
- A "you described it, I named it" quiz
- Your best notes to the AI, quoted in your own words

Every number and quote comes from your real chats. Nothing is made up. Private topics like health, money and family count toward your totals but never show up on the page.

## Install

| App | How |
|---|---|
| Claude | Customize → Skills → + → Create skill → Upload a skill, then pick `chat-wrapped.zip` |
| ChatGPT | Plugins → Skills → Add → Upload from your computer, then pick `chat-wrapped.zip` |
| Gemini | Upload the unzipped `chat-wrapped` folder as a skill, or add `chat-wrapped-for-any-ai.md` to a Gem under Knowledge |
| Anything else | Attach `chat-wrapped-for-any-ai.md` to a chat |

Then say **"make my Wrapped"**.

On Claude, skills need code execution turned on in Settings.

## Your chats

Claude can look through your past chats on its own when "Search and reference chats" is on in Settings. Other assistants need your chat export:

| App | Where to get it |
|---|---|
| ChatGPT | Settings → Data controls → Export data |
| Claude | Settings → Privacy → Export data |
| Gemini | Google Takeout → My Activity → Gemini Apps |

Upload the export in the same chat where you ask for your Wrapped.

## What's in this repo

| Path | What it is |
|---|---|
| `chat-wrapped/` | The skill: instructions, the page template and two small helper scripts |
| `chat-wrapped.zip` | The same folder, zipped and ready to upload |
| `chat-wrapped-for-any-ai.md` | Everything in one file, for assistants that don't support skills |
| `docs/` | The sample page shown above |

If you change anything in `chat-wrapped/`, zip the folder again so the download stays in sync.

## License

MIT. Use it, change it, share it.
