# wolofal_prep — préparer une page de wolofal pour la lecture

Prend une photo/scan de page et produit, **ligne par ligne**, des images nettoyées et agrandies
(lumière uniforme, bruit réduit, contraste renforcé, redressement), plus un rapport de qualité.

```bash
pip install -r requirements.txt
python wolofal_prep.py page.jpg -o out/                 # 1 PNG par ligne
python wolofal_prep.py page.jpg -o out/ --halves        # + moitié droite / gauche (sens RTL)
python wolofal_prep.py page.jpg -o out/ --corners "x1,y1,x2,y2,x3,y3,x4,y4"   # redresser la perspective (HG,HD,BD,BG)
```

## Sorties
| Fichier | Contenu |
|---|---|
| `lines/line_NN.png` | ligne nettoyée, agrandie (≈260 px par ligne, réglable `--target-pitch`) |
| `lines/line_NN_bw.png` | version noir/blanc (masque d'encre) |
| `lines/line_NN_R.png`, `_L.png` | moitiés droite/gauche avec `--halves` (lire R puis L) |
| `page_clean.png`, `page_binary.png` | page entière nettoyée / binarisée |
| `contact_sheet.png` | planche de contrôle (les lignes se chevauchent à cause de la marge pour les voyelles) |
| `report.json` | angle corrigé, pas de ligne en pixels source, netteté par ligne, **WARNING** si trop petit |

## Étapes
1. chargement (EXIF) + correction de perspective optionnelle (`--corners`)
2. redressement (angle estimé par profil de projection)
3. aplatissement de l'éclairage (division par le fond estimé : supprime ombres et dégradés)
4. débruitage (non‑local means)
5. contraste (CLAHE + étirement noir/blanc)
6. binarisation adaptative (Sauvola)
7. découpe en lignes (pas de ligne par autocorrélation, coupures aux vallées du profil)
8. rognage avec marge de 30 % du pas (garde les signes de voyelles au‑dessus/en dessous) + agrandissement Lanczos + netteté légère
9. rapport

## Limite importante
L'agrandissement **n'ajoute pas de détail**. Si `report.json` contient un `WARNING`
(pas de ligne < 70 px source), les petites marques de voyelles ne sont pas récupérables :
refaire la photo/le scan.

## Pour de meilleures entrées
- ≥ 300 dpi (un mot ≈ 100 px de haut), page à plat, sans compression forte
- lumière uniforme, sans ombre ni reflet ; cadrage droit
- un fichier par page ; au besoin un gros plan par demi‑ligne
