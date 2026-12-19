# -*- coding: utf-8 -*-
"""Wolof (Latin) <-> Wolofal (Arabic script) mapping.

Source: DPLN 1990 standard as documented in Galien Currah, "Orthographe Wolofal"
(2015) and the Wikipedia article "Wolofal alphabet" (which reproduces it).
www.omniglot.com could not be fetched from this environment (Cloudflare bot
check); compare against Omniglot's chart before treating this as final.
"""

# latin: (wolofal, IPA, letter name, obsolete/alternative forms, note)
CONSONANTS = {
    "b": ("ب", "b", "beh", [], ""),
    "p": ("ݒ", "p", "peh", ["پ", "ݑ"], "U+0752; not in Arabic"),
    "t": ("ت", "t", "teh", [], ""),
    "c": ("ݖ", "c", "ceh", ["چ", "جۛ"], "not in Arabic"),
    "j": ("ج", "ɟ", "jeem", [], ""),
    "x": ("خ", "x", "xah", [], ""),
    "d": ("د", "d", "dal", [], "non-joining to the left"),
    "r": ("ر", "r", "reh", [], "non-joining to the left"),
    "s": ("س", "s", "seen", [], ""),
    "ŋ": ("ݝ", "ŋ", "ŋoon", ["ݤ", "ڭ"], "not the same as the digraph ng"),
    "f": ("ف", "ɸ", "feh", [], ""),
    "q": ("ق", "q", "qaf", [], ""),
    "k": ("ک", "k", "kaf", ["ك"], "Persian kaf U+06A9"),
    "g": ("گ", "ɡ", "geh", ["ڭ"], "gaf U+06AF"),
    "l": ("ل", "l", "lam", [], ""),
    "m": ("م", "m", "meem", [], ""),
    "n": ("ن", "n", "noon", [], ""),
    "ñ": ("ݧ", "ɲ", "ñoon", [], "not in Arabic"),
    "w": ("و", "w", "waw", [], "also long o/u carrier"),
    "h": ("ه", "h", "heh", [], ""),
    "y": ("ي", "j", "yeh", ["ی"], "also long e/i carrier"),
}

# Wolofal letters that occur only in Arabic loanwords (Latin gloss approximate)
LOAN_LETTERS = {"ث": "s/t", "ح": "h", "ذ": "d/z", "ز": "z", "ش": "s/c",
                "ص": "s", "ض": "d", "ط": "t", "ظ": "z", "غ": "x/g"}
# ayn: written ع, no Wolof phoneme; used in loans and as carrier of long ë (ëe)

# short vowels: latin -> (diacritic, IPA, note)
SHORT_VOWELS = {
    "a": ("\u064E", "a", "fatha"),
    "à": ("\u08F5", "a", "only before a long (geminate/prenasalized) consonant"),
    "ë": ("\u08F4", "ə", ""),
    "e": ("\u08F9", "ɛ", "obsolete alt: U+065C"),
    "é": ("\u08FA", "e", "obsolete alt: U+065C"),
    "i": ("\u0650", "i", "kasra"),
    "o": ("\u08F7", "ɔ", "obsolete alt: U+065D"),
    "ó": ("\u08F8", "o", "obsolete alt: U+064F"),
    "u": ("\u064F", "u", "damma"),
}
# long vowels: latin -> (diacritic, carrier or None, IPA)
LONG_VOWELS = {
    "aa": ("\u064E", "ا", "aː"),
    "ëe": ("\u08F4", "ع", "əː"),   # written diacritic + ع + diacritic
    "ee": ("\u08F9", "ي", "ɛː"),
    "ée": ("\u08FA", "ي", "eː"),
    "ii": ("\u0650", "ي", "iː"),
    "oo": ("\u08F7", "و", "ɔː"),
    "óo": ("\u08F8", "و", "oː"),
    "uu": ("\u064F", "و", "uː"),
}
SUKUN = "\u0652"
SHADDA = "\u0651"   # gemination (long consonant)
# prenasalized consonants are plain letter sequences (no vowel/sukun between)
PRENASALIZED = {"mb": "مب", "mp": "مݒ", "nc": "نݖ", "nd": "ند",
                "nj": "نج", "nq": "نق", "nk": "نک", "ng": "نگ"}
