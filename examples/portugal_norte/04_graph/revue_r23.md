# Porto · Revue des deux collectes et de la composition

[Lire la nouvelle histoire](../09_output/porto_chronologique/recit.md) · [Passages et références](../09_output/porto_chronologique/notes.md) · [Arbitrages](../09_output/porto_chronologique/revue.md)

| État | Fiches | Entrées au registre des sources | Fragments candidats | Arêtes |
|---|---:|---:|---:|---:|
| R21 | 282 | 237 | 132 | 616 |
| [R22](result_r22.json) | 352 | 293 | 202 | 763 |
| [R23](result_r23.json) | 366 | 304 | 216 | 791 |

Les identifiants de sources comptent les dossiers enregistrés. Une même publication peut être citée à plusieurs endroits. La revue de structure vérifie les raccordements. Aucune validation historique automatique, aucune promotion. 150 anciennes fiches restent sans fragment admissible dans cet inventaire. Elles sont exclues de la démonstration. La nouvelle histoire renvoie à 214 fragments distincts. Deux pistes sont réservées. On ne peut interpréter ce ratio comme la couverture de tout le projet.

## Les tests qui changent l’histoire

- **Une seule rive fondatrice** — Calem est une étape dans un itinéraire. Les deux pièces de Requiário et les mosaïques localisent des découvertes. Elles ne règlent pas l’attribution de tous les toponymes à une seule rive. F136–140.
- **Un déplacement du pouvoir par étapes** — la donation de 1120, le régime de vente des maisons en 1123 et la seigneurie royale de 1406 décrivent des pouvoirs différents. La présidence de la junte de 1808 par l’évêque ne rétablit pas la seigneurie. F147–150, F157 et F082.
- **Olival** — procuration de 1386, bail de 1388, édit de 1496, conversions forcées au niveau du royaume en 1497, cérémonies à l’Olival en 1543 et 1544, suppression du tribunal local en 1547. La liste d’Amsterdam ne constitue pas un dénombrement des départs après les persécutions. F154, F156, F160, F162 et F199–201.
- **Le financement de la navigation** — les clauses de répartition des pertes restent à trouver. Les quatre navires de 1497 et les trois navires du contrat de 1505 ne forment pas un devis commun. Témoignage de Rem et estimation de Pohle partagent la même publication. F001–004.
- **Vin et catastrophe** — une alerte en 1753 et une lettre en 1754 précèdent le séisme de Lisbonne. Création de la Compagnie en septembre 1756, révolte en février 1757. Le décret de 1986 distingue création de l’entrepôt exclusif en 1926, précédent expérimental de Régua en 1978 et exportation directe sous conditions. F027–029, F068, F107, F163–164 et F208–210.
- **Pouvoir de se coaliser** — l’appui de 1899, l’opposition à la grève en 1903 et le recours recommandé n’épuisent pas l’action ouvrière. À la maison Correia, la résistance à l’allongement du travail apporte un autre point de vue. Les cinq liens qualifiés distinguent ces épisodes. Aucun lien de parenté n’est inféré du meuble franciscain de 1766. F193–197. [Enquête de terrain](../08_questions/terrain-porto-petitions.md).
- **Qui peut encore habiter Porto ?** Les recensements de quatre anciennes paroisses montrent un recul antérieur à la poussée récente des nuitées. Commune, périmètre classé et aire métropolitaine ont des limites différentes. Les loyers des nouveaux contrats de la Sé, les changements d’usage et une série homogène des nuitées restent à collecter. F185, F189–192.

## Ce qui reste à établir

- Chronologie fine de l’occupation de la colline, statut des deux rives, tracé du franchissement de 997. Ne pas dater la fondation à partir d’un tesson isolé.
- Date d’apparition du surnom tripeiro, origine du sucre de 1518, termes des contrats italiens et allemands, montants effectivement perçus à la douane. Un voyage allégué par un cartel reste une piste.
- Confronter les décisions du cercle catholique aux votes, listes d’adhérents et paiements effectifs. Les réseaux familiaux des donateurs restent ouverts.
- Pas de nombre établi pour les morts du pont en 1809 ni de population vérifiée de la seule Sé à la dernière date du résumé. Collecter les données avant toute réintégration.

## Reproduire les contrôles à la racine du dépôt

```sh
p=examples/portugal_norte
python scripts/qa_project.py "$p"
python scripts/qa_composition_pipeline.py --check-only "$p"
python "$p/00_method/check_r19.py"
python "$p/00_method/check_r23.py"
python scripts/audit_source_coverage.py --project "$p" --catalog "$p/05_sources/catalog_r23.json" --evidence "$p/05_sources/evidence_r23.json"
python scripts/graph_loopback.py --project "$p" --catalog "$p/05_sources/catalog_r23.json" --evidence "$p/05_sources/evidence_r23.json" --plan "$p/04_graph/plan_r23.json" --run-id pt-r23 --agent codex-revue
```

Le contrôle R19 porte sur la [V4 datée](../09_output/mouture_r21.md) retrouvée au commit 74b3ba2. Une vérification supplémentaire couvre la [V4 enrichie](../09_output/report.md), ses paragraphes conservés et ses six détours. Le contrôle R23 teste les quatre états du récit parallèle, les empreintes des extraits et des paragraphes, la filiation, l’intégralité des détours et leur point de retour. R22 est un état historique antérieur à la seconde collecte. R23 est l’inventaire courant.
