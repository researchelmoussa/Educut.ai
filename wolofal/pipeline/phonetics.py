#!/usr/bin/env python3
"""
phonetics.py — vérification PHONÉTIQUE de la correspondance wolof latin <-> wolofal.

Deux analyseurs indépendants produisent chacun une suite de phonèmes :
  phonemes_from_latin(mot)     : à partir de l'orthographe latine
  phonemes_from_wolofal(mot)   : à partir du texte wolofal (Unicode), SANS passer par le latin
Si les deux suites sont identiques, le wolofal écrit code bien les mêmes sons que le latin.
Les valeurs API sont celles du tableau du PDF « Orthographe Wolofal » (Currah 2015).
"""
import unicodedata, re

IPA_C = {'b':'b','c':'c','d':'d','f':'f','g':'g','h':'h','j':'ʤ','k':'k','l':'l','m':'m','n':'n','ñ':'ɲ','ŋ':'ŋ',
         'p':'p','q':'q','r':'ɾ','s':'s','t':'t','w':'w','x':'x','y':'j'}
IPA_V = {'a':'ɜ','à':'a','ë':'ə','e':'ɛ','é':'e','i':'i','o':'ɔ','ó':'o','u':'u'}
PRE = {'n':set('cdgjktq'), 'm':set('bp')}
PRE_IPA = {('m','b'):'ᵐb',('m','p'):'ᵐp',('n','c'):'ᶮc',('n','d'):'ⁿd',('n','g'):'ᵑg',('n','j'):'ᶮʤ',
           ('n','k'):'ᵑk',('n','q'):'ᶰq',('n','t'):'ⁿt'}
VOWELS = set(IPA_V)

# ---------- latin -> phonèmes ----------
def phonemes_from_latin(word):
    t = list(unicodedata.normalize('NFC', word.lower())); n = len(t); i = 0; out = []
    def vowel(i):
        if i < n and t[i] in VOWELS:
            v = t[i]
            if i+1 < n and (t[i+1] == v or (v == 'ë' and t[i+1] == 'e') or (v == 'é' and t[i+1] == 'e')
                            or (v in 'oó' and t[i+1] in 'oó')):
                return IPA_V[v] + 'ː', i+2
            return IPA_V[v], i+1
        return None, i
    while i < n:
        c = t[i]
        if c in VOWELS:
            v, i = vowel(i); out.append(v); continue
        if c not in IPA_C: i += 1; continue
        if i+1 < n and t[i+1] == c:                       # géminée
            out.append(IPA_C[c] + 'ː'); i += 2; continue
        if c in PRE and i+1 < n and t[i+1] in PRE[c] and (i+2 >= n or t[i+2] in VOWELS):
            out.append(PRE_IPA[(c, t[i+1])]); i += 2; continue
        out.append(IPA_C[c]); i += 1
    return out

# ---------- wolofal -> phonèmes ----------
L2C = {'ب':'b','ݖ':'c','د':'d','ف':'f','گ':'g','ھ':'h','ه':'h','ج':'j','ک':'k','ك':'k','ل':'l','م':'m','ن':'n',
       'ݧ':'ñ','ݝ':'ŋ','ݒ':'p','پ':'p','ق':'q','ر':'r','س':'s','ت':'t','و':'w','خ':'x','ي':'y'}
M2V = {'َ':'a','ٚ':'à','ٞ':'ë','ٕ':'e','ٖ':'é','ِ':'i','ٔ':'o','ٗ':'ó','ُ':'u'}
SHADDA, SUKUN, MADDA = 'ّ', 'ْ', 'ٓ'
EXT = {'ا':set('aà'), 'ي':set('eéi'), 'و':set('oóu'), 'ع':set('ë')}

def units(word):
    s = unicodedata.normalize('NFD', word); us = []
    for ch in s:
        if unicodedata.category(ch) == 'Mn' and us: us[-1][1].add(ch)
        else: us.append([ch, set()])
    return us

def phonemes_from_wolofal(word):
    us = units(word); out = []; last_v = None; k = 0; n = len(us)
    while k < n:
        b, m = us[k]
        v = next((M2V[x] for x in m if x in M2V), None)
        if b == 'ا':
            if k == 0:
                if MADDA in m: out.append(IPA_V['a'] + 'ː'); last_v = None
                elif v: out.append(IPA_V[v]); last_v = v
                k += 1; continue
            if not m and last_v in EXT['ا'] and out and not out[-1].endswith('ː'):
                out[-1] += 'ː'; last_v = None; k += 1; continue
        if not m and b in EXT and last_v in EXT[b] and out and not out[-1].endswith('ː'):
            out[-1] += 'ː'; last_v = None; k += 1; continue
        if b == 'ع' and not m and last_v == 'ë': k += 1; continue
        c = L2C.get(b)
        if c is None: k += 1; continue
        # prénasale : n/m nu suivi d'un arrêt compatible portant voyelle ou chadda
        if c in PRE and not m and k+1 < n:
            b2, m2 = us[k+1]; c2 = L2C.get(b2)
            if c2 in PRE[c] and (SHADDA in m2 or any(x in M2V for x in m2)):
                out.append(PRE_IPA[(c, c2)])
                v2 = next((M2V[x] for x in m2 if x in M2V), None)
                if v2: out.append(IPA_V[v2]); last_v = v2
                else: last_v = None
                k += 2; continue
        if SHADDA in m: out.append(IPA_C[c] + 'ː')
        else: out.append(IPA_C[c])
        if v: out.append(IPA_V[v]); last_v = v
        else: last_v = None
        k += 1
    return out

def ipa(tokens): return ''.join(tokens)
