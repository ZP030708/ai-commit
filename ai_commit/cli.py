"""CLI entry point for ai-commit."""

import sys
from subprocess import run, CalledProcessError

import click
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from . import __version__
from .generator import generate
from .parser import get_diff, get_branch, prepare_diff

console = Console()


@click.command()
@click.version_option(__version__, "-V", "--version")
@click.option(
    "-s", "--staged", is_flag=True,
    help="仅分析已暂存的更改（git diff --staged）。",
)
@click.option(
    "-y", "--yes", "auto_commit", is_flag=True,
    help="不确认，直接提交。",
)
@click.option(
    "-b", "--branch", "show_branch", is_flag=True,
    help="显示当前分支信息。",
)
@click.option(
    "-m", "--model", default="deepseek-chat",
    help="使用的 DeepSeek 模型。",
)
def main(
    staged: bool,
    auto_commit: bool,
    show_branch: bool,
    model: str,
) -> None:
    """提笔 (AI Commit) — 自动生成规范的 Git commit message。

    \b
    用法：
      git diff          | ai-commit
      git diff --staged | ai-commit --staged
      git diff --staged | ai-commit -y     # 直接提交不确认
    """
    # --- 读取 diff ---
    if not sys.stdin.isatty():
        raw = sys.stdin.read()
    else:
        raw = get_diff(staged_only=staged)

    if not raw.strip():
        console.print("[yellow]没有可提交的更改。[/yellow]")
        return

    branch = get_branch()
    if show_branch and branch:
        console.print(f"[dim]当前分支: {branch}[/dim]")
    if branch:
        console.print(f"[dim]分支: {branch}[/dim]")

    # --- 预处理 ---
    diff_text = prepare_diff(raw)

    # --- 生成 ---
    with console.status("[bold green]AI 正在生成 commit message...[/bold green]"):
        message = generate(diff_text, model=model, branch=branch)

    # --- 展示结果 ---
    console.print()
    console.print(Panel.fit(
        Markdown(f"```\n{message}\n```"),
        title="[bold]建议的 Commit Message[/bold]",
        border_style="green",
    ))

    # --- 确认 / 提交 ---
    if auto_commit:
        _do_commit(message)
        return

    choice = click.prompt(
        "\n[y] 确认提交  [e] 编辑  [n] 取消",
        type=click.Choice(["y", "e", "n"]),
        default="y",
        show_choices=False,
    )

    if choice == "y":
        _do_commit(message)
    elif choice == "e":
        edited = click.edit(message)
        if edited and edited.strip():
            _do_commit(edited.strip())
        else:
            console.print("[yellow]已取消。[/yellow]")
    else:
        console.print("[yellow]已取消。[/yellow]")


def _do_commit(message: str) -> None:
    """Execute git commit with the given message."""
    try:
        run(["git", "commit", "-m", message], check=True)
        console.print("[green]已提交。[/green]")
    except FileNotFoundError:
        console.print("[red]错误: 找不到 git 命令。[/red]")
    except CalledProcessError as e:
        console.print(f"[red]提交失败: {e}[/red]")
