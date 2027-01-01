# -*- coding: utf-8 -*-
"""Rule-based Latin Wolof <-> Wolofal converter built on mapping.py."""
import re, unicodedata
from mapping import *

L2A = {k: v[0] for k, v in CONSONANTS.items()}
A2L = {v[0]: k for k, v in CONSONANTS.items()}
for k, v in CONSONANTS.items():
    for alt in v[3]:
        A2L.setdefault(alt, k)
A2L["ک"] = "k"; A2L["ك"] = "k"
DIAC2L = {v[0]: k for k, v in SHORT_VOWELS.items()}
VOWELS = set(SHORT_VOWELS)
VOICELESS_NASAL = {("m", "p"), ("n", "c"), ("n", "q"), ("n", "k")}
NASAL_OK = {("m", "b"), ("m", "p"), ("n", "c"), ("n", "d"), ("n", "j"),
            ("n", "q"), ("n", "k"), ("n", "g")}

def _tokens(word):
    """Split a Latin word into ('V', vowel, long?) / ('C', cons, geminate?)."""
    w = unicodedata.normalize("NFC", word.lower()); out = []; i = 0
    while i < len(w):
        ch = w[i]
        if ch in VOWELS:
            if w[i:i+2] in LONG_VOWELS:
                out.append(("V", w[i:i+2], True)); i += 2
            else:
                out.append(("V", ch, False)); i += 1
        elif ch in L2A:
            if i + 1 < len(w) and w[i+1] == ch:
                out.append(("C", ch, True)); i += 2
            else:
                out.append(("C", ch, False)); i += 1
        else:
            out.append(("X", ch, False)); i += 1
    return out

def latin_word_to_wolofal(word, sukun="coda"):
    """sukun: 'coda' = on every vowel-less consonant (the standard's rule),
    'final' = only on word-final ones, 'none'."""
    t = _tokens(word); out = []; n = len(t)
    for i, (k, v, flag) in enumerate(t):
        if k == "X":
            out.append(v); continue
        if k == "V":
            # vowel with no preceding consonant => alif carrier (word-initial)
            if i == 0 or t[i-1][0] != "C":
                if flag and v == "aa": out.append("آ"); continue
                d, car = (LONG_VOWELS[v][0], LONG_VOWELS[v][1]) if flag else (SHORT_VOWELS[v][0], None)
                out.append("ا" + d)
                if flag: out.append(car + (d if car == "ع" else ""))
            continue
        # consonant
        letter = L2A[v]; nxt = t[i+1] if i + 1 < n else None
        mark = ""
        if (not flag and i >= 2 and t[i-1][0] == "C" and not t[i-1][2]
                and (t[i-1][1], v) in VOICELESS_NASAL):
            flag = True   # samp, sanc, janq, dénk: written with shadda on the stop
        if nxt and nxt[0] == "V":
            if nxt[2]:
                d, car, _ = LONG_VOWELS[nxt[1]]
                mark = d
                follow = car + (d if car == "ع" else "") if car != "ا" else "ا"
            else:
                mark = SHORT_VOWELS[nxt[1]][0]; follow = ""
            out.append(letter + mark + (SHADDA if flag else "") + follow)
        else:
            if flag:
                out.append(letter + SHADDA)
            else:
                nasal = nxt and nxt[0] == "C" and (v, nxt[1]) in NASAL_OK
                final = nxt is None
                need = sukun == "coda" or (sukun == "final" and final)
                out.append(letter + (SUKUN if need and not nasal else ""))
    return "".join(out)

PUNCT = {",": "،", ";": "؛", "?": "؟"}
def latin_to_wolofal(text, sukun="coda"):
    parts = re.split(r"([^\w\u00C0-\u024F]+)", text)
    return "".join(PUNCT.get(p, p) if i % 2 else latin_word_to_wolofal(p, sukun)
                   for i, p in enumerate(parts))

MARKS = set(DIAC2L) | {SUKUN, SHADDA}
def _graphemes(word):
    g = []
    for ch in word:
        if unicodedata.category(ch) == "Mn" or ch in MARKS:
            if g: g[-1][1].append(ch)
        else:
            g.append([ch, []])
    return g

def wolofal_word_to_latin(word):
    word = word.replace("\u0640", "")
    out = []; g = _graphemes(word)
    for i, (b, marks) in enumerate(g):
        vow = next((DIAC2L[m] for m in marks if m in DIAC2L), None)
        gem = SHADDA in marks
        prev = g[i-1] if i else None
        prev_v = next((DIAC2L[m] for m in prev[1] if m in DIAC2L), None) if prev else None
        if b == "آ": out.append("aa"); continue
        if b == "ا":
            if vow and (prev is None or True) and not (prev_v == "a" and not marks):
                out.append(vow)            # alif carrying a vowel
            elif prev_v == "a": out.append("a")   # long aa
            continue
        if not marks or (not vow and not gem):
            # long-vowel markers
            if b == "و" and prev_v in ("o", "ó", "u") and not marks:
                out.append("u" if prev_v == "u" else "o"); continue
            if b == "ي" and prev_v in ("e", "é", "i") and not marks:
                out.append("i" if prev_v == "i" else "e"); continue
        if b == "ع" and vow == "ë" and prev_v == "ë":
            out.append("e"); continue
        c = A2L.get(b, b)
        if gem and prev and (A2L.get(prev[0]), c) in NASAL_OK and not (set(prev[1]) - {SUKUN}):
            gem = False                    # mp/nc/nq/nk + shadda = one prenasalized stop
        out.append(c * (2 if gem else 1) + (vow or ""))
    return "".join(out)

def wolofal_to_latin(text):
    text = text.replace("،", ",").replace("؛", ";").replace("؟", "?")
    parts = re.split(r"([\s\.,;:?!\-]+)", text)
    return "".join(p if i % 2 else wolofal_word_to_latin(p) for i, p in enumerate(parts))
