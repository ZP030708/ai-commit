"""Parse and prepare git diff for LLM submission."""

from subprocess import run, PIPE, CalledProcessError

MAX_DIFF_CHARS = 15_000  # ~5K tokens, leaves room for response


def get_diff(staged_only: bool = False) -> str:
    """Get git diff, optionally staged changes only.

    Returns empty string if no changes exist or not a git repo.
    """
    try:
        args = ["diff"]
        if staged_only:
            args.append("--staged")
        result = run(
            ["git"] + args,
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            return ""
        return result.stdout
    except (FileNotFoundError, CalledProcessError):
        return ""


def get_branch() -> str:
    """Return current branch name, or empty string."""
    try:
        result = run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True,
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except (FileNotFoundError, CalledProcessError):
        return ""


def prepare_diff(raw: str) -> str:
    """Trim diff to fit token budget while preserving useful info.

    Strategy: keep the header (file list + stats), truncate per-file hunks.
    """
    if len(raw) <= MAX_DIFF_CHARS:
        return raw

    lines = raw.split("\n")
    header: list[str] = []
    body: list[str] = []
    has_diff_header = False

    for line in lines:
        if line.startswith("diff --git "):
            has_diff_header = True
        if not has_diff_header:
            header.append(line)
        else:
            body.append(line)

    if not has_diff_header:
        # No diff headers — raw text, just truncate
        return raw[:MAX_DIFF_CHARS] + "\n... [truncated]"

    # Budget: header + as much body as fits
    header_text = "\n".join(header)
    budget = MAX_DIFF_CHARS - len(header_text) - 50
    if budget <= 0:
        return header_text

    body_text = "\n".join(body)
    if len(body_text) <= budget:
        return header_text + "\n" + body_text

    # Keep first and last N lines of body
    half = budget // 2
    kept = body_text[:half] + f"\n... [{len(body) - half*2//80} lines omitted] ...\n" + body_text[-half:]
    return header_text + "\n" + kept
