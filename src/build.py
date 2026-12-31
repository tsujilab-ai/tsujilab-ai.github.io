# ページの元（src/**/*.src.html）に FAQ・グラフ・流れ図を差し込み、公開用の HTML を書き出す。
# 使い方（リポのルートで）:
#   python src/build.py            … リポのルート（index.html・reports/<slug>/index.html）を書き換える
#   python src/build.py <フォルダ>  … 確認用に別のフォルダへ書き出す
# ページは src/**/<名前>.src.html を置くだけで見つかる。同じ場所に置く <名前>.faq.json（FAQ）・
# <名前>.card.html（トップの紹介）・<名前>.llms.md（llms.txt の行）から、トップの一覧・llms.txt・sitemap.xml も作る。
# 書き方・デザイン・公開前の確認は AGENTS.md に従う。出力の HTML は直接直さず、元ファイルを直して作り直す。
import json, math, pathlib, re, sys, html

HERE = pathlib.Path(__file__).parent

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
TOP_UPDATED = "2026-12-31"  # トップの文だけを直した日。レポートの更新日のほうが新しければ、そちらを使う
SITE = "https://tsujilab.ai/"

def beside(src, ext):
    """ページの元と同じ場所にある、同じ名前の添えファイル。無ければ None"""
    p = src.with_name(src.name.replace(".src.html", ext))
    return p.read_text(encoding="utf-8") if p.exists() else None

def meta(src, name):
    m = re.search(rf'<meta property="article:{name}" content="(\d{{4}}-\d\d-\d\d)">', src.read_text(encoding="utf-8"))
    assert m, f"{src}: article:{name} の日付が無い"
    return m[1]

def noindex(src):
    """検索に載せないページか。日付と FAQ が無くてよく、サイトマップにも載せない（AGENTS.md の 9）"""
    return '<meta name="robots" content="noindex">' in src.read_text(encoding="utf-8")

def render(src, extra):
    t = src.read_text(encoding="utf-8")
    faq = beside(src, ".faq.json") or (noindex(src) and "[]")
    assert faq, f"{src}: FAQ（.faq.json）が無い"
    faq = [(x["q"], x["a"]) for x in json.loads(faq)]
    for k, v in {"{{FAQ_HTML}}": faq_html(faq), "{{FAQ_LD}}": faq_ld(faq), **extra}.items(): t = t.replace(k, v)
    assert "{{" not in t, f"{src}: 差し込み漏れ"
    for block in t.split('<script type="application/ld+json">')[1:]:
        json.loads(block.split("</script>")[0])  # JSON-LD が壊れていたらここで止まる
    assert "cloudflareinsights" not in t, f"{src}: 計測タグは build.py が入れる。元には書かない"
    assert t.count("</body>") == 1, f"{src}: </body> がちょうど 1 つでない"
    return t.replace("</body>", BEACON + "\n</body>")

def build(root):
    """公開するファイルの {相対パス: 中身} を返す（まだ書かない）"""
    top = root / "top.src.html"
    # 古い順に並べる（同じ日なら名前の順）
    found = sorted(p for p in root.rglob("*.src.html") if p != top)
    indexed = sorted((p for p in found if not noindex(p)), key=lambda p: (meta(p, "published_time"), p.name))
    pages = indexed + [p for p in found if noindex(p)]
    reports = [p for p in indexed if p.parent.name == "reports"]
    for p in reports:
        for ext in (".card.html", ".llms.md"):
            assert beside(p, ext), f"{p}: {ext} が無い（トップと llms.txt に載らない）"
    cards, links = ("".join(beside(p, ext) for p in reports) for ext in (".card.html", ".llms.md"))
    url = {p: (p.parent.relative_to(root) / p.name.removesuffix(".src.html")).as_posix() + "/" for p in pages}
    # 写して作ったページで、元のページの URL を直し忘れたらここで止まる
    for p in pages:
        t = p.read_text(encoding="utf-8")
        for need in (f'<link rel="canonical" href="{SITE}{url[p]}">', f'<meta property="og:url" content="{SITE}{url[p]}">', f'<meta property="og:image" content="{SITE}{url[p]}'):
            assert need in t, f"{p}: 自分の URL になっていない（{need}）"
    for p in reports:
        for ext in (".card.html", ".llms.md"):
            other = set(re.findall(r"/reports/([\w-]+)/", beside(p, ext))) - {p.name.removesuffix(".src.html")}
            assert not other and f"/{url[p]}" in beside(p, ext), f"{p}: {ext} のリンクが自分のページでない {other or ''}"
    dates = [("", max([TOP_UPDATED] + [meta(p, "modified_time") for p in reports]))] + [(url[p], meta(p, "modified_time")) for p in indexed]
    files = {"index.html": render(top, {"{{REPORT_CARDS}}\n": cards})}
    for p in pages: files[url[p] + "index.html"] = render(p, {"{{CHART}}": chart(), "{{FLOW}}": flow()})
    files["llms.txt"] = (root / "llms.src.txt").read_text(encoding="utf-8").replace("{{REPORT_LINKS}}\n", links)
    files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in dates) + "</urlset>\n")
    return files

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
    for dest, text in build(HERE).items():
        path = out / dest
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print("built", path)
