import re
import sys
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "ingestion" / "raw"
files = sorted(RAW_DIR.glob("*.html"))
sample = files[0]
html = sample.read_text(encoding="utf-8")

print("File:", sample.name)
print("Title tag:", re.findall(r"<title>(.*?)</title>", html, re.S | re.I)[:1])
print("h1 headings:", re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S | re.I)[:3])
print("Image tags:", len(re.findall(r"<img[^>]+>", html, re.I)))
print("Image sources:", re.findall(r'<img[^>]+src="([^"]+)"', html, re.I)[:5])
classes = set(re.findall(r'class="([^"]*article[^"]*)"', html, re.I))
print("Class names containing 'article':")
for name in sorted(classes)[:15]:
    print("  ", name)