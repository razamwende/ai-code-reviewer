# Contribuer

## Setup développement

```bash
git clone <url>
cd ai-code-reviewer
pip install -e ".[dev]"
cp .env.example .env   # remplir les clés
```

## Lancer les tests

```bash
pytest
pytest tests/test_diff_parser.py -v   # un fichier spécifique
```

## Tester sans appels LLM ni API

Utiliser la commande `review-file` avec un diff local et le mode dry-run (activé par défaut) :

```bash
git diff HEAD~1 > /tmp/test.diff
reviewer review-file /tmp/test.diff
```

## Ajouter un provider

Voir la section dédiée dans [architecture.md](./architecture.md#ajouter-un-nouveau-provider).

## Conventions

- Pas de commentaires sauf pour les invariants non évidents
- Pas de gestion d'erreur pour les cas impossibles — laisser lever l'exception
- Les modèles Pydantic sont la source de vérité pour les structures de données
- Un client par plateforme, deux fonctions par client : `get_diff` et `post_review_comments`
