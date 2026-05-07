import os
import gitlab
from .models import ReviewResult

def get_mr_diff(project_id: int | str, mr_id: int) -> str:
    """Récupère le diff d'une merge request depuis GitLab."""
    gl = gitlab.Gitlab(
        os.getenv("GITLAB_URL", "https://gitlab.com"),
        private_token=os.getenv("GITLAB_TOKEN")
    )
    project = gl.projects.get(project_id)
    mr = project.mergerequests.get(mr_id)
    diffs = mr.diffs.list()
    if not diffs:
        return ""
    # Concaténer tous les diffs en un seul texte
    return "\n".join(d.diff for d in diffs if hasattr(d, 'diff') and d.diff)

def post_review_comments(project_id: int | str, mr_iid: int,
                         review: ReviewResult, dry_run: bool = True):
    """
    Poste les commentaires de review sur la MR GitLab.
    dry_run=True : affiche sans poster.
    """
    if dry_run:
        print("\n[DRY RUN] Commentaires qui seraient postés :")
        for c in review.comments:
            print(f"  [{c.severity.upper()}] {c.file}:{c.line} — {c.message}")
        print(f"\nScore global : {review.overall_score}/10")
        print(f"Approbation : {'\u2705 Oui' if review.approve else '\u274c Non'}")
        return
    
    gl = gitlab.Gitlab(
        os.getenv("GITLAB_URL", "https://gitlab.com"),
        private_token=os.getenv("GITLAB_TOKEN")
    )
    project = gl.projects.get(project_id)
    mr = project.mergerequests.get(mr_iid)

    # Poster un commentaire global de synthèse
    score_emoji = "🟢" if review.overall_score >= 7 else "🟡" if review.overall_score >= 4 else "🔴"
    summary_body = f"""
    ## 🤖 AI Code Review

    {score_emoji} **Score : {review.overall_score}/10** | {'\u2705 Approbation' if review.approve else '⚠️ Corrections requises'}

    {review.summary}

    *Analyse automatique — vérifiez les commentaires inline ci-dessous.*
    """
    
    mr.notes.create({'body': summary_body})

    # Poster les commentaires inline sur les lignes concernées
    severity_emoji = {"info": "ℹ️", "warning": "⚠️", "error": "🔴", "critical": "🚨"}
    for comment in review.comments:
        if comment.severity in ("error", "critical"):
            body = (
                f"{severity_emoji[comment.severity]} **[{comment.severity.upper()}] {comment.category}**\n\n"
                f"{comment.message}\n\n"
                f"💡 **Suggestion :** {comment.suggestion}"
            )
            try:
                mr.notes.create({"body": f"`{comment.file}:{comment.line}`\n{body}"})
            except Exception as e:
                print(f"Impossible de poster le commentaire : {e}")