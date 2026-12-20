---
name: "slide-harness"
description: 既存のPowerPoint発表資料（ゼミ・研究発表）のスライドを、少ないトークンで作成・修正するハーネス。YAMLで1枚ずつ仕様を書き、決まったデザインで組み立て、文章量と強調をリンターで自動チェックする。青い区切りスライドごとにサブエージェントを分ける。「スライドを作って」「サブスライドを埋めて」「発表資料を直して」で使う。
---

# slide-harness：トークンを節約して良いスライドを作る

## 考え方（なぜ安くなるか）
1. **描画コードを書かない**：エージェントは短いYAML（1枚10〜20行）だけを書く。デザインは `scripts/slidekit.py` に固定。
2. **見る前に検査する**：`lint.py` が文字数・項目数・強調の有無・曖昧語・出典をテキストだけで判定する。画像を見るのはリンターが通ってから。
3. **見るのは1回・1枚の画像**：`render.py` は対象スライドだけを抜き出して変換し、1枚の一覧画像にする（全体変換より速く、画像も1枚）。
4. **資料を読むのは1回**：論文・GitHubの調査結果は `facts/<出典>.md` にまとめ、全員がそれを使う。各エージェントが論文を読み直さない。
5. **報告は短く**：サブエージェントの返答は6行以内。

## 準備
- 必要なもの：`pip install python-pptx pyyaml pillow`、LibreOffice（soffice）、pdftoppm。
- `scripts/` はこのスキルのフォルダ内。`examples/` に出典表（refs.yaml）と、全レイアウトを使った見本（aspire_sample.yaml と出力画像）がある。

## 手順
### 0. 全体を把握する（メイン）
```
python3 scripts/sections.py DECK.pptx
```
青い区切りスライド（例：ASPIREの設計、Mujoco、RoboCasa）ごとに、スライド番号・タイトル・1行目・空かどうかが出る。**デッキ全体をレンダリングしない。**
区切りに合わないスライド（例：RoboCasaの区切りの中にLIBERO-PRO）があれば、作業前に本人へ1行で確認する。

### 1. 事実メモを作る（出典ごとに1回だけ）
`facts/<出典キー>.md` が無い出典だけ、調査エージェントを1体出す（`reference/facts.md` の形式。120行以内、1行1事実＋出典位置）。
すでにあれば再調査しない。足りない事実だけ追記する。プロジェクトや作業フォルダに保存して次回も使う。

### 2. 区分ブリーフを書く（メイン。ここが品質を決める）
大きな区分（青い区切り：ASPIREの設計、LIBERO系統、Mujoco…）ごとに `briefs/<区分>.md` を書く。形式は `reference/brief.md`。
- 「聞き手がこの区分を理解するには何が必要か」を、理解の順番どおり4〜10項目で並べる（例：ASPIREなら 何を解決したいか → 全体構成 → 各要素 → 実験 → 結果 → 限界）。
- 各項目に、使う事実の場所（facts の見出し）と、既存スライドの扱い（そのまま／作り直し／移動）を書く。
- スライドの枚数は決めない。1項目を何枚で見せるか、スライドを追加するかはサブエージェントが決める（**スライドの追加は自由**。削除はしない）。
- 区分の中身と合わない既存スライドは、どこへ移すかも書く（`move_after`）。

### 3. 区分ごとにサブエージェントを出す
**1つの区分＝1体**。渡すのはブリーフ・facts・style.md・spec.md のパスだけ（`reference/agent_prompt.md` の雛形）。
推奨モデル：sonnet（YAMLを書くだけなので十分）。
各エージェントの作業ループ：
```
specs/<区分>.yaml を書く（既存の編集は slide:、追加は new:+after:）
python3 scripts/lint.py specs/X.yaml                      # OKになるまで直す（画像を見ない）
python3 scripts/build.py DECK specs/X.yaml -o /tmp/X.pptx --refs refs.yaml   # 最終番号が表示される
python3 scripts/render.py /tmp/X.pptx 24-40 -o /tmp/X.png   # 区分の範囲を一覧画像で1回だけ見る
```
レンダリングは最大2回。

### 4. まとめる（メイン）
```
python3 scripts/build.py DECK specs/*.yaml -o OUT.pptx --refs refs.yaml
python3 scripts/render.py OUT.pptx <触った番号> -o check.png
```
一覧画像を1回見て、問題のある区分の担当にだけ差し戻す。`sections.py OUT.pptx` で区分と中身が合っているかも確認する。

## 守ること
- デザインとルール：`reference/style.md`。YAMLの書き方とレイアウト：`reference/spec.md`。
- スライド番号は元のデッキの番号で指定する（追加で番号がずれても、指定はずれない）。
- 必要なレイアウトが無いときは、1枚専用のコードを書かずに `slidekit.py` にレイアウトを1つ足す（全員が再利用できる）。
- pptxのXMLを読まない、画像を高解像度で見ない、論文を丸ごと読み直さない。
- 詳しい説明はスライドに書かず `notes:`（発表者ノート）へ移す。
- 確認できない事実は書かない。根拠は論文か公式GitHubだけ。
