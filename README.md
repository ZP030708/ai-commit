# 提笔 (AI Commit)

AI 驱动的 Git commit message 生成器。`git diff` 进来，规范 commit 出去。

## 安装

```bash
pip install -e .
```

前置条件：设置 `DEEPSEEK_API_KEY` 环境变量。

```bash
# Linux / Mac
export DEEPSEEK_API_KEY="sk-..."

# Windows PowerShell
$env:DEEPSEEK_API_KEY="sk-..."
```

[获取 API Key](https://platform.deepseek.com/api_keys)

## 用法

```bash
# 分析未暂存的更改
git diff | ai-commit

# 分析已暂存的更改（推荐）
git diff --staged | ai-commit

# 直接提交，不确认
git diff --staged | ai-commit -y

# 显示当前分支
git diff --staged | ai-commit -b
```

生成后会展示建议的 commit message，可选择：

```
[y] 确认提交  [e] 编辑后提交  [n] 取消
```

## 生成示例

**输入：** `git diff --staged`（修改了 chunker.py 的分段逻辑）

**输出：**

```
feat(chunker): add paragraph-boundary-aware split algorithm

- replace naive character-count split with rfind backtracking
- fallback to hard split only when no blank line found in window
- add 2 test cases for large and small text
```

## 工作原理

```
git diff → 解析/截断 → DeepSeek API 生成 → 展示 → 确认 → git commit
```

## 联系

有问题或建议欢迎邮件联系：li8882590@sina.com
