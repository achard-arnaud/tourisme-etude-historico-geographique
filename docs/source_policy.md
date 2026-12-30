# Source policy

## Two independent axes
Tier sources by **epistemic role**, not brand prestige:
- T0 — primary/material evidence: inscription, archive, object, excavation, law, contemporaneous record;
- T1 — academic research: peer-reviewed or scholarly monograph/article with method and references;
- T2 — institutional synthesis: archaeology departments, UNESCO/ICOMOS, museums, foundations, curated exhibitions, public research programmes;
- T3 — navigation/encyclopedia: orientation, chronology discovery and terminology;
- T4 — field mediation: panel, guide, oral explanation, tourism interpretation;
- T5 — exploratory lead: weak, derivative or unverified discovery source. A YouTube transcript is T5/`lead` for historical propositions unless the claim is specifically about the recorded discourse itself.

Separately assign an **anchor role**:
- canonical anchor — foundational evidence or research for a claim family;
- specialist institutional anchor — T2 synthesis with demonstrable specialist authorship, institutional collaboration, provenance and narrow subject expertise;
- corroborating bridge — source used to connect two anchored facts or mechanisms;
- lead — source that opens a question but cannot close it.

A **specialist institutional anchor does not become T1** merely because it is prestigious or co-produced by public institutions. The second axis answers “how useful is this source for this claim?”; the tier answers “what kind of knowledge production is this?”.

## Cross-check rule
A causal anchor should normally combine independent source roles. A curated exhibition can be a first-rate map of the problem while still requiring T0/T1 corroboration for contested causal claims, quantitative statements or rhetoric such as “all trade was excluded”. Record contradictions rather than averaging them away.

## Field-to-source promotion
When a field panel points to an identifiable curated corpus, keep the photo/panel as T4 evidence and register the underlying exhibition as T2. If the exhibition cites archives or scholarship, follow those references when the claim is load-bearing.

A video-only proposition cannot be the sole support for a historical fact, metric, policy effect or causal relation. Preserve timestamped wording, speaker/channel and transcript method, then corroborate proposition by proposition.

Sanitization precedes tiering: propaganda, chronicles and colonial records remain valuable evidence about worldview even when their factual claims require corroboration.

## Contrôle local des sources et fragments

[Inventaire initial et objections par notice](audits/qualification-sources-115.md).
`python scripts/audit_source_coverage.py --project examples/lille` lit tous
les registres et claims du dossier, avec leurs surcharges v3. La sortie JSON
sur stdout donne les empreintes des fichiers, les liens non réciproques et les
lacunes. Le mode historique sans ID n’importe rien. Les anciens fragments de
capture ne sont jamais assimilés automatiquement à des extraits lus.

Pour un cas identifié, ajouter ensemble `--catalog editions.json` et
`--evidence lectures.json`. Garder ces fichiers de travail hors du dépôt
public. La [fixture exécutable](../tests/test_source_coverage.py) illustre
le contrat v1. Le catalogue partage des métadonnées, chaque voyage conserve
sa lecture, ses liens et sa confiance locale.

- Une édition est identifiée par `source_id` localement enregistré et
  `version`. Préciser `language`, `date`, `scope`, `period` (années inclusives),
  `limits`, `access` et `reproduction`. Pour une lecture exploitable, la
  consultation est `permitted` et la reproduction `permitted` ou `restricted`.
  Un droit inconnu reste à vérifier. Le rapport ne reproduit aucun extrait.
- Le paquet porte `schema_version: 1`, `case_id` et `inventory_sha256` du
  diagnostic initial. Ses `readings` nomment l’édition, son `edition_sha256`,
  l’agent, la date ISO `read_at`, la couverture `coverage`, les `locators`
  effectivement lus et `tier_reason`. Empreinte de l’édition par SHA-256 du
  JSON UTF-8 trié, indenté de deux espaces, caractères Unicode non échappés
  et saut de ligne final. Les statuts `recommended`, `secondary_result` et
  `unread` ne valent pas `read`.
- Les `claims` du paquet précisent ID, territoire et période. Les `fragments`
  relient explicitement l’ID du claim à une édition. Renseigner `id`,
  `claim_id`, `source_id`, `version`, `locator`, `scope`, `period`, `read`,
  `excerpt`, son `sha256` UTF-8 brut et `stance` parmi `supports`,
  `contradicts` ou `context`. Le pilote exige un territoire identique et
  des bornes couvrant la période du claim. Une portée plus large exige une
  revue. Le hash détecte une dérive du texte déclaré sans authentifier la source.
- Pour cette recette, `kind` vaut `primary` ou `artwork` pour T0, `scholarship`
  pour T1 et `institutional` pour T2. Une œuvre est examinée pour un claim
  de type `representation`. T3 à T5 ou le rôle `lead` restent des pistes.
  Une incompatibilité déclenche une revue du type ou du rôle, jamais une
  réécriture du registre.

Le code 2 signale un contrat ou un accès invalide. Le code 0 atteste
l’exécution du diagnostic. `candidate` signifie que le dossier ouvre une
revue, `contested` conserve une objection même incomplète et `gap` demande
des éléments complémentaires. Aucune opération ne valide l’appui historique.

Pour confronter les résultats aux relations et aux questions HIL, suivre le
[diagnostic du graphe](operations/diagnostic-graphe.md).
