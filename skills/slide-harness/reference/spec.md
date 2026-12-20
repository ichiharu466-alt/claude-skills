# スライド仕様（YAML）

```yaml
slides:
- slide: 26                 # 1始まりのスライド番号（既存スライドを上書き。枚数は変えない）
  title: Task-Lifecycle     # 任意：青帯のタイトル文言を変えるときだけ
  message: タスクは3つの状態を==一方向に==進む   # 必須・30字以内
  sub: done＝評価が終わった状態（成功とは限らない） # 任意・48字以内・用語の言い換え
  layout: flow              # points | flow | rows | compare | bars | big | figure
  ...レイアウト別の項目...
  points: [...]             # 図の意味を説明する2〜4項目・各48字以内（flow/bars/figure/big/compare では2項目以上が必須）
  eq: 'FWT = 1/K Σ_{k} c_{k,k}'  # 任意：数式ブロック（枠・中央・Cambria Mathイタリック）。message の下に入る
  notes: |                  # 任意：発表者ノート（詳細はここへ）
    ...
  cite: [3, 'NVlabs/ASPIRE .claude/skills/.../SKILL.md']  # 必須。数字は refs.yaml のキー
```
## スライドの追加・移動
```yaml
- new: aspire-why            # 新しいスライドのID（自由な英数字）
  after: 24                  # 元のデッキの番号、または別の new のID の直後に入る
  title: ASPIRE  何を解決したいか   # 青帯のタイトル
  message: ...（以下は通常と同じ）
- new: sec-sim
  after: 51
  kind: divider              # 青い区切りスライド
  title: シミュレータ
- slide: 39
  move_after: 37             # 既存スライドを移動（中身の編集と同時に可）
```
- 同じ after に複数並べると、ファイルに書いた順に並ぶ。
- build.py が最終番号（例：aspire-why→25）を表示し、render.py にはIDのまま渡せる。

- 値に `: ` や `#` や先頭の `[` `{` を含むときは `'...'` で囲む。
- 文中の記号・変数は `$c_{k,k}$` のように `$` で囲む（Cambria Mathのイタリック、`_{}` 下付き・`^{}` 上付き）。`eq:` を使うと本文の高さが約1インチ減るので、points は3つまでにする。
- 既存の画像を残すのは `layout: figure` と `keep_pictures: true` のときだけ。それ以外は本文を消して作り直す（タイトル帯とページ番号は残る）。

## レイアウト
| layout | 用途 | 項目 |
|---|---|---|
| points | 主張＋根拠3つ | `points` |
| flow | 処理・状態の流れ | `steps: [{h: 見出し, b: 説明, hl: true}]`（6個まで）、`dir: down` で縦（`who:` で左に担当）、`loop: 戻り矢印の説明`（`loop_from`/`loop_to`） |
| rows | 条件・設定・限界の一覧（表の代わり） | `rows: [{label: 8字以内, text: 70字以内、\nで2行}]`（6行まで） |
| compare | 変更前→変更後の対比 | `heads: [元, 後]`、`rows: [{label, before, after, note: 変化の意味}]`、`points` |
| bars | 数値の比較 | `items: [{label, value, hl: true}]`、`unit: '%'`、`max: 100`、グラフから読んだ値なら `approx: true` |
| big | 1つの数値を見せる（左に数値、右に説明） | `big: 99%`、`caption: 条件`、`points` 2〜3 |
| figure | 図＋説明 | `image: 絶対パス` または `keep_pictures: true`、`points`、`side: left/right` |

## 例（密度の基準は examples/aspire_sample.yaml と .png）
```yaml
- slide: 36
  message: LIBERO-Proで従来手法の==4倍==の成功率
  sub: 6条件（3スイート×2摂動）の平均、Opus 4.6
  layout: bars
  max: 100
  items:
  - {label: CaP-Agent0, value: 18.0}
  - {label: ASPIRE, value: 72.0, hl: true}
  cite: [3]
- slide: 50
  message: 指示文を変えると==目標そのもの==が変わる
  layout: compare
  heads: [元のLIBERO, 摂動後]
  rows:
  - {label: タスク変更, before: Put the bowl on the plate, after: 'Put the ==wine bottle== on the plate'}
  cite: [2]
```
