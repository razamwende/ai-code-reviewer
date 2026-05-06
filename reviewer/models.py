from pydantic import BaseModel
from typing import Literal

class ReviewComment(BaseModel):
    file: str
    line: int
    severity: Literal["info", "warning", "error", "critical"]
    category: Literal["bug", "security", "style", "performance", "logic"]
    message: str
    suggestion: str

class ReviewResult(BaseModel):
    comments: list[ReviewComment]
    overall_score: int                # 0–10
    summary: str
    approve: bool                     # Peut-on merger en l'état ?
    critical_issues_count: int

