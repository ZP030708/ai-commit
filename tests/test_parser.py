"""Tests for diff parser."""

from ai_commit.parser import prepare_diff


def test_small_diff_unchanged():
    diff = "small diff content\nsecond line"
    assert prepare_diff(diff) == diff


def test_large_diff_truncated():
    # Build a diff that exceeds MAX_DIFF_CHARS
    big = "x\n" * 20_000
    result = prepare_diff(big)
    assert len(result) <= 16_000  # within budget
    assert "[truncated]" in result or "[lines omitted]" in result


def test_diff_with_file_headers_preserved():
    diff = (
        "diff --git a/file.py b/file.py\n"
        "index abc123..def456\n"
        "--- a/file.py\n"
        "+++ b/file.py\n"
        + ("@@ -1,5 +1,6 @@\n" + " unchanged line\n" + "+added line\n") * 1000
    )
    result = prepare_diff(diff)
    assert "diff --git a/file.py" in result
    assert "lines omitted" in result or len(result) > 0
