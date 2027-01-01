# -*- coding: utf-8 -*-
import sys, unicodedata
sys.path.insert(0, ".")
from wolofal import latin_word_to_wolofal as f, wolofal_word_to_latin as r

# (latin, wolofal) pairs taken from the DPLN/Currah tables as reproduced on Wikipedia
PAIRS = """baax بَاخْ|pepp ݒࣹݒّ|taar تَارْ|caabi ݖَابِ|jaay جَايْ|xam خَمْ|daanu دَانُ|raas رَاس
naan نَانْ|njool نجࣷولْ|mbaar مبَارْ|maam مَامْ|ñaan ݧَانْ|waaw وَاوْ|buur بُورْ|yaay يَايْ
njiit نجِيتْ|ŋaam ݝَامْ|faar فَارْ|kaani کَانِ|gaal گَالْ|lajj لَجّ|itam اِتَمْ|dëel دࣴعࣴلْ
leen لࣹينْ|léen لࣺينْ|woor وࣷورْ|wóor وࣸورْ|bët بࣴتْ|bëtt بࣴتّ|boy بࣷیْ|dag دَگْ|dagg دَگّ
dëj دࣴجْ|dëjj دࣴجّ|fen فࣹنْ|fenn فࣹنّ|gal گَلْ|gall گَلّ|goŋ ݝࣷنْ|goŋŋ ݝࣷنّ|gëm گࣴمْ|gëmm گࣴمّ
jaww جَوّ|nëb نࣴبْ|nëbb نࣴبّ|woñ وࣷݧْ|woññ وࣷݧّ|mag مَگْ|màgg مࣵگّ|kepp کࣹݒّ|képp کࣺݒّ
soq سࣷقْ|nób نࣸبْ|dugub دُگُبْ|samp سَمݒّ|sanc سَنݖّ|ndaw ندَوْ|janq جَنقّ|dénk دࣺنکّ|nga نگَ""".replace("\n","|").split("|")
# the reference table itself is inconsistent here (verified against the source text):
#   goŋ/goŋŋ are printed without their گ;  raas is printed without the final sukun
SRC_ERR = {"goŋ": "گࣷݝْ", "goŋŋ": "گࣷݝّ", "raas": "رَاسْ"}
def n(s):
    s = s.replace("ی", "ي").replace("\u200e", "")
    return "".join(sorted(unicodedata.normalize("NFD", s)))
bad = 0
for p in PAIRS:
    lat, ar = p.split()
    ar = SRC_ERR.get(lat, ar)
    fw, rv = f(lat), r(ar)
    ok_f, ok_r = n(fw) == n(ar), rv == lat
    if not (ok_f and ok_r):
        bad += 1; print("FAIL", lat, "fwd" if not ok_f else "", fw, "| rev" if not ok_r else "", rv)
print(f"{len(PAIRS)-bad}/{len(PAIRS)} word pairs pass (forward and reverse)")

# --- UDHR Art.1 sample (Wikipedia/Currah). Reference Arabic omits "ak" after "ànd na"
# and the w of "tawfeex" lacks a sukun; everything else must match.
import re, difflib
from wolofal import latin_to_wolofal, wolofal_to_latin
LAT = "Doomi aadama yépp danuy juddu, yam ci tawfeex ci sag ak sañ-sañ. Nekk na it ku xam dëgg te ànd na ak xelam, te war naa jëflante ak nawleen, te teg ko ci wàllu mbokk."
AR = "دࣷومِ آدَمَ يࣺݒّ دَنُيْ جُدُّ، يَمْ ݖِ تَوفࣹيخْ ݖِ سَگْ اَکْ سَݧْ-سَݧْ. نࣹکّ نَ اِتْ کُ خَمْ دࣴگّ تࣹ اࣵ‎ندْ نَ خࣹلَمْ، تࣹ وَرْ نَا جࣴفْلَنْتࣹ اَکْ نَوْلࣹينْ، تࣹ تࣹگْ کࣷ ݖِ وࣵلُّ مبࣷکّ."
w = lambda s, a=False: [("".join(sorted(unicodedata.normalize("NFD", x))) if a else x)
                        for x in re.sub(r"[،\.,\-]", " ", s.replace("\u200e", "")).split()]
a, b = w(latin_to_wolofal(LAT), True), w(AR, True)
m = sum(x.size for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
print(f"sample sentence: {m}/{len(b)} words identical (2 known reference quirks)")
assert m >= len(b) - 1
