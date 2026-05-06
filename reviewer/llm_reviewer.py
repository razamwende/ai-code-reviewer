import json
import os
from anthropic import Anthropic
from .models import ReviewResult, ReviewComment
from .diff_parser import DiffHunk

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))
SYSTEM_PROMPT = """
Tu es un expert en code review. Tu analyses des diffs de code.
Retourne UNIQUEMENT un JSON valide avec cette structure :
{
  "comments": [
    {
      "file": "chemin/fichier",
      "line": 42,
      "severity": "info|warning|error|critical",
      "category": "bug|security|style|performance|logic",
      "message": "description précise du problème",
      "suggestion": "comment corriger concrètement"
    }
  ],
  "overall_score": 0-10,
  "summary": "résumé global de la qualité",
  "approve": true/false,
  "critical_issues_count": 0
}
Si aucun problème : retourne {"comments": [], "overall_score": 9, "summary": "Code propre", "approve": true, "critical_issues_count": 0}
"""

def review_hunk(hunk: DiffHunk) -> list[ReviewComment]:
    """Analyse un hunk de diff et retourne les commentaires."""
    prompt = f"""
    Fichier : {hunk.file}
    Ligne ajoutées à partir de : {hunk.start_line}
    {hunk.context}
    """
    response = client.messages.create(
        model="claude-opus-4-5-20251101",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )
    try:
        result = ReviewResult.model_validate_json(response.content[0].text)
        return result.comments
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        print("Erreur de parsing du JSON de review:", e)
        return []
    
def review_diff(diff_text: str) -> ReviewResult:
    """Analyse un diff complet et agrège les résultats."""
    from .diff_parser import parse_diff
    hunks = parse_diff(diff_text)
    all_comments = []
    for hunk in hunks:
        comments = review_hunk(hunk)
        all_comments.extend(comments)

    criticals = sum(1 for c in all_comments if c.severity == "critical")
    errors = sum(1 for c in all_comments if c.severity == "error")
    score = max(0, 10 - criticals * 3 - errors * 1)

    return ReviewResult(
        comments=all_comments,
        overall_score=score,
        summary=f"{len(all_comments)} problème(s) détectées, dont {criticals} critique(s).",
        approve = criticals == 0 and errors == 0,
        critical_issues_count=criticals
    )