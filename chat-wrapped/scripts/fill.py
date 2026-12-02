"""Puts your data into the page template.
Usage: python fill.py template.html wrapped.json wrapped-name-2026.html"""
import json, re, sys
html = open(sys.argv[1], encoding="utf-8").read()
data = json.load(open(sys.argv[2], encoding="utf-8"))
blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
html, n = re.subn(r'(<script id="wrapped-data" type="application/json">).*?(</script>)',
                  lambda m: m.group(1) + "\n" + blob + "\n" + m.group(2), html, count=1, flags=re.S)
assert n == 1, "data block not found"
open(sys.argv[3], "w", encoding="utf-8").write(html)
print("wrote", sys.argv[3])
