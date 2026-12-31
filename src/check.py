# 公開前の確認のうち、機械で見られるものを調べる。使い方（リポのルートで）: python src/check.py
# 問題があれば 1 行ずつ出して、終了コード 1 で終わる。見た目（幅・明暗・表のはみ出し）は人が見る。
import html, pathlib, re, sys, urllib.parse
import build

ROOT = build.HERE.parent
TEXT = {".html", ".txt", ".md", ".json", ".css", ".xml"}
# 出力のどこにあってもいけない物（AGENTS.md の 2 と 6）
BANNED = {
    "手元のパス": r"[A-Za-z]:\\|/c/Users|/home/|AppData",
    "非公開リポの内部の名前": r"\.team/",
    "窓口ではないメールアドレス": r"(?<![\w.+-])(?!support@tsujilab\.ai(?![\w.-]))[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}",
    "使わない言い方": r"である。|を担当。|概算|持ち込む",
}

def check(root, files):
    """root に置いてあるファイルと、作り直した files（build.build の戻り値）を調べ、問題の一覧を返す"""
    bad = []
    pages = {k: v for k, v in files.items() if k.endswith(".html")}
    if not pages: return ["調べるページが 0 件（build.py がページを見つけていない）"]
    for name, text in files.items():
        p = root / name
        if not p.exists() or p.read_text(encoding="utf-8") != text:
            bad.append(f"{name}: 元と合わない（python src/build.py で作り直す）")
        for why, rx in BANNED.items():
            if why == "使わない言い方" and name.startswith("gogai/"): continue  # 当時の新聞の口調で書いた創作（AGENTS.md の 9）
            bad += [f"{name}: {why}「{m[0]}」" for m in re.finditer(rx, text)]
    for p in root.rglob("*.html"):
        rel = p.relative_to(root)
        if not {"src", ".git"} & set(rel.parts) and rel.as_posix() not in files:
            bad.append(f"{rel.as_posix()}: src/ に元が無いページ（計測タグもサイトマップも付かない）")
    # 元と添えファイルにも、公開してはいけない物が無いこと（src/ も公開リポにあるため。言い方は出力だけで見る）
    for p in (root / "src").rglob("*"):
        if p.suffix in TEXT:
            t = p.read_text(encoding="utf-8")
            bad += [f"{p.relative_to(root).as_posix()}: {why}「{m[0]}」" for why, rx in BANNED.items() if why != "使わない言い方" for m in re.finditer(rx, t)]
    ids = {k: set(re.findall(r'\sid="([^"]+)"', v)) for k, v in pages.items()}
    for name, text in files.items():
        base = build.SITE + name.removesuffix("index.html")
        links = re.findall(r'\s(?:(?:href|src)="|content="(?=https?://))([^"]+)"', text) if name in pages else re.findall(r"https?://[^\s)<]+", text)
        for link in links:
            if re.match(r"(?!https?:)[a-z][a-z0-9+.-]*:", link): continue  # mailto: など
            u = urllib.parse.urlsplit(urllib.parse.urljoin(base, html.unescape(link)))
            if u.netloc != "tsujilab.ai": continue  # 外のサイトは調べない（相手の都合で赤になるため）
            path = urllib.parse.unquote(u.path).lstrip("/")
            if not path or path.endswith("/"): path += "index.html"
            if path not in files and not (root / path).is_file():
                bad.append(f"{name}: リンク切れ {link}")
            elif u.fragment and path in ids and urllib.parse.unquote(u.fragment) not in ids[path]:
                bad.append(f"{name}: 行き先の見出しが無い {link}")
    return bad

if __name__ == "__main__":
    files = build.build(build.HERE)
    bad = check(ROOT, files)
    print("\n".join(bad) if bad else f"問題なし（{len(files)} ファイルを調べた）")
    sys.exit(bool(bad))
