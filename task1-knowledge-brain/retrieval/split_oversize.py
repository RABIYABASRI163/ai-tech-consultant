import json, re
from pathlib import Path

MAX_CHARS = 1000
path = Path("task1-knowledge-brain/retrieval/chunks.json")
chunks = json.loads(path.read_text(encoding="utf-8"))

def split_text(text, max_chars):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    pieces, current = [], ""
    for s in sentences:
        # a single sentence can still be too long (tables, lists): cut it at a space
        while len(s) > max_chars:
            cut = s.rfind(" ", 0, max_chars)
            if cut <= 0:
                cut = max_chars
            if current:
                pieces.append(current)
                current = ""
            pieces.append(s[:cut].strip())
            s = s[cut:].strip()
        if current and len(current) + len(s) + 1 > max_chars:
            pieces.append(current)
            current = s
        else:
            current = (current + " " + s).strip()
    if current:
        pieces.append(current)
    return pieces

out = []
for c in chunks:
    if len(c["text"]) <= MAX_CHARS:
        out.append(c)
        continue
    for i, piece in enumerate(split_text(c["text"], MAX_CHARS)):
        new = dict(c)
        new["chunk_id"] = f'{c["chunk_id"]}-p{i}'
        new["text"] = piece
        if i > 0:
            new["images"] = []  # images stay with the first piece only
        out.append(new)

path.with_suffix(".backup.json").write_text(
    json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")
path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("before:", len(chunks), "after:", len(out),
      "longest:", max(len(x["text"]) for x in out))