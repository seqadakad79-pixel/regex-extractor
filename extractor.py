#!/usr/bin/env python3
"""Regex website extractor: fetch a URL, extract info with regex, JSON/CSV out.
Respects robots.txt by default (--ignore-robots to override for own sites)."""
import argparse, csv, html, json, re, sys, urllib.parse, urllib.request, urllib.robotparser

PATTERNS = {
    "title": r"<title[^>]*>(.*?)</title>",
    "meta_description": r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
    "meta_keywords": r'<meta[^>]+name=["\']keywords["\'][^>]+content=["\'](.*?)["\']',
    "h1": r"<h1[^>]*>(.*?)</h1>",
    "h2": r"<h2[^>]*>(.*?)</h2>",
    "links": r'<a[^>]+href=["\']([^"\']+)["\']',
    "images": r'<img[^>]+src=["\']([^"\']+)["\']',
    "emails": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "phones": r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)\d{3,4}[\s-]?\d{3,4}",
    "prices": r"(?:[$€£৳]|USD|BDT|Tk\.?)\s?\d[\d,]*(?:\.\d{1,2})?",
    "dates": r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b",
}
TAG_RE = re.compile(r"<[^>]+>")

def clean(s): return html.unescape(TAG_RE.sub("", s)).strip()
def dedupe(xs):
    seen=set(); out=[]
    for x in xs:
        if x and x not in seen: seen.add(x); out.append(x)
    return out

def allowed(url, ua):
    p=urllib.parse.urlparse(url); rp=urllib.robotparser.RobotFileParser()
    rp.set_url(f"{p.scheme}://{p.netloc}/robots.txt")
    try: rp.read()
    except Exception: return True
    return rp.can_fetch(ua, url)

def fetch(url, ua):
    req=urllib.request.Request(url, headers={"User-Agent":ua})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")

def extract(text, base, fields, custom=None):
    out={}
    for f in fields:
        vals=[clean(m) for m in re.findall(PATTERNS[f], text, re.I|re.S)]
        if f in ("links","images"):
            vals=[urllib.parse.urljoin(base,v) for v in vals if not v.startswith(("javascript:","#","mailto:","tel:"))]
        out[f]=dedupe(vals)
    if custom:
        out["custom"]=dedupe([clean(m if isinstance(m,str) else m[0]) for m in re.findall(custom, text, re.I|re.S)])
    return out

def main():
    a=argparse.ArgumentParser(description="Regex website extractor")
    a.add_argument("url"); a.add_argument("--fields", default="title,meta_description,h1,links,images,emails,phones,prices,dates",
        help="comma list: "+",".join(PATTERNS))
    a.add_argument("--pattern", help="custom regex (first group if present)")
    a.add_argument("--format", choices=["json","csv"], default="json")
    a.add_argument("--output"); a.add_argument("--ignore-robots", action="store_true")
    args=a.parse_args(); ua="RegexExtractor/1.0 (+personal research)"
    fields=[f.strip() for f in args.fields.split(",") if f.strip() in PATTERNS]
    if not args.ignore_robots and not allowed(args.url, ua):
        print("Blocked by robots.txt (use --ignore-robots only for your own site)", file=sys.stderr); return 2
    data={"url":args.url, **extract(fetch(args.url,ua), args.url, fields, args.pattern)}
    if args.format=="json": text=json.dumps(data, ensure_ascii=False, indent=2)
    else:
        import io; buf=io.StringIO(); w=csv.writer(buf); w.writerow(["field","value"])
        for k,v in data.items():
            for x in (v if isinstance(v,list) else [v]): w.writerow([k,x])
        text=buf.getvalue()
    if args.output:
        open(args.output,"w",encoding="utf-8").write(text); print(f"Saved {args.output}")
    else: print(text)
    return 0

if __name__=="__main__": sys.exit(main())
