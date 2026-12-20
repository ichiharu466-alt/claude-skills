# 事実メモの形式（facts/<出典キー>.md）

調査エージェントへの指示：
- 論文（arXiv abs / HF papers / PDF）と公式GitHubだけを読む。1出典につき1回。
- 発表で使いそうな事実を **1行1事実・120行以内** で書く。文章ではなく箇条。
- 各行の末尾に出典位置を付ける：`｜論文§3.2 Table5` / `｜GH .claude/skills/x/SKILL.md`
- 数値は条件（モデル・タスク数・試行数・シード）と一緒に書く。
- 資料どうしで食い違う点は `!食い違い:` で始めて両方書く。
- 先頭に正式な書誌（著者・題・arXiv番号・年）を1行。

例：
```
[3] R. Lu et al., "ASPIRE: Agentic /Skills Discovery for Robotics," arXiv:2607.00272, 2026.
## 結果
- LIBERO-Pro 6条件平均 72.0%（Opus 4.6、60課題×50試行、評価シード1-50）｜論文 Table5
- !食い違い: 実験名 swap/task の意味は論文に記載なし、GitHub registry.py では swap=位置｜GH src/cap_harness/libero/registry.py
```
