# PT-R17 • Revue du 29 décembre 2026

[Enquête](../01_arcs/enquete_r17.md) · [Registre](../05_sources/registre_r17.md) · [Sortie de revue](result_r17.json)

Le jour de terrain à Bragança délimite la session. Le catalogue indexe des extraits consultés, sans copie intégrale des documents. 18 fragments de première main, y compris citations et traductions, 15 d’études et 30 institutionnels. Les 24 liens INDEX_THEME sont des index thématiques et ne comptent pas comme corroboration.

163 nœuds, 486 arêtes. Aucun nœud ou énoncé isolé. Sur 213 fiches, 63 ont une pièce candidate dans ce lot. Les 150 autres, dont 43 questions, restent hors couverture du paquet. Les 97 propositions automatiques ne sont pas promues. Priorités de relecture humaine par risque de surinterprétation :

1. Lire les clauses de perte et de répartition de 1505 avant toute conclusion sur le porteur du risque.
2. Dater le paiement en vin et retrouver une décision municipale locale avant de comparer les sanctions.
3. Reconstituer les séries douanières Porto et Lisbonne. Ne pas additionner deux simulations incompatibles.
4. Appareiller contrats et livraisons à Galle et Freixo, puis volumes par produit et origine pour la morue.

Reproduction à la racine du dépôt

```bash
p=examples/portugal_norte
python scripts/qa_project.py $p
python scripts/graph_link_audit.py $p
args="--project $p --catalog $p/05_sources/catalog_r17.json --evidence $p/05_sources/evidence_r17.json"
python scripts/audit_source_coverage.py $args >/tmp/coverage17.json
python scripts/graph_loopback.py $args --plan $p/04_graph/plan_r17.json --run-id pt-r17 --agent codex-revue > /tmp/revue17.json
```
