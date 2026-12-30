import os
import re
import glob

os.makedirs("output", exist_ok=True)

sentences = []

for path in glob.glob("input/*.txt"):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    parts = re.split(r'(?<=[。！？!?])\s*', text)
    for p in parts:
        p = p.strip()
        if p:
            sentences.append(p)

# duplicate hatao, order same rakho
sentences = list(dict.fromkeys(sentences))

with open("output/sentences.txt", "w", encoding="utf-8") as out:
    for s in sentences:
        out.write(s + "\n")

print(f"Total sentences: {len(sentences)}")
