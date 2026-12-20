# claude-skills

Claude 用の自作スキルを保管するリポジトリです。

## スキル一覧

| スキル | 内容 |
|---|---|
| [artifact-design](skills/artifact-design/SKILL.md) | 論文要約・レポートなどの読み物 Artifact を、統一したシンプルなデザインで作るためのデザインシステム。論文要約の型、共通CSS、AIっぽさを避ける禁止事項、公開前チェックリストを含む。 |
| [notes-project-setup](skills/notes-project-setup/SKILL.md) | 新しいプロジェクトの初期設定（notesリポジトリ連携・指示欄・毎晩の学び保存タスク）を一括で行う。 |
| [paper-reading](skills/paper-reading/SKILL.md) | 論文を読んで notes に残す手順（目次確認 → 要約の各文に原文ページの出典リンクと重要箇所の原文引用 → 論文メモテンプレートで保存 → 関連ノートに[[リンク]]）。 |
| [slide-harness](skills/slide-harness/SKILL.md) | 既存のPowerPoint発表資料を、YAMLの仕様＋固定デザイン＋リンターで少ないトークンで作る・直す。数式ブロック、改行・推測表現の警告、notesへの保存手順を含む。 |

## 使い方

1. `skills/<スキル名>/SKILL.md` の内容を、claude.ai の「スキル」に新しいスキルとして登録する（または Claude にこのファイルからスキルを提案してもらう）。
2. 各スキルの `examples/` に、そのスキルで作った見本があります。

## フォルダ構成

```
skills/
  artifact-design/
    SKILL.md                                  スキル本体
    examples/paper-summary-transformer.html   見本（Attention Is All You Need の要約）
  notes-project-setup/
    SKILL.md                                  スキル本体
  paper-reading/
    SKILL.md                                  スキル本体
  slide-harness/
    SKILL.md                                  スキル本体（手順と本人の好み）
    reference/                                デザイン・YAML・ブリーフ・事実メモの形式
    scripts/                                  sections / lint / build / render など
    examples/                                 見本のYAMLと出力画像
```
