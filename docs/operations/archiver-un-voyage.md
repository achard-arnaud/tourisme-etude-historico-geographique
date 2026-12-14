# Répéter une restauration et examiner le plan de conservation

Le pilote #114 traite un voyage identifié selon #112 et son [stockage d’audit
#113](audit-par-voyage.md). Il exige un dossier de runs pour cet UUID et un
registre partagé sans associations aux claims. Pour un cas ancien, un stockage
inconnu ou un dépôt en cours de modification, conserver les originaux et différer
l’opération. Utiliser des dossiers locaux fiables et un seul rédacteur.

## Périmètre et choix

Un répertoire neuf permet de relire chaque fichier et de conserver les dossiers
vides sans extraire des chemins fournis par un manifeste. Il consomme une copie
complète à chaque étape. Un conteneur compressé demanderait des contrôles
d’extraction supplémentaires. Le manifeste v1 s’inspire du contrôle de fixité
par inventaire de [BagIt](https://www.rfc-editor.org/rfc/rfc8493) sans prétendre
à la conformité au format. Il compare chemins et octets par SHA-256. Permissions,
propriétaires, dates et attributs étendus restent hors contrat.

| Élément | Traitement |
| --- | --- |
| Dossier du cas sélectionné, y compris fichiers inconnus | Copie intégrale, conservation des originaux |
| Runs et tentatives sous l’UUID exact | Copie avec contrôle de l’ID des reçus et des entrées identifiées |
| Registre partagé | Copie de la version commune pour le rejeu, original conservé. Vérifier avant copie que les droits le permettent. |
| Autres cas, autres runs et versions du moteur | Hors archive. Garder les références et conserver séparément le moteur épinglé. |
| Historique Git, dépôts distants, autres disques et sauvegardes | Périmètres non inventoriés. Toute décision d’effacement reste bloquée. |

## Répétition

Préparer les parents privés des cibles hors de tout dépôt. Les dossiers
`ARCHIVE` et `RESTORED` doivent être **absents** et disjoints de l’inventaire et
du stockage. Fixer `CASE_ID` à l’UUID vérifié et réserver la copie à des données
autorisées. Exemples pour Bash, avec les chemins de #113.

```bash
ARCHIVE="$HOME/archives/lille-01"
RESTORED="$HOME/restaurations/lille-01"
args=(--inventory "$HOME/voyages" --store "$HOME/suivi" --case-id "$CASE_ID" --archive "$ARCHIVE")
python scripts/voyage_archive.py pack "${args[@]}"
```

Conserver le champ `sha256` du résultat séparément de l’archive. Affecter à
`PIN` cette valeur de confiance pour contrôler le manifeste. La recalculer
uniquement à partir d’une archive reçue ne permettrait pas de détecter un
remplacement de cette archive et de son manifeste.

```bash
python scripts/voyage_archive.py restore "${args[@]}" --restored "$RESTORED" --sha256 "$PIN"
python scripts/voyage_archive.py plan "${args[@]}" --restored "$RESTORED" --sha256 "$PIN"
```

1. `pack` relit les originaux après copie avant de publier `manifest.json`.
2. `restore` peut fonctionner sans accès aux originaux. Les chemins initiaux
   servent encore à contrôler la séparation des emplacements. Le reçu
   `restoration.json` est écrit en dernier, après comparaison de la copie,
   du manifeste et de l’archive. Une interruption laisse une cible à inspecter.
   Choisir une autre cible pour recommencer, sans écrasement.
3. `plan` est en lecture seule. Il contrôle de nouveau le voyage actif, les
   runs, le registre, l’archive et la restauration. Le statut `verified`
   atteste la concordance à cet instant. Pour tester une modification
   concurrente, relancer le plan après modification d’une fixture. Un écart,
   un lien ou une preuve manquante produit `BLOCKED` et le code 2.
4. Vérifier aussi les tentatives voulues avec `lineage_run.py verify` depuis
   le commit moteur enregistré, en donnant `$RESTORED/data/cases` comme
   inventaire et `$RESTORED/data/store` comme stockage. L’intégrité binaire
   seule ne démontre ni ce rejeu ni la validité historique.

## Rétention et limite du plan

Le plan classe les fichiers `KEEP` et la purge `BLOCKED`. La liste `delete`
est toujours vide. Le pilote ne contient aucune opération de suppression.
Conserver les originaux, copies, reçus et moteurs nécessaires jusqu’à une revue
de rétention explicite. Aucun délai d’expiration automatique n’est fixé.

Une future opération demanderait une autorisation distincte précisant l’UUID,
les chemins et l’empreinte du plan, un verrou exclusif et une nouvelle
vérification sous verrou. Refuser les chemins inconnus, les dépendances partagées
et tout écart. La double lecture actuelle ne protège pas contre toutes les
courses entre contrôle et écriture. Effacer un fichier courant ne garantit
aucun effacement dans Git, les sauvegardes ou les copies tierces.
