#!/usr/bin/env python3
"""Vérifie latin -> wolofal -> phonèmes : les deux chaînes de phonèmes (latin / wolofal) doivent être identiques."""
import sys, re, unicodedata; sys.path.insert(0, __file__.rsplit('/',1)[0] or '.')
from latin_to_wolofal import convert_word, LEX
from phonetics import phonemes_from_latin as PL, phonemes_from_wolofal as PW, ipa

SAMPLES = """baax caabi daanu faar gaal jaay kaani lajj maam naan ñaan ŋaam pepp naqar raas sant taar waaw xam yaay
mag màgg bët kepp képp itam soq nób dugub mbaar samp sanc ndaw nga njool dénk janq mbubb mucc fàdd màggal mujj
mukk Yàlla jàmm benn meññ doŋŋ lépp létt fàww aada baat leen léen dëel njiit woor wóor buur laal""".split()

def words(text):
    return [w for w in re.findall(r"[\wʿ’'ʾ-]+", unicodedata.normalize('NFC', text)) if not w.isdigit()]

def run(label, ws, show=False):
    ok = bad = skip = 0; rows = []
    for w in ws:
        if w.lower() in LEX or any(c in w for c in 'ʿḍḥṣṭẓ’') or '-' in w:   # emprunts arabes : non vérifiés
            skip += 1; continue
        wf = convert_word(w); a = PL(w); b = PW(wf)
        if a == b: ok += 1
        else: bad += 1; rows.append((w, wf, ipa(a), ipa(b)))
        if show: print(f"{w:12} {wf:14} /{ipa(a)}/")
    print(f"{label}: {ok} identiques, {bad} différents, {skip} emprunts arabes non vérifiés")
    for r in rows: print("  ÉCART", r)
    return bad

if __name__ == '__main__':
    bad = run("Exemples du PDF", SAMPLES)
    txt = open(sys.argv[1] if len(sys.argv) > 1 else __file__.rsplit('/',2)[0] + '/tabaski/texte_latin.txt', encoding='utf-8').read()
    bad += run("Texte Tabaski", sorted(set(w.lower() for w in words(txt))), show='-v' in sys.argv)
    sys.exit(1 if bad else 0)
