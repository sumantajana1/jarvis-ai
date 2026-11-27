
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json
import urllib.request
import urllib.parse
import datetime
from html import unescape
import re
import os
def answer(q):
    q = q.lower().strip()

    if any(x in q for x in ["hello", "হ্যালো", "নমস্কার"]):
        return "নমস্কার! আমি তোমার জার্ভিস। কী জানতে চাও?"

    if "তোমার নাম" in q or "your name" in q:
        return "আমার নাম JARVIS AI।"

    if "ভারতের রাজধানী" in q:
        return "ভারতের রাজধানী নয়াদিল্লি।"

    if "পশ্চিমবঙ্গের রাজধানী" in q:
        return "পশ্চিমবঙ্গের রাজধানী কলকাতা।"

    if "সূর্য কোন দিকে ওঠে" in q:
        return "সূর্য পূর্ব দিকে ওঠে।"

    if "পৃথিবীর সবচেয়ে বড় দেশ" in q:
        return "আয়তনে পৃথিবীর সবচেয়ে বড় দেশ রাশিয়া।"

    if "সময়" in q or "সময়" in q or "time" in q:
        return datetime.datetime.now().strftime("এখন সময় %I:%M %p")

    if "তারিখ" in q or "date" in q:
        return datetime.date.today().strftime("আজ %d-%m-%Y")

    if "যোগ" in q or "কত" in q or "calculate" in q:
        return "হিসাব করতে হলে সংখ্যাগুলো ইংরেজিতে লিখে পাঠাও।"

    url = "https://bn.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "list": "search",
        "srsearch": q,
        "format": "json"
    })

    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "JarvisAssistant/1.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())

        results = data.get("query", {}).get("search", [])

        if results:
            snippet = re.sub("<.*?>", "", results[0]["snippet"])
            return unescape(snippet)

        return "এই বিষয়ে তথ্য খুঁজে পেলাম না।"

    except Exception:
        return "ইন্টারনেট সংযোগ বা সার্চে সমস্যা হচ্ছে।"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/" and not parsed.query:
            with open("assistant.html", "rb") as f:
                page = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(page)
            return

        query = parse_qs(parsed.query)
        q = query.get("q", [""])[0]
        result = answer(q)

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        self.wfile.write(json.dumps(
            {"answer": result}, ensure_ascii=False
        ).encode("utf-8"))


port = int(os.environ.get("PORT", 9001))

print("JARVIS AI is running on port", port)

HTTPServer(("0.0.0.0", port), Handler).serve_forever()
