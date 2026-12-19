"""Fetch which lifts and pistes are open at Die Tauplitz and write them as JSON.

Source: the resort's own page of open lifts and pistes. Run by .github/workflows/tauplitz-status.yml.
Usage: python tauplitz_status.py out.json
"""
import html, json, re, sys, urllib.request
from datetime import datetime, timezone

URL = "https://www.dietauplitz.com/de/ski/geoeffnete-pisten-und-lifte.php"

def main(out):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (tauplitz-3d-map; +https://abcmedabc.github.io/abc/tauplitz/)"})
    page = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
    lifts, pistes = [], []
    for m in re.finditer(r'<tr class="([^"]*)">(.*?)</tr>', page, re.S):
        row = m.group(2)
        st = re.search(r'class="status (open|closed)"', row)
        nm = re.search(r'<td class="name"><span>(.*?)<br', row, re.S)
        if not st or not nm:
            continue
        name = html.unescape(re.sub(r"<[^>]+>", "", nm.group(1))).strip()
        item = {"n": name, "open": st.group(1) == "open"}
        (lifts if "lifte-tabelle" in m.group(1) else pistes).append(item)
    if not lifts and not pistes:
        sys.exit("No lift or piste rows found: the page layout may have changed.")
    data = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "source": URL, "lifts": lifts, "pistes": pistes}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{sum(l['open'] for l in lifts)}/{len(lifts)} lifts open, {sum(p['open'] for p in pistes)}/{len(pistes)} pistes open")

if __name__ == "__main__":
    main(sys.argv[1])
