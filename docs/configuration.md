# Configuration

## Variables d'environnement

Toutes les variables se chargent depuis un fichier `.env` à la racine (via `python-dotenv`).

### Obligatoires

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Clé API Anthropic — obtenir sur [console.anthropic.com](https://console.anthropic.com) |

### GitLab

| Variable | Défaut | Description |
|---|---|---|
| `GITLAB_URL` | `https://gitlab.com` | URL de l'instance GitLab (self-hosted ou gitlab.com) |
| `GITLAB_TOKEN` | — | Personal Access Token avec scope `api` |

**Créer un token GitLab :** Settings → Access Tokens → Scopes : `api`

### GitHub

| Variable | Description |
|---|---|
| `GITHUB_TOKEN` | Personal Access Token (classic) avec scope `repo`, ou Fine-grained token avec accès Pull Requests en lecture/écriture |

**Créer un token GitHub :** Settings → Developer settings → Personal access tokens

## Exemple de fichier `.env`

```env
ANTHROPIC_API_KEY=sk-ant-api03-xxxx

GITLAB_URL=https://gitlab.monentreprise.com
GITLAB_TOKEN=glpat-xxxx

GITHUB_TOKEN=ghp_xxxx
```

## Modifier le modèle LLM

Le modèle Claude utilisé est défini dans `reviewer/llm_reviewer.py` :

```python
response = client.messages.create(
    model="claude-opus-4-5-20251101",  # changer ici
    ...
)
```

Modèles disponibles (voir [docs Anthropic](https://docs.anthropic.com/en/docs/about-claude/models)) :

| Modèle | Vitesse | Qualité | Coût |
|---|---|---|---|
| `claude-haiku-4-5` | Très rapide | Correcte | Faible |
| `claude-sonnet-4-6` | Rapide | Bonne | Moyen |
| `claude-opus-4-5-20251101` | Lent | Excellente | Élevé |
