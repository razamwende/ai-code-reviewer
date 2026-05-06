import click
from dotenv import load_dotenv
from reviewer.llm_reviewer import review_diff
from reviewer.gitlab_client import get_mr_diff, post_review_comments

load_dotenv()


@click.group()
def cli():
    """AI Code Reviewer"""

@cli.command()
@click.argument("diff_file", type=click.Path(exists=True))
@click.option("--dry-run", is_flag=True, default=True)
def review_file(diff_file, dry_run):
    """Analyse un fichier .diff local."""
    import pathlib
    diff_text = pathlib.Path(diff_file).read_text()
    result = review_diff(diff_text)
    print(f"\nScore : {result.overall_score}/10")
    print(f"Approbation : {result.approve}")
    for c in result.comments:
        print(f"  [{c.severity}] {c.file}:{c.line} — {c.message}")


@cli.command()
@click.option("--project", "-p", required=True, help="ID ou namespace du projet GitLab")
@click.option("--mr", required=True, type=int, help="IID de la Merge Request")
@click.option("--dry-run", is_flag=True, default=True, help="Afficher sans poster")
def review_mr(project, mr, dry_run):
    """Analyse une Merge Request GitLab."""
    print(f"\n🔍 Récupération du diff MR!{mr}...")
    diff = get_mr_diff(project, mr)
    if not diff:
        print("Diff vide.")
        return
    print(f"⚙️  Analyse en cours ({len(diff.split(chr(10)))} lignes de diff)...")
    result = review_diff(diff)
    post_review_comments(project, mr, result, dry_run=dry_run)


if __name__ == "__main__":
    cli()