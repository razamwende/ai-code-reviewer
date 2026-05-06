from dataclasses import dataclass

@dataclass
class DiffHunk:
    file: str
    start_line: int
    added_lines: list[str]
    removed_lines: list[str]
    context: str

def parse_diff(diff_text: str) -> list[DiffHunk]:
    """
    Parse un git diff et retourne les hunks par fichier.
    Chunking intelligent : on garde les hunks < 100 lignes.
    """
    hunks = []
    current_file = None
    current_hunk_lines = []
    current_start_line = 1

    for line in diff_text.split("\n"):
        # Début d'un nouveau fichier
        if line.startswith("+++ b/"):
            current_file = line[6:]
        # Début d'un hunk
        elif line.startswith("@@") and current_file:
            # Sauvegarder le hunk précédent
            if current_hunk_lines:
                _flush_hunk(hunks, current_file, current_start_line, current_hunk_lines)
            # Parser la position : @@ -a,b +c,d @@
            try:
                new_part = line.split("+")[1].split(",")[0]
                current_start_line = int(new_part)
            except (IndexError, ValueError):
                current_start_line = 1
            current_hunk_lines = [line]
        elif current_hunk_lines is not None:
            current_hunk_lines.append(line)

    # Flush du dernier hunk
    if current_hunk_lines and current_file:
        _flush_hunk(hunks, current_file, current_start_line, current_hunk_lines)

    return hunks

def _flush_hunk(hunks, file, start_line, hunk_lines):
    added = [line[1:] for line in hunk_lines if line.startswith("+") and not line.startswith("+++")]
    removed = [line[1:] for line in hunk_lines if line.startswith("-") and not line.startswith("---")]
    if added or removed:
        hunks.append(DiffHunk(
            file=file, 
            start_line=start_line, 
            added_lines=added, 
            removed_lines=removed, 
            context="\n".join(hunk_lines[:100])  # Limite à 100 lignes pour éviter les gros hunks 
            ))