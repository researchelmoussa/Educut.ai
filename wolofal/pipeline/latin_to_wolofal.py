#!/usr/bin/env python3
"""
latin_to_wolofal.py — wolof latin (orthographe officielle) -> wolofal (Unicode), selon
« Orthographe Wolofal » (G. Currah, révisé le 26 août 2015, directives DPLN, police Harmattan).

Règles implémentées
  consonnes   b c d f g h j k l m n ñ ŋ p q r s t w x y  -> lettres DPLN (c=U+0756, ñ=U+0767, ŋ=U+075D, p=U+0752, h=U+06BE)
  voyelles    a=◌َ à=◌ٚ ë=◌ٞ e=◌ٕ é=◌ٖ i=◌ِ o=◌ٔ ó=◌ٗ u=◌ُ  (marque sur la consonne qui précède)
  initiale    une voyelle initiale se pose sur un alif ; « aa » initial = alif seul
  longues     voyelle courte + allongeur sans signe : aa=ا  ee/éé/ii=ي  oo/óo/uu=و  ëe=ع
  sukun       sur toute consonne simple sans voyelle (finale ou devant consonne)
  géminées    consonne doublée = une lettre + chadda (voyelle au-dessus de la chadda), jamais de sukun
  prénasales  mb mp nc nd ng nj nk nq nt : paire de lettres sans sukun ; en fin de mot la 2e porte la chadda
  emprunts    ʿ->ع ḍ->ض ḥ->ح ṣ->ص ṭ->ط ẓ->ظ sh->ش dh->ذ ’->ء ; ā ī ū = voyelles longues

Limite : c'est une conversion graphémique (règles). Les noms propres et emprunts arabes peuvent avoir une
graphie consacrée différente ; le lexique ci-dessous en gère quelques-uns.
"""
import re, sys, unicodedata

CONS = {'b':'ب','c':'ݖ','d':'د','f':'ف','g':'گ','h':'ھ','j':'ج','k':'ک',
        'l':'ل','m':'م','n':'ن','ñ':'ݧ','ŋ':'ݝ','p':'ݒ','q':'ق','r':'ر',
        's':'س','t':'ت','w':'و','x':'خ','y':'ي',
        # lettres arabes (emprunts)
        'ʿ':'ع','ḍ':'ض','ḥ':'ح','ṣ':'ص','ṭ':'ط','ẓ':'ظ','’':'ء',"'":'ء',
        'ʾ':'ء','ŝ':'ش','ḏ':'ذ','ṯ':'ث'}
VOW = {'a':'َ','à':'ٚ','ë':'ٞ','e':'ٕ','é':'ٖ','i':'ِ','o':'ٔ','ó':'ٗ','u':'ُ'}
LONG = {'a':'ا','e':'ي','é':'ي','i':'ي','o':'و','ó':'و','u':'و','ë':'ع','à':'ا'}
ALIF, SHADDA, SUKUN = 'ا', 'ّ', 'ْ'
PRE = {'n':set('cdgjktq'), 'm':set('bp')}
LEX = {  # emprunts arabes intégrés tels quels (écriture arabe vocalisée)
    'as-salāmu': 'اَلسَّلَامُ', 'kadhālika': 'كَذٰلِكَ', 'ʿalaykum': 'عَلَيْكُمْ',
}
PUNCT = {',':'،', ';':'؛', '?':'؟'}
DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def tokenize(w):
    w = unicodedata.normalize('NFC', w)
    w = w.replace('ā','aa').replace('ī','ii').replace('ū','uu').replace('sh','ŝ').replace('dh','ḏ').replace('th','ṯ')
    return list(w)

def convert_word(word):
    key = unicodedata.normalize('NFC', word.lower())
    if key in LEX: return LEX[key]
    t = tokenize(key)
    out, i, n = [], 0, len(t)
    def isv(c): return c in VOW
    def read_vowel(i):
        """lit voyelle (+ longueur) en i ; renvoie (v, long, i_suivant) ou None"""
        if i < n and isv(t[i]):
            v = t[i]
            if i+1 < n and t[i+1] == v: return v, True, i+2
            if v == 'ë' and i+1 < n and t[i+1] == 'e': return v, True, i+2
            if v == 'é' and i+1 < n and t[i+1] == 'e': return v, True, i+2   # « ée »
            if v in ('o','ó') and i+1 < n and t[i+1] in 'oó' and t[i+1] != v:  # óo, oó
                return v, True, i+2
            return v, False, i+1
        return None
    # voyelle initiale
    r = read_vowel(0)
    if r:
        v, lg, i = r
        if lg and v in 'aà' and key[0] == 'a' and key[1:2] == 'a':
            out.append('\u0622')                   # « aa » initial = alif madda (آ), cf. PDF : aada = آدَ
        else:
            out.append(ALIF + VOW[v]); 
            if lg: out.append(LONG[v])
    while i < n:
        c = t[i]
        if c not in CONS:
            out.append(c); i += 1; continue
        # géminée
        if i+1 < n and t[i+1] == c and c not in ('ʿ',):
            letter, i2, mark = CONS[c], i+2, SHADDA
            r = read_vowel(i2)
            if r:
                v, lg, i3 = r; out.append(letter + mark + VOW[v]); 
                if lg: out.append(LONG[v])
                i = i3
            else:
                out.append(letter + mark); i = i2
            continue
        # prénasale
        if c in PRE and i+1 < n and t[i+1] in PRE[c]:
            nxt = t[i+2] if i+2 < n else None
            if nxt is None or isv(nxt):
                first, second = CONS[c], CONS[t[i+1]]
                r = read_vowel(i+2)
                if r:
                    v, lg, i3 = r; out.append(first + second + VOW[v])
                    if lg: out.append(LONG[v])
                    i = i3
                else:
                    out.append(first + second + SHADDA); i += 2
                continue
        # consonne simple
        letter = CONS[c]
        r = read_vowel(i+1)
        if r:
            v, lg, i3 = r; out.append(letter + VOW[v])
            if lg: out.append(LONG[v])
            i = i3
        else:
            out.append(letter + SUKUN); i += 1
    return ''.join(out)

def convert(text):
    text = unicodedata.normalize('NFC', text)
    parts = re.split(r"([^\w’'ʿʾ\-]+)", text)
    res = []
    for p in parts:
        if not p: continue
        if re.fullmatch(r"[^\w’'ʿʾ\-]+", p):
            res.append(''.join(PUNCT.get(ch, ch) for ch in p))
        elif p.isdigit():
            res.append(p.translate(DIGITS))
        else:
            res.append(' '.join(convert_word(x) for x in p.split('-') if x) if '-' in p and p.lower() not in LEX else convert_word(p))
    return ''.join(res)

if __name__ == '__main__':
    src = sys.stdin.read() if len(sys.argv) < 2 else open(sys.argv[1], encoding='utf-8').read()
    print(convert(src))
