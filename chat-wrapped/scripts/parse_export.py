"""Lists one year of chats from a ChatGPT, Claude or Gemini export.
Usage: python parse_export.py conversations.json"""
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
