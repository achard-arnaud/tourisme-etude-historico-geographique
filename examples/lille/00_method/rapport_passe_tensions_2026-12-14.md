# Passe Lille — tensions de puissance et d'échanges

Date : 2026-12-14. Base de travail : branche dev, commit 86259dd37c31e33d405582a7da06c4bb8beb65e2. Périmètre : questions et prétentions de la conversation, Bourgogne–1715, comparateur Sri Lanka. Les cinq axes de lecture sont approuvés par l'utilisateur ; la source, le fait, le lien causal et le texte conservent leurs propres niveaux de vérification.

## Réalisé

- Revue de 18 claims préexistants, registre des écarts et trois relations dépassant leur preuve retirées.
- 10 nouveaux claims bornés 019–028, neuf sources initiales et neuf sources de corroboration, compléments de nœuds et de relations ; HIL 03, 06, 07 et 08, analyse des tensions et contre-exemples.
- Texte autonome de travail `09_output/Lille_bourgogne_puissances_candidat.md`, en plus du rapport canonique ; comparateur sri-lankais du dossier Run41. Un texte candidat ne prouve ni validation intégrale du corpus, ni promotion canonique, ni mise à jour des exports HTML.
- La date de clôture de A03 est étendue à 1715, avec rupture interne en 1667–1668 ; la scission future en deux arcs demeure possible.
- Fixture de tests isolant l'état ancien de Lille : les tests de détection des lacunes demeurent indépendants des nouveaux contenus.

## Validation

- `python -m unittest discover -s tests -q` : 323 tests OK.
- `python scripts/qa_project.py examples/lille` : OK, 28 claims, 41 sources, 45 nœuds, 31 relations, 0 avertissement.
- `python scripts/qa_composition_pipeline.py examples/lille --check-only` : OK, 0 référence de graphe non résolue, mais 6 claims orphelins ; contrôle structurel, pas validation causale ni validation du chapitre autonome.
- `python scripts/audit_skill.py .`, `python scripts/audit_workflow.py --latest`, `python scripts/audit_context_budget.py --latest` : OK ; les deux derniers ciblent les manifests existants du Sri Lanka et ne constituent pas une validation de cette passe Lille.

## Limites et prochaine passe

Rapprocher chaque proposition narrative d'un claim/fragment accessible, résoudre les 6 claims orphelins sans forcer une causalité, compléter les vérifications des claims antérieurs encore non vérifiés et la divergence de date de C-LIL-001, créer les side stories et leur filiation, puis refaire preflight, scaffold, raccord aux autres périodes et export lecteur avant toute promotion du récit. Ne pas interpréter le succès des scripts comme approbation historiographique.
