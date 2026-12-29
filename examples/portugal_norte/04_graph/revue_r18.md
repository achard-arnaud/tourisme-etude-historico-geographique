# PT-R18 • Revue et travaux restant à faire

[Enquête](../01_arcs/enquete_r18.md) · [Registre](../05_sources/registre_r18.md) · [Résultat calculé](result_r18.json)

250 fiches examinées, dont PT-C214 à PT-C250 nouvelles. 171 nœuds, 557 arêtes, 209 références. Aucun lien pendant ni isolement. Les 34 index thématiques supplémentaires ne comptent pas comme preuves. 100 fiches candidates dans le lot cumulé, 150 hors couverture, 168 propositions de revue sans promotion. F081 et F082 reposent sur la même étude. F091, F092 et F100 partagent une source. F083 est une proclamation en transcription. Les autres nouveautés sont des synthèses ou notices. Les empreintes garantissent la stabilité des extraits enregistrés, pas la véracité des récits.

## Priorité 1 • Ce qui pourrait changer l'explication de Porto

- [ ] **Sé et municipalité** (C214–216). Comparer foral, contrat de 1406 et livres de rentes du chapitre avec les dépenses municipales. Si les parcelles urbanisées dépendent surtout de bailleurs laïcs, réduire le rôle foncier prêté au clergé. Identifier les financeurs de la confrérie des Clérigos.
- [ ] **Vin et catastrophe** (C181–183, C217–219). Comparer requêtes, prix au producteur, exportations et marges des maisons britanniques de 1745 à 1765. Un projet identique avant 1755 affaiblirait fortement la thèse d'une réforme conçue après le désastre.
- [ ] **Blocus et libéralisme** (C227–240). Confronter manifestes Porto et Lisbonne, correspondance des négociants, archives de la Junta et membres du Sinédrio. Si le trafic reprend sans eux, mesurer les pertes de commission. Si les dirigeants ne sont pas exposés, privilégier la crise de représentation. Contrôler les entrées britanniques réelles en 1806–1811.
- [ ] **Porto industriel** (C244, C249). Cartographier Douro, Gaia, Matosinhos et Leixões avec tonnages, chemin de fer, usines, conserveries, ilhas et destinations des relogés. Une hausse simultanée des deux ports contredirait un remplacement simple.

## Priorité 2 • Comparaisons encore ouvertes

- [ ] **Union ibérique**. Lire les chapitres de Tomar de 1581 avec les nominations et recettes de Porto avant et après 1640. Identifier ce que le changement de roi modifie réellement.
- [ ] **Langue** (C220–223). Échantillonner à genre constant les actes de Tui, Valença, Porto et Lisbonne. Distinguer remplacement du latin, choix de chancellerie, imprimerie et prononciations locales.
- [ ] **Archipels** (C109, C113, C174, C224–226). Lire concessions, registres de captifs, fiscalité et fret. Documenter les situations de peuplement avant établissement européen, la résistance canarienne, les sociétés créoles et les maisons de Porto effectivement impliquées.
- [ ] **Dictature et sortie de l'empire** (C241–250). Comparer archives PIDE, presse censurée, recensements, émigration et mobilisation. Distinguer guerre, révolution de 1974, décolonisation et intégration européenne de 1986. Ajouter les grèves, l'opposition catholique et les transferts des émigrés.
- [ ] **Alimentation et hinterland**. Tester le rôle du rail du Douro et de Leixões dans le coût du sel et de la morue livrés à Bragança. Distinguer la pêche, la transformation et la redistribution depuis Porto.

## Reproduire depuis la racine
```bash
p=examples/portugal_norte
python scripts/qa_project.py $p
python scripts/graph_link_audit.py $p
args="--project $p --catalog $p/05_sources/catalog_r18.json --evidence $p/05_sources/evidence_r18.json"
python scripts/audit_source_coverage.py $args >/tmp/a18
python scripts/graph_loopback.py $args --plan $p/04_graph/plan_r18.json --run-id pt-r18 --agent codex-revue > /tmp/res18
```
