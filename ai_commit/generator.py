"""Generate commit messages via DeepSeek API."""

import os

from openai import OpenAI

BASE_URL = "https://api.deepseek.com"


def _client() -> OpenAI:
    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "请设置环境变量 DEEPSEEK_API_KEY。\n"
            "获取 key: https://platform.deepseek.com/api_keys"
        )
    return OpenAI(api_key=api_key, base_url=BASE_URL)


CONVENTIONAL_RULES = """\
请为以下 git diff 生成 Conventional Commits 格式的 commit message。

<type>(<scope>): <简短描述>

[详细说明]

规则：
- type 从以下选择: feat, fix, docs, style, refactor, perf, test, chore, ci, build
- 简短描述用祈使句，72 字符以内，结尾不加句号
- 详细说明写 WHY，不是 WHAT（diff 已经显示了改了什么）
- 中文输出
- 直接输出 commit message，不要加任何解释或前缀
"""


def generate(
    diff: str,
    *,
    style: str = "conventional",
    branch: str = "",
    model: str = "deepseek-chat",
) -> str:
    """Generate a commit message from a git diff.

    Args:
        diff: The git diff text.
        style: Commit style name (conventional, simple, emoji).
        branch: Current branch name for context.
        model: DeepSeek model to use.
    """
    client = _client()

    branch_hint = f"\n当前分支: {branch}" if branch else ""

    system = f"""\
你是 Git commit message 生成专家。你的输出会直接作为 git commit -m 的内容，所以只输出 message 文本，不要包围代码块，不要加注释。{branch_hint}
"""

    resp = client.chat.completions.create(
        model=model,
        max_tokens=500,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"{CONVENTIONAL_RULES}\n\ngit diff:\n{diff[:15000]}"},
        ],
    )
    return resp.choices[0].message.content or ""
