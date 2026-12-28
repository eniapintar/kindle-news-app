import datetime, html, re, urllib.request, xml.etree.ElementTree as ET

# Swap any feed address to change a section: (heading, feed, number of stories)
SECTIONS = [
    ("Good news", "https://www.goodnewsnetwork.org/feed/", 1),
    ("Chemistry", "https://www.chemistryworld.com/409.rss", 1),
    ("", "https://cen.acs.org/feeds/rss/latestnews.xml", 2),
    ("Politics", "https://feeds.bbci.co.uk/news/world/rss.xml", 2), 
    ("Irish News", "https://www.rte.ie/feeds/rss/?index=/news/", 1),
]

def clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", "", text or "")).strip()
    if len(text) > 280:
        text = text[:280].rsplit(" ", 1)[0] + "…"
    return html.escape(text)

def stories(url, count):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 gazette"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    out = ""
    for item in root.findall(".//item")[:count]:
        out += '<h3><a href="%s">%s</a></h3><p>%s</p>' % (
            html.escape(item.findtext("link", "")),
            clean(item.findtext("title")),
            clean(item.findtext("description")))
    return out

body = ""
for name, url, count in SECTIONS:
    try:
        content = stories(url, count) or "<p>No stories today.</p>"
    except Exception as e:
        print(name, "failed:", e)
        content = "<p>This section couldn’t load today.</p>"
    body += ("<h2>%s</h2>" % name if name else "") + content

today = datetime.date.today().strftime("%A, %d %B %Y")
page = f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Morning Paper</title><style>
body{{font-family:Georgia,serif;margin:5%;line-height:1.5;color:#000;background:#fff}}
h1{{text-align:center;margin:0;font-size:2em}}
.date{{text-align:center;border-bottom:3px double #000;padding-bottom:8px}}
h2{{font-size:1em;font-style:italic;border-bottom:1px solid #000;margin-top:2em}}
h3{{font-size:1.25em;margin-bottom:0}} a{{color:#000}}
.puzzle{{display:block;border:2px solid #000;padding:14px;text-align:center;margin-top:2em}}
</style></head><body><h1>The Morning Paper</h1><p class="date">{today}</p>{body}
<a class="puzzle" href="https://www.nytimes.com/crosswords">Open the NYT crossword</a>
</body></html>"""
open("index.html", "w", encoding="utf-8").write(page)
