# Porto · Qui fait la ville ?

**[Lire le livre en PDF](Porto.pdf)** · [Récit Markdown](recit.md) · [Écarts par chapitre](ecarts.md) · [Matrice](matrice.csv)

Au seuil d’une maison de Porto, deux voisins discutent du prix. En 1123, l’évêque ou son officier doit autoriser la vente. Huit siècles plus tard, la ville rapproche hébergements et compteurs d’eau pour décider où limiter les locations de courte durée. Entre ces deux portes, qui a gagné le droit de disposer de la ville ?

## Où reprendre

PT-R38 enregistre la [validation du commanditaire](../../00_method/runs/PT-R38.json) pour le [livre R37](../porto_reconstruction/recit.md) et les décisions sur les vingt réserves. Cette édition est désormais protégée comme texte canonique. Les réserves restent motivées, y compris les ancrages remplacés. R47 est la nouvelle version proposée à la lecture. Elle ne modifie aucun fichier du livre approuvé.

Le [journal](journal.json) donne l’empreinte du récit entrant et sortant. Les textes de remplacement et les observations se trouvent dans chaque passe. Les huit contrôles portent sur le même récit de 156 paragraphes. Il y a eu 108 réécritures sur 96 paragraphes distincts. Les cinq détours ont été traités après le gel R46, dont treize paragraphes repris. Le [montage](montage.json) indique les seuils et retours, puis les corrections de la matrice. Une prochaine révision peut repartir de R46 sans réintroduire les détours.

| Run | Dossier | Commit | Paragraphes repris | Exemple de changement |
|---|---|---|---:|---|
| R39 | [Institutions](passes/01.json) | 650a033 | 25 | La représentation des villes en 1254 précède le conflit sur l’enquête de 1258. L’article 65 de 1976 ramène la question du logement au revenu du foyer. |
| R40 | [Géographie](passes/02.json) | 129f8e9 | 10 | À la double hauteur du pont répond le trajet possible du métro entre les deux rives, au-dessus des quais. |
| R41 | [Économie](passes/03.json) | bcf1acd | 12 | Au Carmo, le rapport documente l’autorisation d’une vente immobilière. Le financement des repas par la billetterie reste à prouver. |
| R42 | [Société](passes/04.json) | 9ce09c5 | 12 | Auparavant donnée pour acquise, la date d’achèvement des six mille logements est confrontée au décompte de Martins. |
| R43 | [Religion](passes/05.json) | 9bf2445 | 11 | La réaffectation de la synagogue du Tránsito permet de relire l’Olival. La maison hébraïque visitée à Tolède demeure distincte. |
| R44 | [Conflits](passes/06.json) | 320b933 | 12 | Une invitation du musée redonne une trajectoire politique à Maria José Ribeiro. Son lieu de détention reste inconnu. |
| R45 | [Circulations](passes/07.json) | be81f19 | 11 | En 1595, le contrat d’affrètement prévoit un ravitaillement au Brésil avant l’Angola. En 1808, la lettre est donnée à Salvador avant l’installation de la cour à Rio. |
| R46 | [Historiographie](passes/08.json) | f66ab5b | 15 | La date du foral est distinguée de celle du parchemin conservé. Le total de 1753 ne permet plus de conclure à la stabilité des commandes. |

## Qu’a-t-on réellement relu ?

À chaque tour, lecture dans l’ordre du tronc complet reçu de la passe précédente et d’un dossier local réunissant les notices, assertions, localisateurs, extraits et limites du pilier. Les dossiers croisent les rubriques des fiches et les emplois de la matrice. Dix notices sans assertion ont été rattachées pour examen. Les nombres ne s’additionnent pas, car plusieurs piliers partagent des pièces.

La lecture des **originaux externes reste partielle**. Les dossiers n’incluent pas le texte de tous les livres. La vérification à distance a porté sur 330 adresses HTTPS distinctes. Les réponses ont fourni 88 PDF et 122 pages web avec au moins 300 caractères extraits. Pour 28 adresses le texte était trop court ou absent et pour 92 le téléchargement n’a pas abouti. Une page accessible peut être une notice ou un écran intermédiaire. Les photos de terrain signalées dans les registres ne sont pas livrées avec les originaux. Les lectures ciblées d’articles, de notices et de passages des livres sont complétées par une recherche automatique sur le texte extrait. Celle-ci ne vaut pas lecture intégrale des publications.

- [Accès aux 407 références](sources.csv) donne les résultats par source, les empreintes des réponses obtenues et le volume de texte. Les URL sont regroupées sans les numéros de page. Les repères précis restent dans la matrice.
- [Collation des 367 fragments de départ](collation.csv) distingue 236 extraits retrouvés, 31 sans correspondance et 100 sans texte à comparer. Le test recherche le passage continu après normalisation Unicode NFKC, casse, espaces et ponctuation. Une absence peut tenir à l’OCR ou à la mise en page. Un résultat positif ne prouve ni l’interprétation ni l’indépendance d’un second témoin.
- [Complément de preuves](graphe.json) contient 28 passages contrôlés sur le texte obtenu et deux notices locales de terrain. Pour ces deux dernières, le texte reproduit est le résumé du registre. Seule l’attribution des références au musée est retenue.
- Les 554 emplois de la matrice relient 377 fragments distincts au récit. La colonne « notice_historique » conserve les réserves du registre, parfois trop générales. « borne_assertion » indique la portée de l’énoncé et « limite » l’objection retenue pour le passage. Ainsi F169 est limité au départ des moines. Les données historiques restent inchangées.

À reprendre en priorité lors d’une nouvelle collecte, le tableau 7 de *Construção clandestina* (PT-S224, HTTP 503), les états de livraison des treize quartiers et les originaux des panneaux du centre séfarade. La comparaison doit distinguer mise en chantier, livraison et entrée des ménages.

## Reproduire depuis la racine

Le rejeu du texte fonctionne hors ligne avec Python. Les commandes suivantes exportent le dossier local complet de chaque pilier et son manuscrit après révision. Les extraits soumis à restriction restent dans les registres du projet. Les téléchargements externes ne sont pas redistribués.

```bash
r=examples/portugal_norte/09_output/porto_passages
tmp=$(mktemp -d)
for n in {1..8}; do
  python scripts/revise_narrative.py "$r" --dossier "$n" > "$tmp/dossier-$n.json"
  python scripts/revise_narrative.py "$r" --until "$n" --export "$tmp/$n"
done
python scripts/revise_narrative.py "$r"
python scripts/revise_narrative.py "$r" --export "$tmp/livre"
python -m unittest tests.test_revision tests.test_offline_edition
python scripts/render_narrative.py "$tmp/livre/recit.md" "$tmp/livre/Porto.pdf"
python scripts/check_narrative_pdf.py "$tmp/livre/recit.md" "$tmp/livre/Porto.pdf"
```

Le PDF utilise DejaVu core et extra, ReportLab 4.4.9 et PyMuPDF 1.26.6. La CI compare deux rendus dans le même environnement et vérifie l’ordre des paragraphes du PDF livré et du livre régénéré. Le contrôle final des fichiers utilise les [empreintes de R47](../../00_method/review_r47.json).
