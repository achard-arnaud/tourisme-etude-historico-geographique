# Porto · Qui fait la ville ?

[Lire le récit](recit.md) · [Livre imprimable](Porto.pdf) · [Matrice des preuves](matrice.csv)

Édition candidate PT-R37. Les versions antérieures et le choix du texte canonique restent en place. La prochaine décision est la promotion éditoriale. La fusion du code ne change pas cette décision.

## Reprendre au dernier état

Chaque ligne désigne la version **cumulative** du récit sans détour. Le fichier correspondant dans [passes](passes) donne les décisions, remplacements, apports et renvois. Le [journal](journal.json) enregistre l’ordre et l’empreinte obtenus après chaque passe.

| Run | Pilier | Version | Transformation à vérifier |
|---|---|---|---|
| 27 | 01 | 2ebcd90 | Qui peut percevoir, décider et représenter les habitants ? |
| 28 | 02 | e39f09a | Franchir le Douro ou le descendre impose des investissements différents. |
| 29 | 03 | fcc13bd | Du calendrier des échanges aux prélèvements sur le vin, qui finance les ouvrages ? |
| 30 | 04 | 69964a0 | Retrouver les ménages dans les comptes, le travail et les départs. |
| 31 | 05 | e1ab720 | Distinguer accueil, appartenance et conversion contrainte. |
| 32 | 06 | c09a5f3 | Relier la défense des quais, des colonies et des régimes. |
| 33 | 07 | 891764d | Suivre les intermédiaires et les limites de chaque comparaison. |
| 34 | 08 | 2c084b3 | Séparer tradition, observation et preuve. Premier gel. |

R35 replace les cinq détours après ce gel. Voir [l’inventaire des éditions précédentes](heritage.md), le [montage](montage.json) et les figures. R36 rouvre le récit après [contrelecture](contrelecture.md). La [révision](revue.json) part de l’empreinte HIL-08. Le montage courant exige désormais celle de R36. R37 fixe les fichiers livrés dans [le contrôle externe](../../00_method/review_r37.json).

## Ce qui change à la lecture

Dans les Traversées, le saut de dix ans entre le Brésil et le retour de Pierre laisse au lecteur le soin de deviner l’enjeu du siège. Le récit reconstitue la succession, la Charte et l’exil. La convention d’Évoramonte en mai 1834 sépare la délivrance de la ville de l’issue du conflit. Le départ des religieux est documenté. La fonction hospitalière attribuée au monastère ne l’est pas par cet extrait.

Le panneau de Bragança donnait une destination à Montesinos. La crise de 1580 et les Cortes de Tomar expliquent maintenant sous quelle autorité il grandit. Les bannissements lillois éclairent ce qu’un acte d’expulsion permet de savoir. Ils ne documentent aucun passage personnel à Lille.

## Preuves et limites

Les 524 lignes de la matrice relient 347 fragments distincts aux passages et rappels. Sept des 27 réserves antérieures sont reprises avec motif. Les [20 autres](reserves.json) restent à part. La contrelecture examine aussi les 113 contributions signalées comme minces. Le [graphe complémentaire](graphe.json) relie les 62 nouveaux fragments aux assertions. Les extraits et localisateurs sont dans les passes, le montage et la révision. Ce complément reste distinct des registres historiques. Voir aussi les limites de sources signalées dans #155.

Le contrôle automatique vérifie les liens, l’ordre et la conservation des données. La pertinence de chaque rapprochement relève de la relecture critique. Les réassemblages intégraux et les contrelectures ciblées ne certifient pas huit lectures humaines exhaustives de toutes les archives.

## Reproduire depuis la racine

Le rejeu textuel utilise la bibliothèque standard. Pour le PDF, installer les polices DejaVu core et extra, ReportLab 4.4.9 et PyMuPDF 1.26.6. Utiliser un répertoire neuf pour chaque export.

```bash
r=examples/portugal_norte/09_output/porto_reconstruction
tmp=$(mktemp -d)
for n in {1..8}; do
  python scripts/replay_narrative.py "$r" --core --until "$n" --export "$tmp/$n"
done
python scripts/replay_narrative.py "$r" --core --reviewed --export "$tmp/revu"
python scripts/replay_narrative.py "$r"
python -m unittest tests.test_offline_edition
python scripts/render_narrative.py "$r/recit.md" "$tmp/Porto.pdf"
python scripts/check_narrative_pdf.py "$r/recit.md" "$tmp/Porto.pdf"
```

L’option --write du rejeu complet régénère les cinq sorties textuelles après comparaison avec les empreintes. Le rendu PDF est séparé. La CI compare deux rendus dans le même environnement et vérifie l’ordre des paragraphes dans le PDF livré et dans le PDF reconstruit.
