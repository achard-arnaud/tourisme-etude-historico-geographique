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
