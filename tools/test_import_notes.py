"""Run with: python -m unittest discover -s tools -p test_import_notes.py"""
from pathlib import Path
import tempfile
import unittest

from import_notes import plan, apply_plan
from migrate_notes import keywords_from, choose_category, find_source
from restructure_notes import layout_plan


class ImportTests(unittest.TestCase):
    def setUp(self):
        scratch = Path(__file__).resolve().parents[1] / 'build' / 'import-tests'
        scratch.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = self.base / 'incoming'
        self.root = self.base / 'repo'
        self.source.mkdir()
        (self.source / 'assets').mkdir()
        (self.source / 'assets/图 (1).png').write_bytes(b'image')
        (self.source / 'assets/图(1).png').write_bytes(b'image2')
        (self.source / 'assets/main.py').write_text('print(1)', encoding='utf-8')
        (self.source / 'assets/manual.pdf').write_bytes(b'pdf')
        (self.source / 'other.md').write_text('# Other', encoding='utf-8')

    def note(self, text):
        (self.source / 'index.md').write_text(text, encoding='utf-8')

    def test_bundle_links_code_and_idempotence(self):
        original = '''# 导入
![图](assets/图%20%281%29.png "title")
[other](other.md#标题)
[code](assets/main.py?download=1#L1)
[manual][pdf]
[pdf]: assets/manual.pdf "说明"
![balanced](assets/图(1).png)
`![example](absent.png)`
```md
![example](absent.png)
```
'''
        self.note(original)
        result = plan(self.source, self.root, 'electronics/fpga', 'batch')
        rewritten = next(data.decode() for target, data, _ in result if target.name == 'index.md')
        self.assertIn('assets/', rewritten)
        self.assertIn('assets/main.py?download=1#L1', rewritten)
        self.assertIn('assets/manual.pdf', rewritten)
        self.assertIn('(other.md#标题)', rewritten)
        self.assertIn('`![example](absent.png)`', rewritten)
        for target, data, _ in result:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        self.assertTrue(all(exists for _, _, exists in plan(self.source, self.root, 'electronics/fpga', 'batch')))
        self.assertEqual((self.source / 'index.md').read_text(encoding='utf-8'), original)
        # Exercise the site's actual Markdown URL validator with imported files.
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'website'))
        import build
        import markdown
        from unittest.mock import patch
        with patch.object(build, 'ROOT', self.root):
            for target, _, _ in result:
                if target.suffix == '.md':
                    md = markdown.Markdown(extensions=['extra', build.LinkExtension()])
                    md.source = target
                    md.page = target.relative_to(self.root / 'content').with_suffix('.html')
                    self.assertTrue(md.convert(target.read_text(encoding='utf-8')))

    def test_missing_external_and_collision_fail_before_writes(self):
        for link in ('missing.png', '../outside.pdf', '/absolute.png', 'file:///C:/a.png'):
            self.note(f'[bad]({link})')
            with self.assertRaises(ValueError):
                plan(self.source, self.root, 'imported', 'batch')
            self.assertFalse(self.root.exists())
        self.note('# OK')
        result = plan(self.source, self.root, 'imported', 'batch')
        target = result[0][0]
        target.parent.mkdir(parents=True)
        target.write_bytes(b'different')
        with self.assertRaises(ValueError):
            plan(self.source, self.root, 'imported', 'batch')
        self.assertEqual(target.read_bytes(), b'different')

    def test_unsupported_syntax_and_external_links(self):
        for text in ('![[图.png]]', '<iframe src="assets/manual.pdf"></iframe>'):
            self.note(text)
            with self.assertRaises(ValueError):
                plan(self.source, self.root, 'imported', 'batch')
        self.note('[web](https://example.com/a?q=1#b)\n[anchor](#标题)')
        self.assertTrue(plan(self.source, self.root, 'imported', 'batch'))

    def test_html_media(self):
        (self.source / 'assets/demo.mp4').write_bytes(b'video')
        self.note("""<video controls preload="none" width="640"
    poster="assets/图 (1).png" src='assets/demo.mp4?t=5&amp;k=1#t=3'></video>
<audio controls><source src=assets/demo.mp4></audio>
<img alt="a > b" data-src="ignore.png" srcset="assets/图(1).png 1x, https://example.org/b.png 2x">
<a href="assets/manual.pdf">PDF</a>
""")
        result = plan(self.source, self.root, 'test', 'media')
        article = next(data.decode() for p, data, _ in result if p.name == 'index.md')
        self.assertIn('poster="assets/%E5%9B%BE%20%281%29.png"', article)
        self.assertIn("src='assets/demo.mp4?t=5&amp;k=1#t=3'", article)
        self.assertIn('srcset="assets/%E5%9B%BE%281%29.png 1x, https://example.org/b.png 2x"', article)
        self.assertIn('controls preload="none" width="640"', article)
        self.assertIn('data-src="ignore.png"', article)
        for tag in ('<video poster="missing.jpg">', '<source src="../outside.mp4">',
                    '<video controls>\n    <source src="missing.mp4">\n</video>',
                    '<img srcset="https://example.org/a 1x, missing.jpg 2x">',
                    '<audio src="file:///C:/audio.wav">'):
            self.note(tag)
            with self.assertRaises(ValueError):
                plan(self.source, self.root, 'test', 'media')

        example = """<video src="missing.mp4"></video>"""
        self.note(f'~~~html\n{example}\n~~~\n\n`{example}`\n\n<!-- {example} -->')
        plan(self.source, self.root, 'test', 'examples')

    def test_todo_selection_category_and_metadata(self):
        self.note('# Main')
        words = keywords_from('射频，电感 射频')
        self.assertEqual(words, ['射频', '电感'])
        self.assertEqual(choose_category(words, {'electronics/rf': ['射频', '电感']}), 'electronics/rf')
        self.assertEqual(choose_category(['新分类'], {}), '新分类')
        self.assertEqual(find_source(self.base, 'incoming'), self.source)
        with self.assertRaises(ValueError):
            find_source(self.base, '../incoming')
        result = plan(self.source, self.root, 'electronics/rf', '中文笔记', words)
        apply_plan(result)
        article = self.root / 'content/notes/electronics/rf/中文笔记/index.md'
        self.assertIn('"keywords": ["射频", "电感"]', article.read_text(encoding='utf-8'))
        self.assertEqual((article.parent / 'assets/main.py').read_bytes(), (self.source / 'assets/main.py').read_bytes())
        self.assertTrue(all(exists for _, _, exists in plan(self.source, self.root, 'electronics/rf', '中文笔记', words)))

    def test_single_file_rename_and_invalid_targets(self):
        main = self.source / 'article.md'
        main.write_text('# Hello\n[self](article.md#hello)', encoding='utf-8')
        result = plan(main, self.root, 'test', 'one')
        self.assertEqual(sum(p.suffix == '.md' for p, _, _ in result), 1)
        text = next(data.decode() for p, data, _ in result if p.name == 'index.md')
        self.assertIn('(index.md#hello)', text)
        for category, name in [('../escape', 'one'), ('test', 'CON'), ('test', '../escape')]:
            with self.assertRaises(ValueError):
                plan(main, self.root, category, name)
        (self.source / 'index.html').write_text('resource', encoding='utf-8')
        with self.assertRaises(ValueError):
            plan(main, self.root, 'test', 'one')

    def test_write_failure_rolls_back_new_files(self):
        from unittest.mock import patch
        self.note('# Main')
        result = plan(self.source, self.root, 'test', 'one')
        real_open = Path.open
        count = 0
        def fail_second(path, *args, **kwargs):
            nonlocal count
            if args and args[0] == 'xb':
                count += 1
                if count == 2:
                    raise OSError('simulated write failure')
            return real_open(path, *args, **kwargs)
        with patch.object(Path, 'open', fail_second), self.assertRaises(OSError):
            apply_plan(result)
        self.assertFalse(any(p.exists() for p, _, _ in result))

    def test_legacy_shared_resources_and_article_cross_links(self):
        content = self.root / 'content'
        (content / 'notes/topic').mkdir(parents=True)
        (content / 'images/shared').mkdir(parents=True)
        image = content / 'images/shared/photo.png'
        image.write_bytes(b'original bytes')
        for name in ('a', 'b'):
            (content / f'notes/topic/{name}.md').write_text(
                '# Note\n![image](../../images/shared/photo.png)\n[other](b.md)', encoding='utf-8')
        originals, writes, notes = layout_plan(self.root)
        for name in ('a', 'b'):
            bundle = content / f'notes/topic/{name}'
            self.assertEqual(writes[bundle / 'images/photo.png'], b'original bytes')
            self.assertIn('images/photo.png', writes[bundle / 'index.md'].decode())
        self.assertIn('../b/index.md', writes[content / 'notes/topic/a/index.md'].decode())
        self.assertEqual(len(notes), 2)
        self.assertTrue(all(p.exists() for p in originals))

    def test_site_bundle_discovery_and_resource_copy(self):
        import sys
        import shutil
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'website'))
        import build
        from unittest.mock import patch
        self.note('# Main\n[doc](assets/index.md)\n[HTML](assets/example.html)')
        (self.source / 'assets/index.md').write_text('# Resource document', encoding='utf-8')
        (self.source / 'assets/example.html').write_text('<p>raw resource</p>', encoding='utf-8')
        apply_plan(plan(self.source, self.root, 'topic/subtopic', 'one'))
        shutil.copytree(Path(__file__).resolve().parents[1] / 'website', self.root / 'website', ignore=shutil.ignore_patterns('__pycache__'))
        out = self.root / 'build/site'
        with patch.object(build, 'ROOT', self.root), patch.object(build, 'OUT', out):
            records = build.build()
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]['category'], 'topic/subtopic')
            article = out / 'notes/topic/subtopic/one/index.html'
            self.assertIn('assets/index.md', article.read_text(encoding='utf-8'))
            self.assertTrue((article.parent / 'assets/index.md').exists())
            self.assertTrue((out / 'source/notes/topic/subtopic/one/assets/manual.pdf').exists())


if __name__ == '__main__':
    unittest.main()
