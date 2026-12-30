import os, re, glob
from pykakasi import kakasi
from deep_translator import GoogleTranslator
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate

os.makedirs("output", exist_ok=True)
kks = kakasi()
translator = GoogleTranslator(source="en", target="hi")

def has_japanese(s):
    return bool(re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', s))

def to_romaji(s):
    return " ".join(item["hepburn"] for item in kks.convert(s)).strip()

def to_hinglish(english):
    try:
        hindi = translator.translate(english)
        roman = transliterate(hindi, sanscript.DEVANAGARI, sanscript.ITRANS)
        return roman.replace("M", "n").strip()
    except Exception:
        return english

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
        en = ""
        for f in fields[jp_index+1:]:
            if re.search(r"[A-Za-z]", f) and "http" not in f:
                en = re.sub(r"<[^>]+>", "", f).strip()
                break
        if jp:
            pairs.append((jp, en))

pairs = list(dict.fromkeys(pairs))
print("Total:", len(pairs))

with open("output/sentences.txt", "w", encoding="utf-8") as out:
    for i, (jp, en) in enumerate(pairs, 1):
        out.write(f"{i}. {jp}\n")
        out.write(to_romaji(jp) + "\n")
        out.write(to_hinglish(en) + "\n\n")
        if i % 100 == 0:
            print(i)
