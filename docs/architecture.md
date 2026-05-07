# Architecture

## Vue d'ensemble

L'outil est composé de quatre couches indépendantes qui communiquent via les modèles Pydantic définis dans `models.py`.

```
CLI (main.py)
    │
    ├── Platform client (gitlab_client / github_client)
    │       └── récupère le diff brut
    │
    ├── diff_parser.py
    │       └── découpe le diff en DiffHunks
    │
    └── llm_reviewer.py
            └── envoie chaque hunk à Claude
            └── agrège les ReviewComments en ReviewResult
```

## Modèles de données (`models.py`)

### `ReviewComment`

| Champ | Type | Description |
|---|---|---|
| `file` | `str` | Chemin du fichier concerné |
| `line` | `int` | Numéro de ligne dans le fichier |
| `severity` | `info\|warning\|error\|critical` | Gravité du problème |
| `category` | `bug\|security\|style\|performance\|logic` | Nature du problème |
| `message` | `str` | Description du problème |
| `suggestion` | `str` | Correction proposée |

### `ReviewResult`

| Champ | Type | Description |
|---|---|---|
| `comments` | `list[ReviewComment]` | Tous les commentaires |
| `overall_score` | `int` (0–10) | Score global de qualité |
| `summary` | `str` | Résumé textuel |
| `approve` | `bool` | `true` si merge recommandé |
| `critical_issues_count` | `int` | Nombre de problèmes critiques |

## Parsing du diff (`diff_parser.py`)

Le parser lit un diff git ligne par ligne et construit des `DiffHunk` :

- Un nouveau hunk démarre à chaque ligne `+++ b/<fichier>` ou `@@`
- Chaque hunk est limité à **100 lignes** pour éviter des contextes trop larges côté LLM
- Les lignes ajoutées (`+`) et supprimées (`-`) sont indexées séparément

## Analyse LLM (`llm_reviewer.py`)

Chaque `DiffHunk` est envoyé individuellement à Claude avec un prompt système strict qui force une réponse JSON. Le résultat est validé via `ReviewResult.model_validate_json()`.

**Calcul du score :**
```
score = max(0, 10 - criticals × 3 - errors × 1)
```

**Règle d'approbation :**
```
approve = (criticals == 0) and (errors == 0)
```

## Clients plateforme

### GitLab (`gitlab_client.py`)

Utilise la bibliothèque `python-gitlab`. Les commentaires sont postés via `mr.notes.create()`. L'API GitLab ne supporte pas nativement les reviews groupées, donc chaque commentaire inline est un appel séparé.

Variables d'environnement requises : `GITLAB_URL`, `GITLAB_TOKEN`.

### GitHub (`github_client.py`)

Utilise l'API REST GitHub via `requests`. Les commentaires inline et le verdict (APPROVE / REQUEST_CHANGES) sont envoyés en **un seul appel** `POST /repos/{owner}/{repo}/pulls/{pr}/reviews`, ce qui est plus efficace.

Variables d'environnement requises : `GITHUB_TOKEN`.

## Ajouter un nouveau provider

1. Créer `reviewer/<provider>_client.py` avec deux fonctions :
   - `get_<entity>_diff(project: str, number: int) -> str`
   - `post_review_comments(project: str, number: int, review: ReviewResult, dry_run: bool)`
2. Ajouter le provider dans le `click.Choice` de `--provider` dans `main.py`
3. Brancher les imports dans le `if/elif` de `review_mr`
