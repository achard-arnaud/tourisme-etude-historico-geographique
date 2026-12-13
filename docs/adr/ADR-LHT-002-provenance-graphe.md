# ADR-LHT-002 — Relier les claims et relations à des preuves localisables

Statut : **proposé** · 13 décembre 2026 · Autorité non documentée · Issue #107, dépendances #100, #115, #116.

## Contexte et choix proposé

Le modèle actuel décrit source, rôle d'ancrage et tiers T0–T5, graph-light et claims. Lille possède des relations candidates et des lacunes de lineage ; une correspondance d'URL ne démontre pas qu'une source soutient un paragraphe. Une représentation artistique peut témoigner d'une représentation sans prouver directement son sujet.

Proposer des IDs stables et un chemin source versionnée → fragment localisé → claim typé (période, territoire, confiance, limites) → relation dirigée et qualifiée → trame/récit. Garder contradictions, alternatives, droits et provenance ; une source partagée entre voyages conserve sa version et ses droits, pas nécessairement sa confiance contextuelle. Une liste de domaines candidats à examiner ne confère pas un tier ou une validation.

## Alternatives

- Fichiers graph-light versionnés : auditables et proches de l'existant ; requêtes et partage complexes.
- Base graphe : requêtes puissantes possibles ; dépendance de service, migration et sauvegarde.
- **Hybride proposé** : fichiers comme référence, index dérivé éventuellement ; résoudre synchronisation et coût avant choix technique.

## Conséquences, vérification, réexamen

Un validateur mécanique contrôle unicité, types, endpoints et références ; une revue de preuve examine le passage exact, portée, indépendance et objections. Une densité accrue ne promeut rien. Tester source absente, passage modifié, claim contredit et relation orpheline ; vérifier restitution fidèle depuis l'index si construit. Réexaminer si volumes ou besoins de recherche démontrés rendent le modèle fichiers insuffisant. Classification T1 observée incohérente dans un registre historique : audit par source, pas de reclassement en masse. Aucune décision acceptée ni vérité historique garantie.

Sources : [politique des sources](../source_policy.md), [architecture](../architecture.md), #100, #115, #116. Les conditions de synchronisation sont ouvertes.
