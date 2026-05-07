import os
import requests
from .models import ReviewResult


def _headers() -> dict:
    token = os.getenv("GITHUB_TOKEN")
    return {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}


def get_pr_diff(repo: str, pr_number: int) -> str:
    """Récupère le diff d'une Pull Request GitHub (format 'owner/repo')."""
    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"
    resp = requests.get(url, headers={**_headers(), "Accept": "application/vnd.github.v3.diff"})
    resp.raise_for_status()
    return resp.text


def post_review_comments(repo: str, pr_number: int, review: ReviewResult, dry_run: bool = True):
    """Poste les commentaires de review sur la PR GitHub."""
    if dry_run:
        print("\n[DRY RUN] Commentaires qui seraient postés :")
        for c in review.comments:
            print(f"  [{c.severity.upper()}] {c.file}:{c.line} — {c.message}")
        print(f"\nScore global : {review.overall_score}/10")
        print(f"Approbation : {'✅ Oui' if review.approve else '❌ Non'}")
        return

    base_url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}"

    score_emoji = "🟢" if review.overall_score >= 7 else "🟡" if review.overall_score >= 4 else "🔴"
    summary_body = (
        f"## 🤖 AI Code Review\n\n"
        f"{score_emoji} **Score : {review.overall_score}/10** | "
        f"{'✅ Approbation' if review.approve else '⚠️ Corrections requises'}\n\n"
        f"{review.summary}\n\n"
        f"*Analyse automatique — vérifiez les commentaires inline ci-dessous.*"
    )

    event = "APPROVE" if review.approve else "REQUEST_CHANGES"
    severity_emoji = {"info": "ℹ️", "warning": "⚠️", "error": "🔴", "critical": "🚨"}

    comments = []
    for c in review.comments:
        if c.severity in ("error", "critical"):
            body = (
                f"{severity_emoji[c.severity]} **[{c.severity.upper()}] {c.category}**\n\n"
                f"{c.message}\n\n"
                f"💡 **Suggestion :** {c.suggestion}"
            )
            comments.append({"path": c.file, "line": c.line, "body": body})

    payload = {"body": summary_body, "event": event, "comments": comments}
    resp = requests.post(f"{base_url}/reviews", headers=_headers(), json=payload)
    if not resp.ok:
        print(f"Erreur lors du post de la review : {resp.status_code} {resp.text}")
