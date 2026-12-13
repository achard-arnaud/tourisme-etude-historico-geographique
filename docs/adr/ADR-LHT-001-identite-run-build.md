# ADR-LHT-001 — Séparer identité du voyage, données, run et build

Statut : **proposé** · 13 décembre 2026 · Autorité d'acceptation non documentée · Issue #106, dépendances #102, #103, #112–#114.

## Contexte

La création refuse désormais un répertoire non vide ; l'audit du dernier manifeste peut filtrer par projet mais son périmètre est limité. Des tests ont modifié des données suivies (#103). Le titre d'un voyage ne suffit pas à distinguer deux séjours ou à reconnaître une reprise. Un changement du moteur doit pouvoir être distingué des résultats d'un cas.

## Proposition

Donner des identités distinctes au voyage/cas, à l'arc, au run et à la tentative ; faire explicitement choisir ou résoudre new/resume/ambiguous/needs_identity avant mutation. Les données persistantes, les sorties et journaux de run et la version du moteur sont séparables et épinglées ; les tests utilisent des répertoires isolés. Le répertoire final, le schéma d'identité et l'éventuel stockage privé sont à spécifier avant migration.

Archive, restauration et plan de suppression exigent inventaire, dépendances, identité exacte, preuve de préservation et contrôle des effets. Une cible ou une autorisation de suppression réelle n'est pas fournie ici ; aucune purge n'est impliquée. L'échec d'un contrôle bloque l'opération dépendante, pas les lectures.

## Options examinées aujourd'hui

1. Maintien dans dépôt unique : simple à versionner, mais états et données de tests peuvent se mélanger.
2. Cas entièrement externes : isolation possible, mais portabilité et gestion des références doivent être construites.
3. **Hybride proposé** : moteur/version dans Git, données et runs séparés selon sensibilité ; coût de configuration et continuité à tester.

## Conséquences et validation

Bénéfice attendu : reprise reproductible et réduction des collisions ; coûts : migration, contrôle d'accès, sauvegarde et audit de références. Tester deux voyages de même nom, reprise après interruption, collision, chemin symbolique, isolation des corpus, et restauration sans effet sur l'autre cas. Mesurer ce qui survit à un moteur indisponible. Réexaminer si portabilité insuffisante ou si coûts d'isolation excèdent les risques observés. Pas d'acceptation ni de migration attestée.

Références : [mandat](../MANDAT_VISION.md), [README](../../README.md), PR #101 et #105, #102–#103, #112–#114. Voir ADR-LHT-002 et 004.
