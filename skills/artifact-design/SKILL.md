---
name: artifact-design
description: 論文要約・レポート・解説などの読み物Artifactを、全プロジェクト共通の統一デザイン（色・書体・レイアウト・部品）で作るときに使う。Artifactのページを新しく書く・作り直すときは最初に読む。
---

# Artifact Design（共通デザインシステム）

読み物のArtifact（論文要約、調査レポート、解説、比較、議事メモの清書など）を、どのプロジェクトでも同じ見た目・同じ構成で作るためのデザインシステム。目的は「読み手が30秒で要点をつかみ、5分で中身を理解できる」こと。

## 0. 使い方の順番

1. Artifactサーバーの `guide`（intent → pages topic）を通常どおり読む。ページの技術ルール（viewport、テーマ、400px対応、claude:search メタなど）はそちらに従う。
2. **このスキルをこのユーザーの「デザインシステム」として扱う。** guide の design topic にある配色カード（Journal article、Annual report cover など）や「主題の色で画面を塗る」指示は使わず、下のトークンとCSSを使う。
3. 内容の型（§4）を選び、骨組みどおりに書く。
4. 共通CSS（§3）をそのまま `<style>` に貼り、必要な部品だけ使う。色や書体を勝手に変えない。
5. 公開前に §6 のチェックリストを一度だけ確認して公開する。

ユーザーが色・ブランド・書体を指定したら、その指定がこのスキルより優先する。既存ページの修正では、そのページの見た目を保つ。

## 1. デザイントークン（固定）

| 役割 | ライト | ダーク | 使いどころ |
|---|---|---|---|
| 背景 `--bg` | #faf9f5 | #1f1e1d | ページ全体（わずかに温かみのある白） |
| 本文 `--ink` | #141413 | #f0eee6 | 本文・見出し |
| 補助文字 `--sub` | #5e5d59 | #a8a69e | 著者、出典、注記 |
| 主色 `--main` | #5e5d59 | #b8b5ab | 温かいグレー。図の線、棒グラフ |
| 面 `--tint` | #f0eee6 | #292826 | 考察メモの背景のみ |
| 差し色 `--acc` | #b8613f | #d9805f | 落ち着いた赤土色。最重要の棒1本など、1ページ1か所だけ |
| 罫 `--line` | #e3e0d6 | #3a3936 | 表・区切り |
| マーカー `--mark` | #efe3d6 | #4a3b31 | 強調語・最重要数字の控えめな下線マーカー（1ページ1〜2か所） |
| 注意 `--warn` | #8a4a35 | #d6a08c | 限界・注意点の見出しのみ |

**雰囲気：余白の多い、簡素で落ち着いた読み物。** 温かみのある白地に黒い文字、見出しは明朝体、色はグレー系が基本。差し色の赤土色は1ページに1か所だけ。原色や彩度の高い色、色付きの全面帯、グラデーション、影は使わない。強調は色を増やすのではなく、大きさ・余白・配置で行う。迷ったら要素を減らし、余白を増やす。

- 書体：見出しと大きな数字は明朝体 **Noto Serif JP 500/600**、本文はゴシック体 **BIZ UDPGothic 400/700**（UDフォントで可読性優先）。フォールバックは見出し `"Hiragino Mincho ProN","Yu Mincho",serif`、本文 `"Hiragino Sans","Yu Gothic",sans-serif`。
- 文字サイズ：ページタイトル clamp(30px,4.6vw,48px)・太さ500／h2 24px／h3 18px／本文 16.5px・行間1.8・1行最大38字（日本語）／注記 13.5px。13px未満は使わない。
- 余白：セクション間 clamp(48px,7vw,96px)、段落間 1em、本文の最大幅 720px、図や表は最大 1080px。
- 角丸は 10px だけ。影は使わない。
- **揃えは左揃えだけ。** 文字の揃えだけでなく、本文の列そのものもページの左に置く（`margin:auto` で列を画面中央に置かない。広い画面では右側が空いてよい）。見出し、図の中の文字、キャプション、数字カード、ボタンも中央揃えにしない。数字の列とグラフの値だけは右揃えにして桁をそろえる。
- **不自然な改行をさせない。** `<html lang="ja">` を必ず付ける。本文の段落は日本語の通常の組み方（どこでも折り返し、行末をそろえる）にし、文節での折り返し `word-break:auto-phrase` は見出し・結論・数字カード・図の中の文字・表のセル・キャプションなど短い文字にだけ使う（共通CSSで設定済み。本文に広げると行末ががたがたになる）。数字と単位（「8枚」「2 BLEU」「約6,500万」）は `<span class="nb">` でくるみ、途中で折り返させない。図表番号は「Table&amp;nbsp;2」のように `&nbsp;` でつなぐ。見た目を整えるための `<br>` は使わない（行を分けたいなら段落を分ける）。見出しや結論の最後の行が1〜2文字だけにならないか確かめる。
- **間隔をそろえる。** セクションの間はすべて同じ（`main .band+.band` が自動でそろえる）。図・表の前後は28px、キャプションは図・表の直後に12px空けて置く。インラインの `style="margin…"` で個別に調整しない。
- **表の体裁**：縦の罫線は引かず、横の罫線だけ。見出し行の下は濃い線。セルの余白はすべて同じ（右16px・上下10px）。列見出しと1列目は折り返さない。数値の列は右揃え（`td.n`）、文字の列は左揃えで、1つの列の中で揃えを混ぜない。表の直後に記号や列の説明を `.src` で置く。
- `.kpis` は2〜3個、`.steps` は使う場合でも4個以内。

## 2. レイアウトの原則

- **結論が先。** 最初の画面に「この資料の一言結論」「主要な数字（2〜3個）」「全体像の図1枚」を入れる。
- **見出しはセクションの中身を表す短い言葉にする。** 「研究背景」「課題」「貢献」「提案手法」「実験設定」「結果」のように、何が書いてある節かが一目で分かる名詞にする。文章の見出し（「提案手法は誤差を23%減らした」など）にはしない。その節の要点は、見出しのすぐ下の1文目に書く。
- **図と表は「文章だと読み手が分かりにくい箇所」にだけ使う。** 書き終えた文章を読み手の立場で読み返し、つまずきそうな箇所を探してから、その箇所に合う形を選ぶ。
  | 文章だと分かりにくいもの | 使う形 |
  |---|---|
  | 構造・仕組み・流れ（部品のつながり、処理の順番） | 図（ブロック図、ステップ） |
  | 複数の対象を複数の観点で比べる（手法A/B/Cの性質など） | 表（行＝対象、列＝観点） |
  | 数の大小・差 | 横棒グラフ |
  | 抽象的な計算や概念（重み付け、確率など） | 具体例を使った小さな図 |
  文章で十分に伝わる箇所には図も表も置かない。図を置くたびに「文章だと何が分かりにくかったか」を一言で説明できること。説明できない図は飾りなので消す。数の上限は決めないが、同じことを文章と図の両方で長く説明しない（図を置いたら文章は要点だけにする）。
- 1セクション1メッセージ。段落は3〜4文まで。箇条書きは1階層まで。
- 表の列見出しは平易な言葉にし、専門的な列名には見出しの下か表の直後に一言の説明を添える。
- **分かりにくい単語は必ず説明する。** 読み手は専門外の人と想定する。専門用語・略語は、初めて出たところで括弧か短い一文で意味を言う（例：「BLEU（機械翻訳の自動評価指標。高いほど人の訳に近い）」）。2回目以降は説明しない。
- 用語が5語以上になるときは、**「用語集」タブ**を作り、本文の用語から `.term` リンクで飛べるようにする。
- **タブの使い方（深掘りはタブを分ける）**
  - 最初に作るときは「要約」タブだけにする（用語が多ければ「用語集」タブも）。
  - あとから特定の手法・トピックの深掘りを頼まれたら、**要約タブには情報を足さない**。深掘りした手法・トピックごとに新しいタブを1つ作り、そこに書く（例：「自己注意の詳細」「位置エンコーディング」「アブレーション実験」）。要約タブの本文・図・数字は変えない。
  - 同じ手法をさらに深掘りするときは、新しいタブを増やさずにその手法のタブに追記する。別の手法なら別のタブにする。
  - タブの並びは「要約」→ 深掘りタブ（作った順）→「用語集」。タブ名は手法・トピックの名前を短く（2〜10字程度）。数が増えたらタブの行は横スクロールになる（共通CSSで設定済み）。
  - 深掘りタブの中身：最初に一言の要点、その下に `<p class="src">原典：3.2節 Attention</p>` のように対応する原典の箇所、続けて説明。図・表・用語説明・囲み・AIっぽさのルールは要約タブと同じ。深掘りで新しく出た用語は用語集タブに追加する。
  - 既存ページに深掘りタブを足すときは、共通CSSと見た目はそのままにし、`<nav class="tabs">` にリンクを1つ、本文に `<div data-tab="名前" hidden>` を1つ足すだけにする。
- 数式は核心の1本まで。囲みに入れず、`<p class="eqn">` で1行に置く（途中で折り返さず、狭い画面では横にスクロール）。
- 数字・事実は原典にあるものだけ。原典の図表番号（例：Fig.3、Table 2）を数字の横に添える。
- 要約者の解釈・意見は「考察メモ」部品に分け、原典の主張と混ぜない。
- 長い資料（4セクション以上）は冒頭の下に横スクロールの目次リンクを1行置く。

## 2.5 AIっぽさを避ける（禁止事項）

AIっぽさとは「中身ではなく見栄えで良さそうに見せようとすること」。次のどれかに当てはまったら削るか書き直す。目指すのは「装飾を削り、強調は1ページに1〜2か所、数字には出典、言葉は普通に」。

**見た目**
- 紫や青のグラデーション、ネオン調の色、光るような影を使わない。
- **囲み（枠線・背景色の箱）は理由があるときだけ使う。** 囲んだ部分と囲んでいない部分の差が読み手に説明できないなら囲まない。許される理由は次の2つだけ。
  1. **出所が違う文章を区別するため**：要約者の意見（考察メモ `.note`）は原典の内容ではないので、背景色で分ける。
  2. **図の中で部品を表すため**：構造図の各ブロック（層、モジュールなど）は、枠そのものが図の内容。
  結論・主要数字・数式・タグ・手順・注意点は囲まない。大きさ、太さ、余白、罫線1本で区切る。
- 見出しや項目に絵文字・飾りアイコンを付けない（🚀✨💡など）。
- 全部を強調しない。太字・色・マーカー・バッジを重ねず、マーカーは1ページ1〜2か所まで。
- 中身と関係ない装飾（背景の模様、ガラス風の半透明、ホバーで動くだけの演出、カード左のアクセント線）を入れない。
- 全部大文字のラベル、見出しの一語だけ色を変える、01/02/03の飾り番号（本当に手順のときだけ可）、テーマ切替ボタンも使わない。

**文章**
- 「革新的」「画期的」「〜を解き放つ」「驚くべき」など大げさな言葉を使わない。原典の言い方より強くしない。
- 何でも3つに揃えない。箇条書きの数や長さは中身に合わせ、不揃いでよい。
- 「〜だけでなく〜も」「重要なのは〜です」「〜と言えるでしょう」のような決まり文句を使わない。
- 結論を先延ばしにする前置きと、最後に同じことを繰り返すまとめを書かない。
- 出典のない数字や、ぼかした主張（「多くの研究で示されています」）を書かない。根拠を示せないなら書かない。

**構成**
- 内容に関係なく同じテンプレート（ヒーロー → 特徴3つ → まとめ）にしない。§4の型も、中身がない節は省く。
- 情報量に対して見出しや区切りを増やしすぎない。2〜3段落に満たない内容に見出しを立てない。

## 3. 共通CSS（そのまま使う）

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&family=Noto+Serif+JP:wght@500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;
--bg:light-dark(#faf9f5,#1f1e1d);--ink:light-dark(#141413,#f0eee6);--sub:light-dark(#5e5d59,#a8a69e);
--main:light-dark(#5e5d59,#b8b5ab);--tint:light-dark(#f0eee6,#292826);--acc:light-dark(#b8613f,#d9805f);
--line:light-dark(#e3e0d6,#3a3936);--mark:light-dark(#efe3d6,#4a3b31);--warn:light-dark(#8a4a35,#d6a08c);--onmain:light-dark(#faf9f5,#1f1e1d);
--h:"Noto Serif JP","Hiragino Mincho ProN","Yu Mincho",serif;--b:"BIZ UDPGothic","Hiragino Sans","Yu Gothic",sans-serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:24px}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.8 var(--b);overflow-x:clip;line-break:strict;overflow-wrap:anywhere}
h1,h2,h3,.lead,.kpi,.blk,.io,th,td,.bar span,figcaption,.fig>p:first-child{word-break:auto-phrase}
h1,h2,h3{font-family:var(--h);font-weight:600;line-height:1.4;margin:0 0 .6em;text-wrap:balance}
h1{font-size:clamp(30px,4.6vw,48px);font-weight:500;line-height:1.25}
h2{font-size:24px;margin-top:0}h3{font-size:18px}
:is(p,ul,figure,div)+h3{margin-top:2.2em}h2+.src{margin:-.4em 0 1.2em}
p{margin:0 0 1em}.nb{white-space:nowrap}.eqn{white-space:nowrap;overflow-x:auto}a{color:inherit;text-decoration-color:var(--sub);text-underline-offset:3px}img,svg{max-width:100%}
.band{padding-block:clamp(48px,7vw,96px);padding-inline:max(5vw,16px)}
main .band+.band{padding-top:0}
.wrap{max-width:1080px}.text{max-width:720px}
.hero{border-bottom:1px solid var(--line)}
.hero h1{margin-top:.2em}
.meta{font-size:14px;color:var(--sub);margin-bottom:1.2em}
.toc{display:flex;gap:20px;overflow-x:auto;padding:12px max(5vw,16px);border-bottom:1px solid var(--line);font-size:14.5px;white-space:nowrap}
.toc a{flex:none;text-decoration:none;color:var(--ink)}
.tabs{display:flex;gap:24px;overflow-x:auto;padding-inline:max(5vw,16px);border-bottom:1px solid var(--line)}
.tabs a{flex:none;display:flex;align-items:center;min-height:48px;text-decoration:none;color:var(--sub);border-bottom:2px solid transparent;font-size:15px}
.tabs a[aria-current=page]{color:var(--ink);border-color:var(--ink)}
.term{text-decoration:underline dotted var(--sub);text-underline-offset:4px;color:inherit}
.gl details{border-bottom:1px solid var(--line)}.gl details:first-of-type{border-top:1px solid var(--line)}
.gl summary{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:48px;padding:10px 0;cursor:pointer;list-style:none;font-family:var(--h);font-weight:600}
.gl summary::-webkit-details-marker{display:none}.gl summary::after{content:"＋";flex:none;color:var(--sub);font-family:var(--b);font-weight:400}
.gl details[open] summary::after{content:"－"}.gl details p{margin:0 0 14px}
.gl-all{font:inherit;font-size:14px;color:var(--sub);background:none;border:0;padding:0;min-height:44px;cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.ex{display:grid;gap:6px;font-size:15px}
.ex div{display:grid;grid-template-columns:5em minmax(0,1fr) 4em;gap:10px;align-items:center}
.ex i{display:block;height:10px;border-radius:5px;background:var(--line)}.ex i s{display:block;height:100%;border-radius:5px;background:var(--main)}
.ex em{font-style:normal;text-align:end;font-variant-numeric:tabular-nums;color:var(--sub)}
.arch{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px 16px;align-items:start}
.stk{border:1px solid var(--main);border-radius:10px;padding:12px}
.stk h3{font-size:15px;margin:0 0 8px}
.blk{border:1px solid var(--line);border-radius:10px;padding:6px 10px;margin-top:6px;font-size:14px}
.blk.att{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.io{font-size:13.5px;color:var(--sub);margin:0}
.lead{margin-bottom:32px}
.lead strong{background:linear-gradient(transparent 62%,var(--mark) 62%)}
.lead .say{font-family:var(--h);font-weight:500;font-size:clamp(20px,2.6vw,26px);line-height:1.6;margin:0;text-wrap:pretty}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,140px),1fr));gap:16px;margin-bottom:28px}
.kpi{border-top:1px solid var(--line);padding-top:10px}
.kpi b{display:block;font-family:var(--h);font-weight:500;font-size:clamp(30px,4vw,40px);line-height:1.1}
.kpi.hit b{color:var(--ink);background:linear-gradient(transparent 62%,var(--mark) 62%);display:inline}
.kpi>span{display:block;font-size:14px;color:var(--sub);margin-top:6px}
.fig{margin:28px 0;overflow-x:auto}
.fig>p:first-child{margin:0 0 12px;font-weight:700}
.fig figcaption,.src{font-size:13.5px;line-height:1.7;color:var(--sub);margin-top:12px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,140px),1fr));gap:12px}
.step{border-top:1px solid var(--line);padding-top:10px}
.step b{display:block;font-family:var(--h)}
.bars{display:grid;gap:10px}
.bar{display:grid;grid-template-columns:minmax(0,13em) minmax(0,1fr) 4em;gap:10px;align-items:center;font-size:14.5px}
.bar i{display:block;height:14px;border-radius:7px;background:var(--line)}
.bar i s{display:block;height:100%;border-radius:7px;background:var(--main);text-decoration:none}
.bar.hit i s{background:var(--acc)}
.bar em{font-style:normal;text-align:end;font-variant-numeric:tabular-nums}
.note{background:var(--tint);border-radius:10px;padding:16px 20px;margin:0 0 1em}
.note h3{font-size:15px;color:var(--sub);margin-bottom:.3em}.note p:last-child{margin-bottom:0}
.warn h2,.warn h3{color:var(--warn)}
.tbl{overflow-x:auto;margin:28px 0 0}
.tbl+.src{margin:12px 0 28px}
table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.6}
th,td{border-bottom:1px solid var(--line);padding:10px 16px 10px 0;text-align:start;vertical-align:top}
th{border-bottom-color:var(--ink);font-size:14px;white-space:nowrap}td:first-child{white-space:nowrap}
th{font-family:var(--h)}td.n{text-align:end;font-variant-numeric:tabular-nums}
.cite{font-size:13.5px;color:var(--sub);border-top:1px solid var(--line)}
:focus-visible{outline:3px solid var(--main);outline-offset:2px}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
@media(max-width:600px){.kpis{grid-template-columns:minmax(0,1fr)}.bar{grid-template-columns:minmax(0,1fr) 4.5em}.bar i{grid-column:1/-1;grid-row:2}
table{font-size:13.5px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;color:var(--sub)}}
</style>
```

部品の書き方（HTML）：

```html
<!-- 結論（囲まない。大きめの明朝体で置く） -->
<div class="lead"><p class="say">一言結論。<strong>最重要の部分</strong>だけ強調。</p></div>
<!-- 主要数字（.hit は最重要の1つだけ） -->
<div class="kpis"><div class="kpi hit"><b>−23%</b><span>誤差（Table 2）</span></div>…</div>
<!-- 横棒：%幅で描く。値は原典どおり -->
<div class="bars"><div class="bar hit"><span>提案手法</span><i><s style="width:77%"></s></i><em>0.77</em></div>…</div>
<!-- 手順・仕組み -->
<div class="steps"><div class="step"><b>入力</b>説明…</div>…</div>
<!-- 要約者の考察（原典の主張と分ける） -->
<div class="note"><h3>考察メモ（要約者）</h3><p>…</p></div>
```

タブ（ページ内で切り替え。URLの #名前 で開くタブを決める。名前は英数字とハイフン。深掘りタブも同じ形で足す）：

```html
<nav class="tabs" aria-label="表示の切り替え"><a href="#summary">要約</a><a href="#self-attention">自己注意の詳細</a><a href="#glossary">用語集</a></nav>
<div data-tab="summary">…本文…</div>
<div data-tab="self-attention" hidden><section class="band"><div class="wrap text"><h2>自己注意の詳細</h2>
<p class="src">原典：3.2節 Attention</p>…</div></section></div>
<div data-tab="glossary" hidden><section class="band"><div class="wrap text"><h2>用語集</h2>
<button class="gl-all" type="button" id="gl-all">すべて開く</button>
<div class="gl"><details id="g-bleu"><summary>BLEU</summary><p>説明…</p></details>…</div></div></section></div>
<!-- 本文中の用語：<a class="term" href="#g-bleu">BLEU</a> -->
<script>{
const show=()=>{const h=location.hash.slice(1),el=h&&document.getElementById(h),
tab=document.querySelector(`[data-tab="${CSS.escape(h)}"]`)||el?.closest('[data-tab]')||document.querySelector('[data-tab]'),t=tab.dataset.tab;
document.querySelectorAll('[data-tab]').forEach(e=>e.hidden=e.dataset.tab!==t);
document.querySelectorAll('.tabs a').forEach(a=>{if(a.hash.slice(1)===t)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
if(el?.tagName==='DETAILS')el.open=true;if(el&&h!==t)el.scrollIntoView();else scrollTo(0,0)};
addEventListener('hashchange',show);show();
const b=document.getElementById('gl-all');b?.addEventListener('click',()=>{const d=[...document.querySelectorAll('.gl details')],o=d.some(x=>!x.open);d.forEach(x=>x.open=o);b.textContent=o?'すべて閉じる':'すべて開く'});
}</script>
```

具体例の小さな図（重みなどの抽象概念を見せる）：

```html
<div class="ex"><div><span>単語</span><i><s style="width:40%"></s></i><em>0.40</em></div>…</div>
```

4列以上の表は `class="stack"` を付け（スマホで行ごとの縦並びになる）、次のスクリプトを `</body>` の直前に置く。

```html
<script>{for(const t of document.querySelectorAll("table.stack")){const h=[...t.rows[0].cells].map(c=>c.textContent);for(const r of [...t.rows].slice(1))[...r.cells].forEach((c,i)=>c.dataset.l=h[i]||"")}}</script>
```

構造図 `.arch` は、`.stk` を2つ並べたあとに `.io`（入出力の説明）を2つ続けて書くと、図の高さが違っても説明の位置がそろう。SVG図は `fill="var(--main)"` などトークンで塗り、`clientWidth` に合わせて描く。

## 4. 内容の型

### 4-1. 論文要約（paper-summary）

上から次の順。見出しは下の太字の言葉をそのまま使い、論文の一般的な書き方（背景 → 課題 → 貢献 → 手法 → 実験 → 結果 → 結論）にそろえる。書く前に原典の章立て（目次）を確認し、各見出しの直下に `<p class="src">原典：3章 Model Architecture</p>` のように対応する章を書く。原典に該当する内容がない節は省く（作らない）。仕組みを示す構造図には `.arch`／`.stk`／`.blk`（`.att` で強調ブロック）を使う。

1. **冒頭** `.hero`（白地、下に罫線1本）：論文タイトル（原題。和訳は下に小さく）、著者（3名超は「筆頭著者 ほか」）、掲載誌/会議・年、DOI/arXivリンク、分野（2〜4語を「・」でつないだ1行の文字）。
2. **タブ** `.tabs`（用語集が必要なとき、または深掘りタブを足したとき。§2「タブの使い方」）。タブを使うときは目次 `.toc` は置かない。
3. **要点**（最初の画面）：`.lead` に一言結論（何を・どうやって・どれだけ良くなったか）、`.kpis` に主要な数字2〜3個（各に図表番号）、`.fig` に全体像の図1枚。
4. **研究背景**：その分野で当時何が主流で、どんな研究が進んでいたか。原典の Introduction・Background／Related Work に対応。
5. **課題**：既存手法の何が問題だったか。背景と混ぜず、「何が足りないのか」だけを書く。
6. **貢献**：著者自身が主張する貢献を箇条書きで（原典の Abstract・Introduction 末尾・Conclusion から拾う）。要約者の評価は入れない。
7. **提案手法**：仕組みの説明。原典に「なぜこの設計か」の章（Why 〜、Analysis など）があれば `h3` で続ける。抽象的で分かりにくい核心は具体例の小さな図で見せる（説明用の値なら明記）。数式は核心の1本まで、各記号の意味を添える。
8. **実験設定**：データ、比較対象、評価指標、計算環境、学習の設定。項目が多いので「項目／内容」の2列の表にしてよい。
9. **結果**：原典の Results の小見出しに合わせて `h3` で分ける（主実験、アブレーション・条件を変えた比較、追加タスクなど）。主要な比較は `.bars`。
10. **限界と今後の課題** `.warn`：著者自身が認める限界・今後の課題と、読む上での注意（評価の偏り、記載がない点など）。
11. **結論**：原典の Conclusion の要旨。新しい情報は足さない。
12. **考察メモ** `.note`（任意）：要約者の解釈、応用の可能性、自分の研究との関係。
13. **引用情報** `.cite`：書誌情報（著者, 年, タイトル, 掲載先, DOI）と、参照した版（arXiv v7 など）。
14. **用語集タブ**（用語が5語以上のとき）：用語ごとに開閉式（プルダウン）の `<details><summary>用語</summary><p>説明</p></details>` にし、最初はすべて閉じておく。一覧の上に「すべて開く」ボタンを置く。本文の `.term` リンクから飛んだときは、その用語が自動で開く。説明は1〜2文で、ほかの専門用語を使わずに書く。

ルール：
- 原典にない数字・結論を作らない。読めなかった・不明な点は「本文に記載なし」と書く。
- 誇張しない（「示唆された」を「証明した」にしない）。原典の確度の言い回しを保つ。
- 専門外の読者を想定し、略語・専門用語は初出で意味を説明する（§2）。
- 本文の分量目安：全体で1,500〜3,000字。要点セクションだけ読めば結論が分かること。

### 4-2. その他の読み物（report / explainer）

同じ骨組みを使う：冒頭 → 要点（結論・数字・図1枚）→ 中身を表す短い見出しの本文セクション → 注意点 → 出典。新しい型が必要になったら、このスキルに 4-3 以降として追記する。

## 5. タイトルとメタ

- `<title>`：2〜4語の具体的な名前（例：「拡散モデル蒸留論文の要約」）。
- `<meta name="claude:search">`：ページが何か、何ができるか、見た目（温かみのある白地・明朝体見出しの簡素な読み物）を2〜4文で。

## 6. 公開前チェック（1回だけ）

- [ ] 最初の画面に一言結論・主要数字・図1枚がある
- [ ] 見出しが論文の構成（研究背景・課題・貢献・提案手法・実験設定・結果・限界と今後の課題・結論）に沿い、各見出しの下に原典の対応章がある
- [ ] 各図・表に「文章だと何が分かりにくいか」の理由がある／飾りの図がない
- [ ] 専門用語・略語に初出で説明がある（多ければ用語集タブ）
- [ ] すべての数字に原典の図表番号か出典がある／原典と一致している
- [ ] §2.5 のAIっぽさに当てはまる箇所がない（装飾・大げさな言葉・決まり文句・繰り返しのまとめ・出典のない数字）
- [ ] 派手な色がない（グレー系＋差し色1か所のみ）／マーカー `--mark` の使用が1〜2か所
- [ ] 要約者の意見が `.note` に分かれている
- [ ] 深掘りの内容が要約タブに混ざらず、手法・トピックごとのタブに分かれている
- [ ] 400px幅で横スクロールが出ない（表・図は個別に横スクロール）
- [ ] 720pxと400pxの両方で、中央揃え・単語の途中での改行・1〜2文字だけの最終行・不揃いな間隔がない（スクリーンショットで実際に確認する）
- [ ] ライト・ダーク両方で読める（トークン以外の色を直書きしていない）
- [ ] トークン・書体・CSSをこのスキルから変えていない（ユーザー指定がある場合を除く）
