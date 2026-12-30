# Examiner un graphe sans promouvoir ses relations

Le pilote #116 relie un instantané des fichiers tourisme au
[diagnostic des sources](../source_policy.md) et à des questions HIL explicites.
Il écrit un reçu JSON sur la sortie standard et n’ouvre aucun fichier en écriture.
Conserver ce reçu hors des voyages et du dépôt public.

## Exécuter le cas Lille

```bash
out=$(mktemp -d)
args=(--project examples/lille --plan tests/fixtures/lille_loopback.json --run-id lille-116 --agent codex)
python scripts/graph_link_audit.py examples/lille
python scripts/graph_loopback.py "${args[@]}" > "$out/1.json"
pin=$(sha256sum "$out/1.json" | cut -d' ' -f1)
python scripts/graph_loopback.py "${args[@]}" --previous "$out/1.json" --previous-sha256 "$pin" > "$out/2.json"
```

Le [plan de test](../../tests/fixtures/lille_loopback.json) fixe les 31 nœuds
et 18 claims de l’exemple au 14 décembre 2026. Lille reste sans ID permanent.
Le couple `case_id: null` et empreinte d’inventaire permet ce diagnostic local
sur un instantané précis. Ne pas l’utiliser comme preuve d’identité d’un voyage.
Pour un voyage identifié, renseigner l’UUID et l’empreinte émis par
`audit_source_coverage.py`. Ajouter éventuellement les options `--catalog` et
`--evidence` de #115. Ces entrées sont les seules qui puissent évoluer entre
deux tentatives sur le même moteur, plan, graphe, HIL, registres et claims.

Le programme examine les liens incidents et les claims cités sur ces liens.
Le périmètre vide renvoie `no_change` avant de lire les données. Un ID demandé
inconnu, une erreur de format ou une reprise incohérente donne `blocked` et le
code 2. Un diagnostic peut signaler des extrémités manquantes même si la
commande a fonctionné. Le contrôle `graph_link_audit.py` reste obligatoire avant
composition. Il résout aussi les alias wiki, bridges et objets éditoriaux qui
dépassent la projection limitée aux nœuds et claims explicites du pilote.

## Interpréter le reçu

- `structural` isole les nœuds et claims, signale les extrémités non résolues,
  sources absentes et liens sans claim. Un claim peut être une extrémité ou
  être associé par `claim_ids`.
- `evidence` indique les sources sans lecture documentée dans ce paquet, les
  objections, les passages manquants et les sources non appariées par lien.
  Les sources citées à côté d’un passage pertinent ne bénéficient pas de ce
  passage. Le reçu distingue l’agent déclarant la lecture et celui de l’audit.
- `proposals` met en file de revue les jointures exactes de triplet dirigé,
  claim typé, source et fragment. La relation elle-même reste à examiner. Aucun
  nœud, claim ou lien n’est créé dans le graphe actif. Un changement de nom
  du fragment, un doublon ou un nouvel auditeur ne compte pas comme un apport.
- `questions` décrit les mécanismes supposés, alternatives, tests réfutants
  **à exécuter** et limites de collecte. Le pilote ne collecte rien en ligne.
  Les seuls contrôles exécutés figurent dans `checks_run`.
- Les empreintes de modules et de fichiers permettent de détecter une dérive.
  Garder séparément l’empreinte du reçu initial. Une reprise compare les
  propositions et objections à l’état antérieur. Un retrait d’objection bloque
  les propositions et exige une revue. Une perte de lien candidat signale
  `evidence_regressed`. Une nouvelle association recevable donne
  `candidate_evidence`. Sinon le résultat est `no_new_evidence`.
  La chaîne s’arrête après deux passages. Une nouvelle enquête prend un
  identifiant distinct. Sans registre central, cette borne vaut par chaîne de
  reçus et ne verrouille pas deux processus concurrents.

## Choix et limites

Le contrat de [reinforce-kb-loopback](https://github.com/achard-arnaud/skills-notes-and-storytelling/blob/df648206ac276feab4f7541a2757b431a57d337f/diagnostic-complet/operational-skills/reinforce-kb-loopback/SKILL.md)
a été consulté à la révision indiquée dans #116. Son moteur exploite une
projection privée produite par `kb.py`. Ici, les données restent en JSONL,
claims et registres. Le pilote reprend le ciblage explicite, la séparation
structure, preuve et hypothèse, et les propositions sans mutation. Ce travail
ne revendique aucune exécution du moteur externe. La skill locale
`maintaining-wiki-and-graph` couvre déjà le contrôle structurel. Le complément
est un script testable, sans nouvelle skill ni changement d’orchestrateur.

Les rôles entité, activité et agent de [PROV-DM](https://www.w3.org/TR/prov-dm/)
servent à distinguer le passage, le contrôle et son auteur. Le reçu JSON permet
le rejeu local sans service graphe. Il n’implémente pas une traduction RDF ou
une signature de l’origine. Aucun indicateur de densité ne qualifie la vérité.
