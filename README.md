# Regex Website Extractor

ওয়েবসাইট থেকে Regex দিয়ে নির্দিষ্ট তথ্য বের করার টুল।

**Live web version:** https://seqadakad79-pixel.github.io/regex-extractor/

## ব্যবহার
```
python3 extractor.py https://example.com
python3 extractor.py https://example.com --fields title,links,emails,prices
python3 extractor.py https://example.com --pattern '<h1[^>]*>(.*?)</h1>'
python3 extractor.py https://example.com --format csv --output result.csv
```

## যা বের করে
title, meta description/keywords, h1, h2, links, images, emails, phones, prices, dates + custom regex। Output JSON বা CSV।

## নিয়ম
robots.txt মেনে চলে। নিজের সাইট ছাড়া `--ignore-robots` ব্যবহার করবেন না। অন্যের সাইটের তথ্য অনুমতি ছাড়া bulk collect করবেন না।
