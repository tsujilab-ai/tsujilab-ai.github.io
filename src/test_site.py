# python -m unittest discover -s src
# 確認用のスクリプトが、わざと入れた間違いを本当に見つけるかを調べる（「0 件」が「調べていない」にならないように）。
import pathlib, shutil, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build, check

class Site(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "site"
        shutil.copytree(check.ROOT, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.src = self.root / "src"

    def problems(self, rebuild=True):
        files = build.build(self.src)
        if rebuild:
            for k, v in files.items():
                (self.root / k).parent.mkdir(parents=True, exist_ok=True)
                (self.root / k).write_text(v, encoding="utf-8", newline="\n")
        return check.check(self.root, files)

    def edit(self, name, old, new):
        p = self.src / name; t = p.read_text(encoding="utf-8"); self.assertIn(old, t)
        p.write_text(t.replace(old, new, 1), encoding="utf-8", newline="\n")

    def add_report(self, slug, day):
        for ext in (".src.html", ".faq.json", ".card.html", ".llms.md"):
            t = (self.src / f"reports/japan-disaster-alert{ext}").read_text(encoding="utf-8")
            (self.src / f"reports/{slug}{ext}").write_text(
                t.replace("/reports/japan-disaster-alert/", f"/reports/{slug}/").replace("2026-12-29", day), encoding="utf-8", newline="\n")
        shutil.copytree(self.root / "reports/japan-disaster-alert", self.root / f"reports/{slug}")

    def test_今の状態に問題が無い(self):
        self.assertEqual(self.problems(rebuild=False), [])

    def test_作り直し忘れを見つける(self):
        self.edit("top.src.html", "代表者", "代表")
        self.assertTrue(any("元と合わない" in b for b in self.problems(rebuild=False)))

    def test_わざと入れた間違いを見つける(self):
        for bad, why in [("C:\\Users\\x", "手元のパス"), ("someone@example.com", "メールアドレス"), ("x-support@tsujilab.ai", "メールアドレス"),
                         ("support@tsujilab.ai.example.com", "メールアドレス"), (".team/memo", "内部の名前"), ("これは概算です", "使わない言い方"),
                         ('<a href="/reports/none/">x</a>', "リンク切れ"), ('<img src="/none.png">', "リンク切れ"), ('<img src="img/none.jpg">', "リンク切れ"), ('<a href="#none">x</a>', "見出しが無い")]:
            with self.subTest(bad):
                before = (self.src / "top.src.html").read_text(encoding="utf-8")
                self.edit("top.src.html", "</body>", f"<p>{bad}</p></body>")
                self.assertTrue(any(why in b for b in self.problems()), bad)
                (self.src / "top.src.html").write_text(before, encoding="utf-8", newline="\n")

    def test_手で置いたページを見つける(self):
        (self.root / "memo").mkdir(); (self.root / "memo/index.html").write_text("x", encoding="utf-8")
        self.assertTrue(any("元が無いページ" in b for b in self.problems()))

    def test_ページが0件なら合格にしない(self):
        self.assertTrue(check.check(self.root, {}))

    def test_レポートはファイルを置くだけで全部の一覧に載る(self):
        self.add_report("new-one", "2099-01-05")
        self.assertEqual(self.problems(), [])
        for name in ("index.html", "llms.txt", "sitemap.xml"):
            self.assertIn("/reports/new-one/", (self.root / name).read_text(encoding="utf-8"), name)
        self.assertIn("<loc>https://tsujilab.ai/</loc><lastmod>2099-01-05<", (self.root / "sitemap.xml").read_text(encoding="utf-8"))

    def test_写したレポートのURLの直し忘れで止まる(self):
        self.add_report("new-one", "2099-01-05")
        for ext, old in ((".src.html", 'rel="canonical" href="https://tsujilab.ai/reports/new-one/'), (".src.html", 'og:image" content="https://tsujilab.ai/reports/new-one/'),
                         (".card.html", "/reports/new-one/"), (".llms.md", "/reports/new-one/")):
            with self.subTest(ext=ext, old=old):
                p = self.src / f"reports/new-one{ext}"; t = p.read_text(encoding="utf-8")
                self.edit(f"reports/new-one{ext}", old, old.replace("new-one", "mba-game-ai-codev"))
                with self.assertRaises(AssertionError): build.build(self.src)
                p.write_text(t, encoding="utf-8", newline="\n")

    def test_src直下のページも正しいURLになる(self):
        for ext in (".src.html", ".faq.json"):
            t = (self.src / f"reports/japan-disaster-alert{ext}").read_text(encoding="utf-8")
            (self.src / f"about{ext}").write_text(t.replace("/reports/japan-disaster-alert/", "/about/"), encoding="utf-8", newline="\n")
        shutil.copytree(self.root / "reports/japan-disaster-alert", self.root / "about")
        self.assertEqual(self.problems(), [])
        self.assertIn("<loc>https://tsujilab.ai/about/</loc>", (self.root / "sitemap.xml").read_text(encoding="utf-8"))

    def test_検索に載せないページは作るが一覧に載せない(self):
        files = build.build(self.src)
        self.assertIn("gogai/index.html", files)
        for name in ("sitemap.xml", "llms.txt"): self.assertNotIn("/gogai/", files[name], name)
        # 新聞の口調は見逃すが、公開してはいけない物は見つける
        self.assertEqual(self.problems(), [])
        self.edit("gogai.src.html", "</body>", "<p>someone@example.com</p></body>")
        self.assertTrue(any(b.startswith("gogai/index.html: 窓口ではないメール") for b in self.problems()))
        # noindex が外れたら、日付も FAQ も無いので止まる（気づかないまま検索に載せない）
        self.edit("gogai.src.html", '<meta name="robots" content="noindex">', "")
        with self.assertRaises(AssertionError): build.build(self.src)

    def test_添えファイルを忘れたら止まる(self):
        for ext in (".faq.json", ".card.html", ".llms.md"):
            with self.subTest(ext):
                p = self.src / f"reports/japan-disaster-alert{ext}"; t = p.read_text(encoding="utf-8"); p.unlink()
                with self.assertRaises(AssertionError): build.build(self.src)
                p.write_text(t, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    unittest.main()
