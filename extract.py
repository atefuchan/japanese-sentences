import os, re, glob, json, time
import urllib.request
from pykakasi import kakasi

os.makedirs("output", exist_ok=True)
kks = kakasi()
API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = "gemini-2.5-flash"

def has_japanese(s):
    return bool(re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', s))

def to_romaji(s):
    return " ".join(item["hepburn"] for item in kks.convert(s)).strip()

def gemini_hinglish(batch):
    lines = "\n".join(
        f"{i+1}. Japanese: {jp} | English: {en}"
        for i, (jp, en) in enumerate(batch)
    )
    prompt = (
        "Har Japanese sentence ka matlab natural Hinglish me likho, "
        "Roman Hindi me, jaise dost ko samjhate hain. "
        "English sirf madad ke liye hai, uska word-to-word translation mat karo. "
        "Sirf matlab likho, koi note ya explanation nahi. "
        f"Total {len(batch)} matlab chahiye, same order me. "
        "Jawab sirf ek JSON array me do, jaise [\"matlab 1\", \"matlab 2\"].\n\n"
        + lines
    )
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }).encode()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    for try_no in range(3):
        try:
            req = urllib.request.Request(url, data=body, headers={
                "Content-Type": "application/json",
                "x-goog-api-key": API_KEY,
            })
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            result = json.loads(text)
            if len(result) == len(batch):
                return [str(x).strip() for x in result]
            print("Galat count aaya:", len(result), "chahiye tha", len(batch))
        except Exception as e:
            print("Gemini error, phir try karta hu:", e)
            time.sleep(10)
    return [en for jp, en in batch]

pairs = []
for path in glob.glob("input/*.txt"):
    if path.endswith("test.txt"):
        continue
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith("#"):
            continue
        fields = [f.strip() for f in line.strip().split("\t")]
        jp_index = None
        for i, f in enumerate(fields):
            if has_japanese(f) and "http" not in f and len(f) > 3:
                if any(x in f for x in "。！？") or jp_index is None:
                    jp_index = i
                if any(x in f for x in "。！？"):
                    break
        if jp_index is None:
            continue
        jp = re.sub(r"<[^>]+>", "", fields[jp_index]).strip()
        jp = re.sub(r"\[[^\]]*\]", "", jp).strip()
        en = ""
        for f in fields[jp_index+1:]:
            if re.search(r"[A-Za-z]", f) and "http" not in f:
                en = re.sub(r"<[^>]+>", "", f).strip()
                break
        if jp:
            pairs.append((jp, en))

pairs = list(dict.fromkeys(pairs))
print("Total:", len(pairs))

hinglish = []
BATCH = 40
for start in range(0, len(pairs), BATCH):
    batch = pairs[start:start+BATCH]
    hinglish.extend(gemini_hinglish(batch))
    print("Ho gaya:", len(hinglish), "/", len(pairs))
    time.sleep(2)

with open("output/sentences.txt", "w", encoding="utf-8") as out:
    for i, ((jp, en), hi) in enumerate(zip(pairs, hinglish), 1):
        out.write(f"{i}. {jp}\n")
        out.write(to_romaji(jp) + "\n")
        out.write(hi + "\n\n")
print("Done")
