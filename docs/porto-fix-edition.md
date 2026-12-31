# Porto · Revues de l’édition et contrôles de reprise

Révision de départ `f0e2b1a`. Les 329 tests initiaux réussissaient. Les contrôles suivants visent les défauts restants après la PR #153. Les livres antérieurs gardent leurs octets.

## #148 · Rappel vérifié au paragraphe

Le cas de Rio de Onor distingue deux défauts. Sur l’ancienne chronologie, les deux références ne restituaient pas la taille du bois et le paiement en vin. La candidate suivante les restitue en B1 et E4. Son validateur vérifiait néanmoins l’existence du chapitre de retour et sa lettre, puis cherchait un témoin seulement dans le chapitre d’accueil. Il acceptait même un tableau de retour vide. Un autre contrôle rejetait plus tard le chapitre vide, mais la suppression de la relation dans un chapitre non vide restait invisible après remontage.

Le contrat commun de `scripts/edition_review.py` vérifie deux paragraphes distincts et les pièces de chacun. Pour Porto, les quatorze rapprochements relus se trouvent dans `00_method/review_r25.json`. Les adresses suivent les paragraphes du récit et les références suivent les pièces du registre. L’empreinte porte sur les deux paragraphes complets, leurs références, le choix de montage et la route qui contient notamment le mécanisme et le pilier. Toute modification appelle une nouvelle lecture avant de renouveler l’empreinte avec `review_digest`. La reconstruction ne renouvelle aucune empreinte de revue.

Ces rapprochements comprennent des comparaisons. Ainsi le bac de Moledo (A3-02) bénéficie de terres et l’assistance du tiers-ordre (B2-05) de cotisations. Le financement est le terme commun. Les deux formes ne descendent pas l’une de l’autre. Pour PT-Q09 le passage de la corde de halage (D1-02) à la gare (E2-01) reste indirect, l’éviction des bateliers étant traitée en D4-07. Pour PT-Q13, des séchoirs de morue aux exploitations sucrières, les rapports de travail diffèrent radicalement. Il faut relire ces limites dans toute réécriture.

`python -m unittest tests.test_edition_review tests.test_porto_recovery` a réussi (8 tests à cette étape). Remplacer « devoir du vin » par « devoir du pain » en E4-07 à références et décompte constants invalide la revue de PT-Q03. Sont aussi rejetés un chapitre de rappel vide, un témoin absent du rappel et un changement de mécanisme.

## #149 · Édition de lecture et manuscrit canonique

Le chemin canonique pointait vers `09_output/report.md`. La reconstruction R25 vérifiait sa propre sortie, mais pouvait renouveler en même temps le texte et son manifeste avec `--write`. Elle ne vérifiait pas le titre de la section d’accueil déclaré par chaque détour.

`00_method/edition_r25.json` fixe hors du dossier de rendu le chemin et l’identité de la candidate, ainsi que les SHA-256 du récit et du manifeste. Le contrat commun compare l’ensemble des sorties reconstruites avant toute écriture. Le manifeste relie les sept fichiers au montage, aux parties et aux deux séries de dossiers d’écriture. Le remontage vérifie en outre, pour les cinq détours, le titre d’accueil, le corps, les assertions et le début du paragraphe de retour. La comparaison finale porte sur les octets rendus. Le contrôle porte ici sur le Markdown et ses annexes, le PDF historique étant une exportation distincte.

Le mode `--write` restaure uniquement une édition conforme à la revue. Pour un autre livre, garder un répertoire et des empreintes propres. Ne jamais modifier les empreintes historiques pour substituer une édition à une autre.

La même commande de tests a réussi (11 tests à cette étape). La substitution du texte valide de `porto_chronologique`, même avec sa nouvelle empreinte locale, échoue. Un autre répertoire, une collision avec la sortie canonique et une modification des annexes ou du manifeste échouent également.
