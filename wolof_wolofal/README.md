# Wolof (Latin) ⇄ Wolofal mapping

- `mapping.csv` / `mapping.json` – the table (consonants, vowels, long vowels, prenasalized, markers).
- `mapping.py` – the same data as Python dicts. `wolofal.py` – rule-based converters. `test_wolofal.py` – tests.

Source: DPLN 1990 standard (G. Currah, *Orthographe Wolofal*, 2015) as reproduced on Wikipedia.
www.omniglot.com could not be fetched (Cloudflare bot check) – cross-check against Omniglot's chart.

Known limits: sukun placement and shadda on prenasalized clusters are inconsistent in the source
tables; vowel-initial long vowels other than aa, loan-letter values, and obsolete diacritic variants
(U+065C/065D) are not disambiguated. Not validated on real manuscripts.

```
python3 -I test_wolofal.py
```
