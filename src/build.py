# ページの元（src/**/*.src.html）に FAQ・グラフ・流れ図を差し込み、公開用の HTML を書き出す。
# 使い方（リポのルートで）:
#   python src/build.py            … リポのルート（index.html・reports/<slug>/index.html）を書き換える
#   python src/build.py <フォルダ>  … 確認用に別のフォルダへ書き出す
# 書き方・デザイン・公開前の確認は AGENTS.md に従う。出力の HTML は直接直さず、元ファイルを直して作り直す。
import json, math, pathlib, re, sys, html

HERE = pathlib.Path(__file__).parent
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent

# ---- FAQ（ページごと。FAQ の HTML と JSON-LD の FAQPage の両方に使う。答えは です・ます調） ----
REPORT_FAQ = [
    ("MBA-GAME の開発で、1 人と AI は 3〜4 か月にどれくらい作ったのですか？",
     "2026 年 8 月 30 日と 12 月 19 日の main を比べると、MBA-GAME の本番コードは約 3 万行から約 11.4 万行に増えました（約 8.4 万行の増加）。テストの記述（it・test の数）は 1,120 件から 11,310 件に、確認用のスクリプトは 11 本から 204 本に、文書は約 13 万字から約 117 万字に増え、通信対戦と Android アプリも加わりました。9 月 1 日〜12 月 19 日にマージした PR は 1,196 本です。"),
    ("MBA-GAME の開発で、辻大夢と 3 つの AI はそれぞれ何を担当したのですか？",
     "辻大夢は、何を作るかを決めること（決めたことの記録 D-1〜D-160）、優先順位づけ、AI に渡す決まりと確認の手順の設計、実機での試遊、素材の利用条件の判断を受け持ちました。Claude Code は経営の計算・判定・データと確認用のスクリプト、Codex は画面・絵・PR ごとの自動レビュー、Gemini は人物の動きの動画と BGM を担当しました。"),
    ("MBA-GAME では、Gemini を何に使ったのですか？",
     "社員の動きと BGM に使いました。Gemini で人物が歩く・座る・飲むなどの動画を作り、Python と ffmpeg で作った専用の道具で、ゲームの部品（PNG の絵と JSON の座標）に作り直しています。歩きの動画は 1 周期を見つけて 12 コマを等間隔に切り出し、設備を使う動作は動いている区間を見つけて 1 秒 12 コマで切り出しました。こうして、社員 11 人の斜めの歩き 22 本、業界ごとの服装の歩き 24 本、設備を使う動作 6 種類ができました。BGM 5 曲も Gemini で作っています。"),
    ("MBA-GAME は、どんな技術で作られているのですか？",
     "TypeScript（strict）・Vite 8・Lit 3 で作っています。保存は LocalForage（IndexedDB）に、Zod によるデータの形の確認とチェックサムを組み合わせ、オフラインは Service Worker、Android は Capacitor 9 です。2 人対戦は WebSocket を使い、サーバーはゲームの計算をしません。2 台の端末が同じ乱数の種と手から 1 週間分を計算し、サーバーは週ごとに状態のハッシュを比べます。確認には Vitest（テストのファイル 1,073 本）と、Chrome DevTools Protocol で headless Chrome や Android 実機の WebView を操作するスクリプト（204 本のうち約 140 本）を使い、CI は GitHub Actions と CodeQL です。"),
    ("MBA-GAME の開発で、人がかけた時間はどうやって見積もったのですか？",
     "作業時間の記録がなかったので、2 つの方法で見積もりました。会話の記録が残っている 22 日の平均（1 日約 1.8 時間）を、コミットのあった 79 日に当てはめると約 140 時間です。コミットの時刻を、間隔 2 時間以内なら 1 つの作業として 151 のまとまりに分け、それぞれに準備の 30 分を足すと約 440 時間になります。後者には、AI だけが動いていた時間も含まれています。"),
    ("最初のコミットは 2026 年 2 月なのに、なぜ MBA-GAME の開発期間を「3〜4 か月」としているのですか？",
     "8 月までは、経営ゲームの部分を少しずつ進めていた程度だったからです。PR とレビューの流れで本格的に作り始めた 9 月 1 日から 12 月 19 日までに、全コミットの約 9 割（1,346 件中 1,194 件）が入っていて、PR もすべてこの期間にあります。そのため、ここを本格的に作った期間としました。"),
    ("MBA-GAME の開発は、従来の開発と比べて何倍速いのですか？",
     "あえて 1 つの倍率は出していません。行数から工数を出す見積もりの式は、2000 年前後の業務システムをもとに作られています。AI が書くコードは行数が増えやすいので、倍率が実態より大きく出てしまいがちです。代わりに、作った量と人がかけた時間をそのまま載せて、読んだ方が自分のチームの記録と比べられるようにしました。"),
    ("MBA-GAME では、AI が書いたコードの品質をどう確かめたのですか？",
     "4 段階で確かめました。まず AI が、変更の種類ごとに決めた確認を回してから PR を出します（テストのコードは約 17.6 万行で、本番の約 11.4 万行より多いです）。次に、Chrome DevTools Protocol で実際のブラウザや Android 実機を操作するスクリプトが、画面の流れ・配色・お金の計算・オフラインでの動きを確かめます。CI では型・ビルド・テストを回し、Codex のレビューが終わって指摘が残っていないと main に取り込めないようにしました。最後に人が Pixel と Xperia の実機で遊んで確かめ、見つかった不具合は決まりと、同じ失敗に気づけるテストに書き足しました。"),
    ("MBA-GAME の進め方を、自社の業務に取り入れることはできますか？",
     "できます。ポイントは「AI の出力を確かめる基準を先に作る」「人の仕事を、決めることと確かめることに寄せる」「失敗を手順とテストに変えていく」の 3 つで、ソフトウェア開発に限らず、ふだんの業務にも当てはめられます。つじラボ（support@tsujilab.ai）では、この知見と、事業会社で培ってきた BPR の経験を合わせて、AI の導入・活用、業務の見直し、組織の生産性向上のご相談をお受けしています。"),
]
CODE_VALIDATOR_FAQ = [
    ("code-validator とは、どんなツールですか？",
     "code-validator は、AI が書いたコードによくある危ない書き方を、コードを動かさずに探す Python 製のツールです。直接書かれたパスワードや API キー、外の値をそのまま混ぜた SQL などを 20 個のルールで調べます。つじラボが GitHub（TTMK7777/code-validator）で、MIT ライセンスで公開しています。"),
    ("code-validator を 26 リポジトリにかけて、脆弱性は見つかりましたか？",
     "いいえ、本物の脆弱性は 0 件でした。著者個人の 26 リポジトリ・3,569 ファイルを 2026 年 12 月 25 日に検査し、修正前のツールが出したセキュリティの指摘 37 件を 1 件ずつ確かめた結果です。ただし、20 個のルールで見つかる範囲の話で、脆弱性がまったく無いという意味ではありません。"),
    ("code-validator の誤検知は、どれくらい減りましたか？",
     "同じ 26 リポジトリで、セキュリティの指摘は 37 件から 15 件に減りました。消えた 22 件の内訳は、説明文や文字列の中の関数名が 8 件、外の値が入らない SQL が 7 件、「update」という単語が 6 件、接続先の書式の例が 1 件です。書き方の指摘は 1,009 件のまま変わっていません。"),
    ("code-validator の最初の版には、どんな不具合がありましたか？",
     "説明書には書いてあるのに、動いていない機能がありました。使っていない import の検査は必ず 0 件を返し、秘密鍵を探すパターンの 1 つは呼ばれておらず、検査から外すフォルダの設定も効いていませんでした。AI が 808 行を一度に書いた最初の版から、約 5 か月気づかずにいました。"),
    ("AI の出力を確かめる道具は、どう確かめればよいですか？",
     "わざと間違いを入れた見本を通し、きちんと見つかるかを先に確かめるのが近道です。「問題が無い」と「調べていない」は、どちらも 0 件に見えるからです。そのうえで自分たちの実物を通して的外れな指摘を数え、条件を緩めたときは、止めたい例がまだ止まるかも確かめます。"),
]
DISASTER_FAQ = [
    ("Japan Disaster Alert は、公式の防災アプリですか？",
     "いいえ、公式の防災サービスではありません。気象庁などが出した情報を中継する、つじラボが開発したアプリです。災害のときは、気象庁とお住まい・滞在先の市町村の発表に従ってください。"),
    ("Japan Disaster Alert は、何語に対応していますか？",
     "16 言語に対応しています。日本語・やさしい日本語・英語・中国語（簡体字と繁体字）・韓国語・ベトナム語・タイ語・インドネシア語・マレー語・フィリピン語・ネパール語・フランス語・ドイツ語・イタリア語・スペイン語です。母語話者や防災の専門家による訳の確認は、まだ済んでいません。"),
    ("Japan Disaster Alert で、避難指示や避難所が開いているかは分かりますか？",
     "いいえ、分かりません。近くの避難場所の位置は国土地理院のデータから探せますが、避難指示と、避難所が開いているかどうかは扱っていません。市町村の公式の案内で確かめてください。"),
    ("Japan Disaster Alert は、情報を取れないときにどう表示しますか？",
     "「警報なし」とは出さず、「確認できません」と表示します。津波の情報を確認できないときは、海の近くで強い揺れを感じたら高い所へ逃げるよう伝え、気象庁の公式ページへのリンクを出します。"),
    ("Japan Disaster Alert を使うと、現在地はサーバーに送られますか？",
     "避難所を探すときに、約 1 km の粗さに丸めた現在地だけを送ります。正確な現在地からの距離と並び順は、端末の中で計算します。2026 年 11 月 29 日の公開直後は正確な位置を送る作りでしたが、同じ日のうちに直し、その間に避難所の検索が使われていないことを記録で確かめました。"),
]
TOP_FAQ = [
    ("つじラボとは、どんな事業ですか？",
     "つじラボ（Tsuji Lab）は、辻大夢（Taimu Tsuji）の個人事業です。AI エージェントとの協働を仕組みにしてアプリや業務ツールを速く作り、事業会社で培ってきた BPR（業務プロセスの見直し）の経験と AI の知見を合わせて、業務の見直しと組織の生産性向上をお手伝いしています。理念は「発想を技術でカタチにし、幸福を再生産する。」です。"),
    ("つじラボには、どんなことを頼めますか？",
     "大きく 3 つです。1 つ目は、複数の AI エージェントに書く・確かめる・見直す・記録するを分担してもらい、人は決めることと確かめることに集中するやり方で、アプリや業務ツールを品質を保ったまま速く作ることです（開発チームへの仕組みづくりも含みます）。2 つ目は、事業会社で培ってきた BPR の経験と AI の知見を合わせて、どの業務に AI を使い、何を人が決め、AI の出力をどう確かめるかから、業務の流れを組み直すことです。3 つ目は、人と AI の役割分担、確かめる基準、決めたことや失敗の記録を仕組みにして、組織の生産性を上げ続けられるようにすることです。"),
    ("つじラボには、どんな実績がありますか？",
     "代表的な実績は、経営学習ゲーム MBA-GAME です。辻大夢が 3 つの AI（Claude Code・Codex・Gemini）と組んで、約 3〜4 か月で本番コードを約 3 万行から約 11.4 万行に増やし、PR 1,196 本をマージしました。非公開の開発記録から集計した数字と、その測り方をレポートで公開しています。"),
    ("連絡はどうすればいいですか？",
     "メール（support@tsujilab.ai）か、辻大夢の LinkedIn からご連絡ください。"),
]

def faq_html(items):
    return "\n".join(f'<details><summary>{html.escape(q)}</summary>\n<p>{html.escape(a)}</p></details>' for q, a in items)

def faq_ld(items):
    return ",\n".join("        " + json.dumps({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}, ensure_ascii=False) for q, a in items)

# ---- MBA-GAME レポートの図 ----
# 半月ごとのコミット数（git log より。12 月後半は 19 日まで）
HALF = [("2月", "前", 0), ("2月", "後", 11), ("3月", "前", 4), ("3月", "後", 3), ("4月", "前", 0), ("4月", "後", 18),
        ("5月", "前", 7), ("5月", "後", 5), ("6月", "前", 5), ("6月", "後", 0), ("7月", "前", 13), ("7月", "後", 22),
        ("8月", "前", 4), ("8月", "後", 60), ("9月", "前", 27), ("9月", "後", 74), ("10月", "前", 44), ("10月", "後", 245),
        ("11月", "前", 341), ("11月", "後", 186), ("12月", "前", 200), ("12月", "後", 77)]
FOCUS_FROM = 14  # 9 月前半から
LABEL = 'role="img" aria-label="半月ごとのコミット数。全 1,346 件のうち 9 月以降が 1,194 件（約 9 割）"'

def chart():
    # 広い画面は縦棒（.chart-wide）、狭い画面は横棒（.chart-narrow）。どちらを出すかは site.css が決める
    W, H, L, R, T, B = 760, 300, 40, 12, 46, 40
    n = len(HALF); mx = 360; bw = (W - L - R) / n
    p = [f'<svg class="chart-wide" viewBox="0 0 {W} {H}" {LABEL} font-size="12">',
         f'<text class="t" x="{L}" y="18" font-weight="700" font-size="14">コミットの約 9 割が 9 月以降の 3〜4 か月に集中</text>',
         f'<text class="m" x="{L}" y="36">全 1,346 件のうち 9 月 1 日〜12 月 19 日が 1,194 件</text>']
    for v in (100, 200, 300):
        y = H - B - (H - T - B) * v / mx
        p.append(f'<line class="axis" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/><text class="m" x="{L-6}" y="{y+4:.1f}" text-anchor="end">{v}</text>')
    for i, (m, h, v) in enumerate(HALF):
        x = L + i * bw + 3; bh = (H - T - B) * v / mx; y = H - B - bh
        cls = "bar focus" if i >= FOCUS_FROM else "bar"
        p.append(f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{bw-6:.1f}" height="{bh:.1f}" rx="2"/>')
        if v >= 60:
            p.append(f'<text class="t" x="{x+(bw-6)/2:.1f}" y="{y-4:.1f}" text-anchor="middle">{v}</text>')
        if h == "前":
            p.append(f'<text class="m" x="{x+bw-3:.1f}" y="{H-B+16}" text-anchor="middle">{m}</text>')
    x0 = L + FOCUS_FROM * bw + 3; x1 = W - R - 3
    p.append(f'<line class="axis" x1="{x0:.1f}" x2="{x1:.1f}" y1="{H-12}" y2="{H-12}" stroke-width="2" style="stroke:var(--brand)"/>')
    p.append(f'<text class="accent" x="{(x0+x1)/2:.1f}" y="{H-1}" text-anchor="middle" font-weight="700">本格的に作った 3〜4 か月</text>')
    p.append('</svg>')
    # 狭い画面：横棒
    rh, L2, top = 15, 74, 44
    H2 = top + n * rh + 10
    p.append(f'<svg class="chart-narrow" viewBox="0 0 360 {H2}" {LABEL} font-size="11">')
    p.append('<text class="t" x="0" y="16" font-weight="700" font-size="13">コミットの約 9 割が 9 月以降に</text>')
    p.append('<text class="m" x="0" y="32">1,346 件中 1,194 件（9/1〜12/19）</text>')
    for i, (m, h, v) in enumerate(HALF):
        y = top + i * rh; w = (360 - L2 - 40) * v / mx
        cls = "bar focus" if i >= FOCUS_FROM else "bar"
        p.append(f'<text class="m" x="{L2-6}" y="{y+10}" text-anchor="end">{m}{h}半</text>')
        p.append(f'<rect class="{cls}" x="{L2}" y="{y+1}" width="{max(w,1):.1f}" height="{rh-4}" rx="2"/>')
        p.append(f'<text class="t" x="{L2+max(w,1)+4:.1f}" y="{y+10}">{v}</text>')
    p.append('</svg>')
    return "\n".join(p)

def box(x, y, w, h, title, sub, human=False):
    cls = "box human" if human else "box"
    return (f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10" stroke-width="1.5"/>'
            f'<text class="{"accent" if human else "t"}" x="{x+w/2}" y="{y+26}" text-anchor="middle" font-weight="700" font-size="15">{title}</text>'
            f'<text class="m" x="{x+w/2}" y="{y+48}" text-anchor="middle" font-size="12">{sub}</text>')

def arrow(x1, y1, x2, y2):
    a = math.atan2(y2 - y1, x2 - x1); L = 8
    p1 = (x2 - L * math.cos(a - 0.45), y2 - L * math.sin(a - 0.45)); p2 = (x2 - L * math.cos(a + 0.45), y2 - L * math.sin(a + 0.45))
    return (f'<line class="arrow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="1.6"/>'
            f'<polygon class="arrowhead" points="{x2},{y2} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"/>')

def flow():
    # 人の担当はオレンジの枠（human=True）。広い画面は横並び（.diagram-wide）、狭い画面は縦並び（.diagram-narrow）
    steps = [("人が決める", "何を作るか・優先順位", True), ("AI が書く", "コードとテスト", False),
             ("AI が確かめる", "テスト・ブラウザ・配色", False), ("別の AI がレビュー", "PR ごとに見直す", False),
             ("人が遊んで確認", "実機で遊んで確かめる", True)]
    label = 'role="img" aria-label="1 つの変更の流れ：人が決める、AI が書く、AI が確かめる、別の AI がレビュー、人が実機で遊んで確認、気づいたことを次の決定へ"'
    W, bw, bh, gap = 760, 132, 64, 25
    x0 = (W - (5 * bw + 4 * gap)) / 2
    p = [f'<svg class="diagram-wide" viewBox="0 0 {W} 160" {label}>']
    for i, (t, s, h) in enumerate(steps):
        x = x0 + i * (bw + gap); p.append(box(x, 20, bw, bh, t, s, h))
        if i < 4: p.append(arrow(x + bw + 2, 20 + bh / 2, x + bw + gap - 2, 20 + bh / 2))
    lx, rx = x0 + 4 * (bw + gap) + bw / 2, x0 + bw / 2
    p.append(f'<path class="arrow" d="M{lx},{20+bh+2} V128 H{rx} V{20+bh+10}" stroke-width="1.6"/>')
    p.append(f'<polygon class="arrowhead" points="{rx},{20+bh+2} {rx-5},{20+bh+11} {rx+5},{20+bh+11}"/>')
    p.append(f'<text class="m" x="{W/2}" y="148" text-anchor="middle" font-size="12">気づいたことは次の決定へ（決めたことの記録 D-1〜D-160）</text></svg>')
    nw, nbw, nbh, ngap = 360, 240, 64, 22
    nx = (nw - nbw) / 2; H = 20 + 5 * nbh + 4 * ngap + 40
    p.append(f'<svg class="diagram-narrow" viewBox="0 0 {nw} {H}" {label}>')
    for i, (t, s, h) in enumerate(steps):
        y = 10 + i * (nbh + ngap); p.append(box(nx, y, nbw, nbh, t, s, h))
        if i < 4: p.append(arrow(nx + nbw / 2, y + nbh + 2, nx + nbw / 2, y + nbh + ngap - 2))
    ytop, ybot = 10 + nbh / 2, 10 + 4 * (nbh + ngap) + nbh / 2
    p.append(f'<path class="arrow" d="M{nx+nbw+2},{ybot} H{nw-14} V{ytop} H{nx+nbw+10}" stroke-width="1.6"/>')
    p.append(f'<polygon class="arrowhead" points="{nx+nbw+2},{ytop} {nx+nbw+11},{ytop-5} {nx+nbw+11},{ytop+5}"/>')
    p.append(f'<text class="m" x="{nw/2}" y="{H-12}" text-anchor="middle" font-size="12">気づいたことは次の決定へ（D-1〜D-160）</text></svg>')
    return "\n".join(p)

# ---- アクセス計測（Cloudflare Web Analytics） ----
# 全ページの </body> の直前に、ここで 1 か所だけ差し込む（ページの元には書かない）。
# トークンは Cloudflare のダッシュボード「Web Analytics → tsujilab.ai → Manage site」の JS スニペットにある値。
# ページに載る公開の値で、秘密ではない。
CF_BEACON_TOKEN = "f842d9810fe74f4cbd34336f780a7ed0"
assert re.fullmatch(r"[0-9a-f]{32}", CF_BEACON_TOKEN), "CF_BEACON_TOKEN に Cloudflare Web Analytics のトークン（32 桁）を入れる"
BEACON = ("<!-- Cloudflare Web Analytics -->"
          "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
          f"data-cf-beacon='{{\"token\": \"{CF_BEACON_TOKEN}\"}}'></script>"
          "<!-- End Cloudflare Web Analytics -->")

# ---- 組み立て ----
def render(src, faq, extra):
    t = (HERE / src).read_text(encoding="utf-8")
    t = t.replace("{{FAQ_HTML}}", faq_html(faq)).replace("{{FAQ_LD}}", faq_ld(faq))
    for k, v in extra.items(): t = t.replace(k, v)
    assert "{{" not in t, f"{src}: 差し込み漏れ"
    for block in t.split('<script type="application/ld+json">')[1:]:
        json.loads(block.split("</script>")[0])  # JSON-LD が壊れていたらここで止まる
    assert "cloudflareinsights" not in t, f"{src}: 計測タグは build.py が入れる。元には書かない"
    assert t.count("</body>") == 1, f"{src}: </body> がちょうど 1 つでない"
    return t.replace("</body>", BEACON + "\n</body>")

# ページの一覧。レポートを足すときはここに 1 行足す（あわせて sitemap.xml・llms.txt・トップの「実績とレポート」にも）
PAGES = [
    ("top.src.html", "index.html", TOP_FAQ, {}),
    ("reports/mba-game-ai-codev.src.html", "reports/mba-game-ai-codev/index.html", REPORT_FAQ, {"{{CHART}}": chart(), "{{FLOW}}": flow()}),
    ("reports/code-validator-self-check.src.html", "reports/code-validator-self-check/index.html", CODE_VALIDATOR_FAQ, {}),
    ("reports/japan-disaster-alert.src.html", "reports/japan-disaster-alert/index.html", DISASTER_FAQ, {}),
]

for src, dest, faq, extra in PAGES:
    path = out / dest
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(src, faq, extra), encoding="utf-8", newline="\n")
    print("built", path)

# 入れ漏れの確認: 書き出し先の HTML（src/ と .git/ を除く）がすべて計測タグを持つこと。
# PAGES を通さずに手で置いたページがあると、ここで止まる。
missing = [str(p.relative_to(out)) for p in out.rglob("*.html")
           if not {"src", ".git"} & set(p.relative_to(out).parts)
           and BEACON not in p.read_text(encoding="utf-8")]
assert not missing, f"計測タグが無いページ: {missing}（PAGES に足して build.py で作る）"
