# Documentation du projet

Ce répertoire conserve les décisions, spécifications et preuves du moteur d'enquête. Un document présent ne prouve ni implémentation, ni validation d'un récit.

- **Mandat** : [vision historico-géographique](MANDAT_VISION.md) — but et limites de l'enquête.
- **Produit** : [PRD multi-voyage](product/PRD-001-enquete-multivoyage.md) — problèmes, publics, exigences, mesures et incréments proposés.
- **Décisions d'architecture** : [registre ADR](adr/README.md) — options, conséquences et statuts ; un ADR proposé ne modifie pas les contrats existants.
- **Architecture et exploitation** : [architecture](architecture.md), [routage agents](agent_routing.md), [source policy](source_policy.md), [SOP side stories](SOP_SIDE_STORIES.md).
- **Qualité et preuves d'exécution** : manifests RUN, QA et TDD à la racine de docs, qui restent des états historiques datés et non l'état actuel implicite.
- **Cas et runs** : `examples/` et dossiers de projet existants ; les rapports et données d'un voyage ne sont pas un standard commun.

Les nouveaux documents sont rangés par type sans déplacement rétroactif des fichiers existants. Une migration exige un inventaire et une stratégie de compatibilité. Les issues suivent le travail et les documents portent les contrats ; une issue ouverte n'établit pas l'adoption.

Le PRD exprime les besoins ; les ADR proposent les décisions ; les spécifications et tests démontrent ensuite l'implémentation. Approbation éditoriale, revue de preuves et contrôles techniques restent distincts.
