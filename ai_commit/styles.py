"""Commit message style definitions."""

STYLES = {
    "conventional": {
        "name": "Conventional Commits",
        "prompt": """\
Generate a commit message following the Conventional Commits 1.0.0 spec:

Format:
<type>(<scope>): <short description>

[optional body]

[optional footer]

Rules:
- type MUST be one of: feat, fix, docs, style, refactor, perf, test, chore, ci, build
- scope is optional, use the module/component name
- short description: imperative mood, lowercase, no period at end, under 72 chars
- body explains WHY the change was made, not WHAT (the diff already shows what)
- footer: reference issues with "Closes #123" or breaking changes with "BREAKING CHANGE:"
""",
    },
    "simple": {
        "name": "Simple",
        "prompt": """\
Generate a concise commit message:

Format:
<short description>

[optional body]

Rules:
- short description: imperative mood, lowercase, under 72 chars
- body: 1-3 bullet points of key changes if needed
""",
    },
    "emoji": {
        "name": "Gitmoji",
        "prompt": """\
Generate a commit message using Gitmoji convention:

Format:
:<emoji>: <short description>

[optional body]

Rules:
- prefix with appropriate emoji based on change type
- short description: imperative mood, under 72 chars
""",
    },
}
