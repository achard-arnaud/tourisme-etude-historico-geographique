# Rejouer l’inventaire des liens d’un lecteur

Le pilote #113 exécute uniquement l’audit des URL du Markdown canonique.
Une correspondance signale une source candidate. Elle ne corrobore aucune
affirmation et ne modifie ni le corpus ni les niveaux T0–T5. Le format de reçu
est propre à cet audit et laisse les anciens manifests RUN intacts.

## Préparer les emplacements

Utiliser un checkout Git du moteur, un inventaire de voyages identifiés avec
`new_project.py --destination … --stay …` et un stockage externe distinct.
Travailler avec un seul rédacteur sur des dossiers locaux de confiance.
Les deux chemins se configurent séparément. Garder les données personnelles,
les registres et les sorties hors du dépôt public.

```text
voyages/<dossier>/project.json
                 00_method/output_state.json
                 09_output/<canonique>.md
                 05_sources/source_register.json
suivi/shared/source_register.json
suivi/runs/<case_id>/<run_id>/inputs.json
                             <attempt_id>/receipt.json
                                          exports/lineage.json
```

Le registre partagé est un tableau JSON explicite, éventuellement vide.
Il contient des métadonnées communes. Les associations aux claims sont locales
à chaque voyage. Une collision d’ID ou d’URL normalisée entre les deux registres
bloque l’audit. Le pilote ne fusionne aucune source.
Un exemple d’initialisation sans écrasement suit.

```bash
mkdir -p "$HOME/suivi/shared"
( set -C && printf '[]\n' > "$HOME/suivi/shared/source_register.json" )
python scripts/voyage_identity.py --inventory "$HOME/voyages" --list
```

## Enregistrer et vérifier

Fixer `CASE_ID` à l’UUID du dossier vérifié. Chaque identifiant de run ou
de tentative accepte de 1 à 64 minuscules ASCII, chiffres, tirets ou tirets bas,
avec une lettre ou un chiffre initial. Les identifiants sont locaux à leur parent.

```bash
python scripts/lineage_run.py record --inventory "$HOME/voyages" --store "$HOME/suivi" \
  --case-id "$CASE_ID" --run-id lecture-01 --attempt-id essai-01
python scripts/lineage_run.py verify --inventory "$HOME/voyages" --store "$HOME/suivi" \
  --case-id "$CASE_ID" --run-id lecture-01 --attempt-id essai-01
```

- `record` épingle le SHA Git et compare les trois modules employés aux octets
  du commit. Le reçu v1 indique aussi l’interpréteur Python, la plateforme, la
  dépendance à la bibliothèque standard, le canonique, les empreintes SHA-256
  des cinq entrées et celle de l’export. Seuls ces fichiers sont lus pour cet
  audit. Les rendus temporaires restent hors périmètre.
- La première tentative fixe les entrées du run. Les suivantes exigent les
  mêmes entrées et une nouvelle cible. Après interruption, garder le dossier
  partiel, inspecter les fichiers et employer un autre ID de tentative si le
  fichier `inputs.json` est intact. En cas de changement du moteur ou des
  entrées, créer un autre run. Aucune ancienne tentative n’est réparée.
- `verify` recalcule sans écriture le contexte, le reçu et l’export de la
  tentative précise. Il compare les octets et renvoie 2 sur écart, absence ou
  ambiguïté. Les empreintes détectent un écart, elles ne signent pas le reçu.
  Un moteur indisponible laisse les reçus lisibles mais empêche le rejeu.
- Pour tester un déplacement, conserver les originaux, copier les dossiers
  dans un second inventaire, comparer leurs empreintes puis vérifier le même
  reçu en changeant uniquement `--inventory`. Pour revenir à l’état initial,
  repointer vers le premier inventaire et répéter la vérification. Ne pas
  exposer simultanément deux copies du même ID dans le même inventaire.

Ce test mesure la reproductibilité binaire d’un calcul déterministe. Une
génération IA demanderait un autre contrat avec modèle et version, paramètres,
entrées et graine disponibles, puis une évaluation sémantique explicite.
Aucun test de génération IA, de restauration d’archive ou de purge n’est inclus.

Pour contrôler les copies et leur restauration, voir
[la répétition d’archivage](archiver-un-voyage.md).
