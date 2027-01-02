# AGENTS.md — つじラボのサイト（tsujilab.ai）の決まり

https://tsujilab.ai/ のページを足す・直すときの決まりの正本です。人も AI（Claude Code・Codex など）もこの文書に従います。
ほかのプロジェクトからサイトのページを作るときも、ここを読みます（決まりを別の場所に書き写さない）。

## 1. 構成と作り方

| 場所 | 中身 |
|---|---|
| `src/top.src.html` | トップの元 |
| `src/reports/<slug>.src.html` | レポートの元 |
| `src/build.py` | 元に FAQ・グラフ・図を差し込んで公開用の HTML を書き出す。FAQ の本文もここ |
| `src/images/*.html` | OG 画像・アイコンの元（headless Chrome で撮る） |
| `index.html`・`reports/<slug>/index.html` | **出力**。直接直さない（元を直して作り直す） |
| `assets/site.css` | 見た目のすべて（明暗 2 テーマ） |
| `llms.txt`・`sitemap.xml`・`robots.txt` | AI と検索エンジン向けの案内 |

作り直す: リポのルートで `python src/build.py`（確認用に別の場所へ出すなら `python src/build.py <フォルダ>`）。
差し込み漏れ（`{{…}}` が残る）と JSON-LD の書き損じは、ビルドが止めます。

アクセス計測（Cloudflare Web Analytics）のタグは、`src/build.py` が全ページの `</body>` の直前に入れます。ページの元には書きません。`PAGES` を通さずに置いた HTML でタグが無いものがあると、ビルドが止めます。

### レポートを足すとき

1. `src/reports/<slug>.src.html` を、今あるレポートを写して作る（`<slug>` は英小文字とハイフン）
2. `src/build.py` に FAQ の一覧を足し、末尾の `PAGES` に 1 行足す
3. 画面写真は `reports/<slug>/img/`、OG 画像は `reports/<slug>/og.png`（元は `src/images/` に置く）
4. トップの「実績とレポート」、`sitemap.xml`、`llms.txt` に 1 件ずつ足す
5. 下の「公開前の確認」を通す

## 2. 文体

- **です・ます調**で、やわらかく、分かりやすく。である調・体言止めの連続は使わない
- 1 文を短く。1 つの文で言うことは 1 つ
- 見出し（h2）は**問いかけの形**にする（「何ができた？」「どう役割を分けた？」）。ただし「要約」「よくある質問」「測り方と出典」「著者について」のような定番の節はそのまま
- 「**ラベル**：説明」の形を続けすぎない。続くなら文章か表にする（出典の一覧のような箇条は可）
- 硬い言葉は言いかえる

  | 避ける | 使う |
  |---|---|
  | 検査のスクリプト | 確認用のスクリプト |
  | 概算 | 見積もり |
  | 工数（人の作業時間の意味で） | 人がかけた時間 |
  | 試遊する | 遊んで確かめる |
  | 持ち込む | 取り入れる |
  | 〜を担当。 | 〜を担当しました。 |

- 数字は、何と何を比べたか・いつの時点か・どう数えたかと一緒に出す。測っていないことは「見積もり」と書き、断定しない
- 書かないこと
  - 「従来の N 倍速い」のような倍率や、行数から工数を出す式（COCOMO など）による比較
  - 経歴の細部（会社名・年数・役職）。経歴は LinkedIn に任せ、ページでは「事業会社で培ってきた BPR の経験」と書く
  - 「既存のゲームを拡張」という言い方
  - 過去問（著作物）の本文。画面写真は経営モードの画面だけを使う
  - 手元の環境のパス・個人のメールアドレス・非公開リポジトリの中身そのもの（集計した数字と測り方だけを出す）
- 代表者の名前（辻大夢・Taimu Tsuji）は、トップの「代表者」とレポートの「著者について」だけに書く（2027-01-02 の決定）。ほかの所では「個人」「人」「1 人」「代表者」と書く（英語は one person / the only human developer など。he/she は使わない）。JSON-LD の `Person` は残す

## 3. 何を先に伝えるか

- トップは、数字より先に**つじラボの取り組み（3 本の柱）**を伝える。「お手伝いします」「頼めます」のような、仕事の募集に読める言い方は使わない（2026-12-26 の決定）。柱の名前と順番は次で固定
  1. **AI エージェントと、速く確かに作る** — AI エージェントとの協働を仕組みにして、品質を保ったまま速く作る
  2. **AI の知見を生かした BPR** — 事業会社で培ってきた BPR の経験と AI の知見を合わせて、業務の流れを組み直す
  3. **生産性を上げ、続く形にする** — 役割分担・確かめる基準・決めたことや失敗の記録を仕組みにする
- トップの節の順番は、取り組み → YouTube → 実績とレポート → 空想新聞 → よくある質問 → 英語の要約 → 連絡先 → 代表者（2027-01-02 の決定。代表者はいちばん下）
- MBA-GAME の数字を新しくするときは、トップ・レポートの「その後はどうなった？」・`src/build.py` のトップの FAQ・`llms.txt` を一緒に直し、いつの時点かを書く
- 柱ごとに、根拠（`.proof`）を 1 行添え、レポートの該当の節へリンクする
- 相談の呼びかけは、どのページにも置かない（2026-12-26 の決定）。トップの末尾にだけ、連絡先の枠を置く。連絡先は `support@tsujilab.ai` と LinkedIn（https://www.linkedin.com/in/taimu-tsuji-841902393/ ）
- レポートは、読む人別の入口（`.audience`）を冒頭に置く。今の読み手: AI 導入の担当者・開発者・キャリアエージェント/採用担当・ゲーム開発者/ゲームが好きな方

## 4. AI に引用されやすい形（AIO）

どのページも次の形にそろえます。

1. `<title>` と `meta description` に、そのページの答えを 1〜2 文で書く（固有名と数字を入れる）
2. ヒーローの中に **3 行の要約**（`.summary`。見出しは「要約」）
3. 各節の最初の段落を、その節の答えの 1 文にする（`<p class="answer">`）
4. **FAQ** は `src/build.py` に書く。HTML の `<details>` と JSON-LD の `FAQPage` の両方に同じ文が入る。質問は単独で読んでも分かるように固有名を入れ（「MBA-GAME の開発で、…ですか？」）、答えは 1 文目で結論を言う
5. **JSON-LD**（`@graph`）: トップは `Organization`・`Person`・`WebSite`・`FAQPage`、レポートは `Organization`・`Person`・`Article`・`FAQPage`。`@id` はページをまたいで同じもの（`https://tsujilab.ai/#org`・`#taimu`・`#site`）を使う
6. 英語の要約（`<section class="en" lang="en">`）を末尾に置く
7. `canonical`・`og:*`（画像は 1200×630）・`article:published_time` を入れる
8. `llms.txt` に 1 件、`sitemap.xml` に `lastmod` つきで 1 件足す

## 5. デザイン（デザイン C）

色はすべて `assets/site.css` のトークンを使い、ページに色を直接書かない。

| トークン | ライト | ダーク | 用途 |
|---|---|---|---|
| `--brand` | `#e86f22` | `#f08a45` | コーポレートカラー（ロゴのオレンジ）。線・帯・飾り |
| `--brand-ink` | `#b5500f` | `#f59a5b` | 白地・暗地に載せる**オレンジの文字**（AA を満たす濃さ） |
| `--hero-bg` / `--on-hero` | `#b5500f` / `#fff` | `#8a3d0c` / `#fff` | ヘッダーとヒーローの面と、その上の文字 |
| `--brand-soft` | `#fdf1e8` | `#2a1b11` | 連絡先の枠（`.cta`）など薄い面 |
| `--text` / `--muted` / `--bg` / `--panel` / `--line` | | | 本文・補足・背景・カード・罫線 |
| `--radius` | 18px | | カードの角 |

- 背景色と文字色は必ず組で指定する。明暗どちらのテーマでも読めること（WCAG AA 4.5:1 以上）
- `#e86f22` をそのまま文字色にしない（白地で AA を割る）。オレンジの文字は `--brand-ink`
- 部品（新しく作る前に、まずこの中から選ぶ）

  | クラス | 使いどころ |
  |---|---|
  | `.hero` + `.kicker` + `h1` + `.lead` | ページ冒頭のオレンジの面 |
  | `.summary` | 3 行の要約（ヒーローの中の白いカード） |
  | `.kpis` > `.kpi`（`.v` `.k`） | 大きな数字 4 つ |
  | `.offers` > `.offer`（`h3` `p` `.proof`） | 3 本の柱のカード（上辺にオレンジの帯） |
  | `.audience` | 読む人別の入口 |
  | `.answer` | 各節の冒頭の答えの 1 文（太字） |
  | `.table-wrap` > `table` | 表。4 列の数字の表は狭い画面で枠の中を横に送る、3 列の文章の表は折り返して収める |
  | `.cards` | 番号つきの仕組みの一覧 |
  | `.shots` | スマホの画面写真 4 枚（448×952 の jpg） |
  | `figure.chart` / `figure.diagram` | グラフ・流れ図。広い画面用（`-wide`）と狭い画面用（`-narrow`）の 2 枚の SVG を `build.py` で作る |
  | `.feature` | トップのレポートの紹介 |
  | `.channel` | トップの YouTube チャンネルの紹介（カード全体がリンク） |
  | `.author` | 著者・代表者のカード |
  | `.cta` | トップの連絡先の枠 |
  | `.btn` / `.btn.ghost` | ボタン（押せる高さ 44px 以上） |
  | `.en` | 英語の要約 |
- 部品を足すときは `assets/site.css` に足し、明暗両方で読みやすさを測る
- ロゴは `assets/brand/` のものを使う（横長＝ヘッダー、丸＝著者のカードとアイコン）

## 6. 公開前の確認

ローカルで `python -m http.server <port> --bind 127.0.0.1` を立て、実際のブラウザで見る（確認が済んだら止める）。

- [ ] `python src/build.py` が通る（差し込み漏れ・JSON-LD の書き損じがない）
- [ ] 幅 375px と 1280px、ライトとダークの 4 通りで画面を撮って目で見る
- [ ] 横にはみ出さない（`document.documentElement.scrollWidth` と `clientWidth` が同じ）。表は `.table-wrap` の中だけで送る
- [ ] 壊れた画像が 0（`img.naturalWidth === 0` が無い）
- [ ] 新しい部品・色は明暗両方で AA（4.5:1）以上
- [ ] 文体: 出力の HTML を「である。」「担当。」「概算」「持ち込む」で検索して残っていない（「工数」は見積もりの式の説明でだけ使う）
- [ ] 公開してはいけないものが無い: 手元のパス（`C:\`・`/c/Users`・`AppData`）、個人のメールアドレス、非公開リポジトリの内部の名前（`.team/` など）、過去問の本文
- [ ] トップの紹介・`llms.txt`・`sitemap.xml` を足した／直した

## 7. 公開の手順

- `main` に直接 push しない。ブランチを切って PR を出す
- コミットの作者は**つじラボの名義**（`Taimu <support@tsujilab.ai>`）にする。手元の git の既定（個人のアドレス）を使わない
  ```
  git -c user.name="Taimu" -c user.email="support@tsujilab.ai" commit -m "…"
  ```
- マージは `gh pr merge <番号> --repo tsujilab-ai/tsujilab-ai.github.io --rebase`（squash にすると作者が自分のアカウントに置き換わる）
- GitHub Pages は `main` の `/` をそのまま配信する（`.nojekyll` あり）。マージから 1〜2 分で https://tsujilab.ai/ に出る。出たら本番の URL でも開いて確かめる

## 8. 画像を作り直すとき

`src/images/` の HTML を headless Chrome で撮ります（`<chrome>` は手元の Chrome の実行ファイル）。

```
<chrome> --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --allow-file-access-from-files --window-size=1200,630 --screenshot=<出力先>/og.png file:///<リポの場所>/src/images/og-mba-game-ai-codev.html
```

アイコンは `favicon.html` を 48×48、`apple-touch-icon.html` を 180×180 で撮り、リポのルートに置きます。

## 9. 空想新聞（`/gogai/`）

生成AI と作った創作の読み物です。レポートではないので、4 の決まりのうち FAQ と JSON-LD は付けず、検索に載せません（`noindex`。`sitemap.xml` と `llms.txt` にも足しません）。創作が事実として引用されるのを防ぐためです。

- 元の `src/gogai.src.html` は、記事を管理する別のリポが書き出します。ここでは直接直しません
- **創作であることと、生成AI で作ったことの表示を外さない**。ページの冒頭、記事ごとの先頭、生成した画像の中と説明、OG 画像の 4 か所に入れます
- 画像は `gogai/img/<id>.jpg`（1200×800）と `<id>-s.jpg`（480×320）。OG 画像の元は `src/images/og-gogai.html`
- 書体 `assets/fonts/gogai-serif-*.woff2` は、紙面に出る字だけを Noto Serif JP（SIL OFL 1.1、`assets/fonts/OFL.txt`）から抜き出したものです。記事の字が増えたら作り直します（無い字は端末の明朝で出ます）
- 紙面の色は `--paper`・`--paper-ink` などのトークンを組で使い、明暗どちらのテーマでも同じ紙の色にします

## 10. ゲームの規約とポリシー（`/mba-game/terms/`・`/mba-game/privacy/`）

ゲーム「MBA GAME」の文書で、このサイト自体の規約ではありません。ストアとゲームの画面から開かれます。

- **URL は変えない**。英語は同じページの `#english` です
- 文面の正本はゲームの側の文書です。`src/mba-game/*.md` に**そのまま**置き、ここでは直しません。直したい所はゲームの側へ知らせます
- 文面が変わったら `.md` を差し替えて `python src/build.py` を動かします。出力の文面が元と 1 字でも違うと、ビルドが止めます
- 2 の文体と 4 の決まり（FAQ・JSON-LD など）は当てはめません。当面は `noindex` とし、`sitemap.xml` と `llms.txt` にも足しません
