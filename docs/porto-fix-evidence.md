# Porto · Contrôles de reprise PT-R26

Base de comparaison `f0e2b1a`. Les tests se lancent depuis la racine avec
`python -m unittest tests.test_recovery_integrity tests.test_porto_recovery`.
Les mutations sont temporaires. L’édition précédente reste rejouable avec
`python examples/portugal_norte/00_method/check_r24.py`.

## #146 · Ce que prouve l’extrait

Sur les 216 verbatims R23, 71 comptent moins de huit mots, la médiane vaut
neuf mots (découpage sur les espaces). La date de compilation de PT-F136
ne situe pas le relais. La clause de PT-F149 sur la vente aux habitants ne
nomme pas le représentant de l’évêque. Ces deux extraits sont déjà en réserve
dans le contrat R24. Le contrôle historique empêchait leur insertion dans
une seule édition.

Pour chaque nouvel emploi, `reader_recovery.validate_use` vérifie le lien à
l’assertion, la lecture, le repère, la portée, le contexte et l’objection.
Le test écarte les deux extraits intacts, accepte le remplacement PT-F225
puis rejette sa réaffectation, une objection absente et un contexte copié.
L’évaluation du sens reste à la charge de la personne qui relit.

## #147 · Carnets, conversations et vues

La reprise R24 couvrait déjà les 20 carnets au premier niveau, les 14 questions
et les 18 vues indexées. Deux mutations auparavant acceptées par le sommaire
échouent désormais, une conversation JSON en sous-dossier sans destination et
une vue rattachée à un arc absent. La séparation du registre en deux fichiers
reste valide. Un registre suffixé illisible déclenche une erreur.

Pour les projets avec `reprise.json`, les registres de questions sont des
listes JSON à la racine de `08_questions`. Chaque autre pièce doit figurer dans
`field_notes` avec son chemin relatif et son empreinte, puis une question
`target` ou un motif `reserve`. Les textes routés servent à lancer l’enquête.
Les photographies restent des notices en attente de revue. Les deux modes de
rédaction ne chargent aucune photo privée.

## #151 · Distribution effective des pièces

La PR #153 a raccordé le registre aux dossiers. Une mutation restait invisible,
la répétition d’un identifiant dans une affectation. La conversion en ensemble
effaçait le doublon. Le lecteur refuse désormais cet écart et rapproche le
contenu de chaque dossier de ses affectations, même si d’autres arcs reçoivent
les mêmes pièces. En retirant un fragment juste avant l’écriture du dossier,
le test échoue dans les deux modes. Les références aux sources et assertions
doivent aussi parvenir dans le dossier.

Sur Porto, `build_packets` reconstitue 13 dossiers par mode, avec 305 pièces
distinctes. La rubrique `evidence.fragment_review` distingue 209 extraits
seulement indexés, 89 avec contexte et limite explicites et 7 réserves.
Chaque emploi dans une édition exige encore la revue de portée.

## #152 · Dossiers, sommaire et questions

Le sommaire R24 rétablit les quatre rubriques historiques. Un déplacement de
fiche entre dossiers conservait toutefois un total exact tout en déconnectant
le sommaire des dossiers de rédaction. Dans les projets avec reprise explicite,
l’arc déclaré doit correspondre au répertoire. Une fiche illisible ou un
identifiant répété bloque aussi le sommaire. Les projets historiques sans ce
contrat conservent leur mode de lecture, dont le Sri Lanka après 1948 avec
six répertoires sans fiche de tête.

Le choix entre deux dossiers de même pilier dépendait du nom de fichier.
La résolution rejette désormais les dossiers ambigus, même si l’un contient
`questions.md` et l’autre `lecture.md`. Rejeu réel de la revue structurelle
avec 14 questions enregistrées, les empreintes des huit notes et zéro
protocole de recherche exécuté. Les six listes d’anomalies sont vides.

```bash
p=examples/portugal_norte
python scripts/graph_loopback.py --project "$p" --plan "$p/04_graph/plan_r24.json" \
  --catalog "$p/05_sources/catalog_r24.json" --evidence "$p/05_sources/evidence_r24.json" \
  --run-id pt-r26 --agent codex
python -m unittest tests.test_recovery_integrity tests.test_porto_recovery \
  tests.test_graph_loopback tests.test_run24_illustration_story_scaffold tests.test_run32_unified_drafting
```

Les 35 tests ciblés passent sur cette révision, y compris les essais de
non-régression sur Lille et le Sri Lanka.
