from reviewer.diff_parser import parse_diff

SAMPLE_DIFF = """
diff --git a/app.py b/app.py
index abc..def 100644
--- a/app.py
+++ b/app.py
@@ -10,6 +10,8 @@ class UserService:
     def get_user(self, user_id):
-        return self.db.query(f"SELECT * FROM users WHERE id={user_id}")
+        query = f"SELECT * FROM users WHERE id={user_id}"
+        return self.db.execute(query)
"""


def test_parse_diff_finds_file():
    hunks = parse_diff(SAMPLE_DIFF)
    assert len(hunks) == 1
    assert hunks[0].file == "app.py"


def test_parse_diff_extracts_added_lines():
    hunks = parse_diff(SAMPLE_DIFF)
    assert len(hunks[0].added_lines) == 2
    assert "SELECT" in hunks[0].added_lines[0]


def test_parse_diff_extracts_start_line():
    hunks = parse_diff(SAMPLE_DIFF)
    assert hunks[0].start_line == 10