# Intégration du récit Lille — suivi

## Périmètre et état

Après l'accord de l'utilisateur sur les axes et la poursuite, la passe relie les six claims précédemment isolés à des relations circonscrites, ajoute un claim hydrographique propre et 14 propositions factuelles 030–043 relatives à la Bourgogne, Lille, Ath, les échanges coloniaux et Malplaquet. Les sources du comparateur Sri Lanka sont réemployées à leur échelle ; aucune relation commerciale nominative Lille–Ceylan n'est inventée.

Le récit long de lecture et le chapitre Bourgogne–1715 ont été réconciliés dans `09_output/Lille_histoire_longue_integrale_candidat.md`, copié dans le fichier canonique `09_output/report.md`. « Canonique » est ici un chemin de référence technique : le document reste une rédaction candidate, sans validation historiographique exhaustive. L'export `09_output/Lille_canonical_reader.html` est généré depuis ce fichier, sans annexe candidate automatique. Les trois détours Ath, Wijnendale et Ceylan sont promus comme passages existants avec filiation et placement ; 11 autres restent candidats. Voir les audits de rétention, de sources et de filiation dans `08_questions/`.

## Contrôles

- Graphes : 71 nœuds, 55 relations, 43 assertions, 57 sources ; zéro endpoint non résolu et zéro assertion isolée selon le précontrôle. Les 13 composantes séparées ne sont pas reliées artificiellement : aucune conclusion de causalité globale n'en découle.
- `qa_project.py examples/lille` et `qa_composition_pipeline.py examples/lille --check-only` : OK, trois détours tracés.
- `python -m unittest discover -s tests -q` : 323 tests OK.
- Audits skill, workflow et contexte : OK ; les deux derniers ciblent les manifests existants du Sri Lanka, non la présente passe.
- Contrôle de conservation : 39 liens d'origine préservés et 16 liens internes résolus ; inspecter `audit_retention_lecture_integrale.md` pour le détail.
- `audit_reader_lineage.py` inventorie les URL dans des sections et ne démontre ni l'adéquation des sources ni la traçabilité complète des paragraphes.
- L'export HTML est techniquement généré depuis le Markdown avec hashes et son graphe synchronisé. Vérification statique : liens internes résolus ; contrôle visuel par navigateur non disponible dans cet environnement.

## Limites historiques

Le périmètre des sources de nombreux passages de la première version longue reste à examiner. La BnF textile n'est consultée qu'en extrait indexé ; la divergence 1236/1237 est conservée ; les résumés Oxford sont des résumés, non des textes intégraux. Les comparaisons de rentabilité manquent de séries compatibles ; l'effet chiffré des flux coloniaux sur Lille n'est pas établi. Le statut des 11 anciens détours et la validation historiographique complète restent ouverts.
