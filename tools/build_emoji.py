#!/usr/bin/env python3
"""Build the image-emoji set for Kids Letter Computer.

Inputs (downloaded by this script into --work, never run from there):
  - Unicode emoji-test.txt   -> groups, to pick kid-suitable emoji
  - CLDR annotations no.xml  -> Norwegian names/keywords -> word map
  - Noto Emoji 2D PNGs (128px, Apache 2.0) from googlefonts/noto-emoji

Outputs (into --out, e.g. web/static):
  emoji/<codepoint>.png   one image per selected emoji
  emoji_words.json        {"emojis": [...], "words": {"hest": [idx, ...]}, "generic": [idx, ...]}

Usage:  python3 -I tools/build_emoji.py --out web/static [--dry-run]
"""
import argparse, json, os, re, subprocess, sys, urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

ET_URL = "https://unicode.org/Public/emoji/latest/emoji-test.txt"
CLDR_URL = "https://raw.githubusercontent.com/unicode-org/cldr/main/common/annotations/no.xml"
NOTO_URL = "https://raw.githubusercontent.com/googlefonts/noto-emoji/main/2D/png/128/emoji_u{}.png"

GROUPS = {"Smileys & Emotion", "Animals & Nature", "Food & Drink",
          "Travel & Places", "Activities", "Objects"}
# Objects subgroups that are boring/inappropriate for a 4-year-old
SKIP_SUBGROUPS = {"money", "lock", "office", "mail", "book-paper", "medical",
                  "person-symbol", "place-religious", "place-other", "hotel"}
# Names (English, from emoji-test) never wanted: alcohol, weapons, smoking,
# gambling, religion, death, innuendo, rude gestures/faces.
BLOCK = re.compile(
    r"beer|wine|cocktail|champagne|sake|tumbler|popping cork|clinking|mate\b|"
    r"knife|dagger|gun|pistol|bomb|crossed swords|bow and arrow|axe|hammer and|"
    r"cigarette|smok|pill|syringe|blood|coffin|funeral|skull|cursing|"
    r"symbols on mouth|horns|love hotel|church|mosque|synagogue|shinto|kaaba|"
    r"hindu|prayer|menorah|hamsa|nazar|die\b|slot machine|eggplant|peach|"
    r"sweat droplets|chains|liquor|bong|moai|ghost|alien monster|"
    r"hot springs|pouting|enraged|face with steam|stethoscope|dna|microscope|"
    r"petri|test tube|crystal ball|pray|ticket|admission|performing arts|"
    r"fallen leaf|wilted|ogre|goblin|clown|monster|imp\b", re.I)

def fetch(url, path):
    if not os.path.exists(path):
        with urllib.request.urlopen(url, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())

def select(work):
    et = os.path.join(work, "emoji-test.txt"); fetch(ET_URL, et)
    group = sub = None; out = []
    for line in open(et, encoding="utf-8"):
        if line.startswith("# group:"): group = line.split(":", 1)[1].strip()
        elif line.startswith("# subgroup:"): sub = line.split(":", 1)[1].strip()
        elif line and line[0] not in "#\n":
            m = re.match(r"([0-9A-F ]+?)\s*;\s*(\S+)\s*# (\S+) E[\d.]+ (.*)$", line)
            if not m: continue
            cps, status, ch, name = m.groups()
            if status != "fully-qualified" or group not in GROUPS: continue
            if sub in SKIP_SUBGROUPS or BLOCK.search(name): continue
            cp = [c for c in cps.split() if c != "FE0F"]
            if len(cp) != 1: continue  # no ZWJ / skin-tone / keycap sequences
            out.append((cp[0].lower(), ch.replace("️", ""), name, group))
    return out

def words(work, chars):
    p = os.path.join(work, "no.xml"); fetch(CLDR_URL, p)
    kw = {}
    for a in ET.parse(p).getroot().iter("annotation"):
        cp = a.get("cp", "").replace("️", "")
        if cp not in chars: continue
        toks = [t.strip().lower() for t in (a.text or "").split("|")]
        kw.setdefault(cp, []).extend(toks)  # tts + keyword entries both
    return kw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default="/tmp/emoji-build")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    sel = select(a.work)
    chars = {ch for _, ch, _, _ in sel}
    kw = words(a.work, chars)
    wordmap = {}
    emojis = []
    generic = []  # friendly subset for random reactions to names/other words
    for cp, ch, name, grp in sel:
        ws = {w for w in kw.get(ch, []) if re.fullmatch(r"[a-zæøå]{3,}", w)}
        if not ws: continue  # no usable Norwegian word -> skip (keeps map useful)
        idx = len(emojis); emojis.append(cp)
        if grp != "Objects" and grp != "Travel & Places": generic.append(idx)
        for w in ws: wordmap.setdefault(w, []).append(idx)
    print(f"selected {len(sel)}, with words {len(emojis)}, distinct words {len(wordmap)}")
    if a.dry_run: return
    emo_dir = os.path.join(a.out, "emoji"); os.makedirs(emo_dir, exist_ok=True)
    def dl(cp):
        dst = os.path.join(emo_dir, cp + ".png")
        try: fetch(NOTO_URL.format(cp), dst); return None
        except Exception as e: return cp
    with ThreadPoolExecutor(12) as ex: missing = [c for c in ex.map(dl, emojis) if c]
    missing = set(missing)
    keep = [c for c in emojis if c not in missing]
    remap = {emojis.index(c): keep.index(c) for c in keep}
    wm = {w: [remap[i] for i in ids if i in remap] for w, ids in wordmap.items()}
    wm = {w: ids for w, ids in wm.items() if ids}
    gen = [remap[i] for i in generic if i in remap]
    json.dump({"emojis": keep, "words": wm, "generic": gen}, open(os.path.join(a.out, "emoji_words.json"), "w"),
              ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    print(f"downloaded {len(keep)} (missing {len(missing)}: {sorted(missing)[:10]})")

if __name__ == "__main__": main()
