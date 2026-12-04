"""Validate every built equation with the vendored browser renderer (requires Node)."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess

from build import ROOT, OUT, markdown_renderer


class Equations(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.source, self.current, self.equations = source, None, []

    def handle_starttag(self, tag, attrs):
        if 'arithmatex' in dict(attrs).get('class', '').split():
            self.current = [tag, '']

    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data

    def handle_endtag(self, tag):
        if self.current is not None and tag == self.current[0]:
            self.equations.append({'source': self.source, 'textContent': self.current[1]})
            self.current = None


def main():
    corpus = []
    for page in (OUT / 'notes').rglob('index.html'):
        parser = Equations(str(page.relative_to(OUT)))
        parser.feed(page.read_text(encoding='utf-8'))
        corpus.extend(parser.equations)
    # Include standard forms beyond the equations present in current articles.
    sample = r'''
Inline $x_i^2$ and \(\sqrt{x}\).

$$\begin{pmatrix}a & b \\ c & d\end{pmatrix}$$

\[
\int_0^\infty e^{-x}\,dx = 1
\]

\begin{align}
a &= b+c \\
d &= e
\end{align}
'''
    parser = Equations('regression examples')
    parser.feed(markdown_renderer(ROOT / 'content/notes/example/index.md', Path('notes/example/index.html')).convert(sample))
    corpus.extend(parser.equations)
    assert len(corpus) >= 5, 'No protected math found; build the website first'
    vendor = ROOT / 'website/static/vendor/katex'
    for font in re.findall(r'url\(([^)]+)\)', (vendor / 'katex.min.css').read_text(encoding='utf-8')):
        assert (vendor / font.strip('\'"')).is_file(), f'Missing offline font: {font}'
    path = ROOT / 'build/math-corpus.json'
    path.write_text(json.dumps(corpus, ensure_ascii=False), encoding='utf-8')
    subprocess.run(['node', str(ROOT / 'website/check-math.cjs'), str(path)], check=True)


if __name__ == '__main__':
    main()
