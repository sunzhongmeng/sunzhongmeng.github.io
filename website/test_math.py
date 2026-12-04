"""Regression checks for the exact Markdown configuration used by the builder."""
from html.parser import HTMLParser
from pathlib import Path
import unittest

from build import ROOT, markdown_renderer


class MathParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.formulas = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if 'arithmatex' in dict(attrs).get('class', '').split():
            self.current = [tag, '']

    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data

    def handle_endtag(self, tag):
        if self.current is not None and tag == self.current[0]:
            self.formulas.append(tuple(self.current))
            self.current = None


class MathTests(unittest.TestCase):
    def render(self, text):
        html = markdown_renderer(ROOT / 'content/notes/example/index.md', Path('notes/example/index.html')).convert(text)
        parser = MathParser()
        parser.feed(html)
        return html, parser.formulas

    def test_original_equation_retains_backslashes_and_spacing(self):
        tex = r'X_L = 2\pi f L \qquad \left[\Omega,\ f\ \text{in Hz},\ L\ \text{in H}\right]'
        _, formulas = self.render('$$\n' + tex + '\n$$')
        self.assertEqual(formulas, [('div', '\\[\n' + tex + '\n\\]')])

    def test_standard_delimiters_environments_and_tables(self):
        _, formulas = self.render(r'''
$X_L$ 与 \(x_i^2\)

$$E=mc^2$$

\[
\frac{a_1}{b^2} < 1
\]

\begin{align}
a &= b + c \\
d &= e
\end{align}

| quantity | equation |
| --- | --- |
| inductance | $L = \frac{X_L}{2\pi f}$ |
''')
        self.assertEqual(len(formulas), 6)
        self.assertEqual([tag for tag, _ in formulas], ['span', 'span', 'div', 'div', 'div', 'span'])
        self.assertIn(r'\frac{a_1}{b^2} < 1', formulas[3][1])
        self.assertIn(r'\\', formulas[4][1])

    def test_code_escaped_dollars_and_currency_are_not_math(self):
        html, formulas = self.render(r'''
`$x_i$` and `\(code\)`

```latex
$$a_b$$
\[ c_d \]
```

    $indented_code$

Price \$5; I have $2.00 and Bob has $10.00.
''')
        self.assertEqual(formulas, [])
        self.assertIn('<code>$x_i$</code>', html)
        self.assertIn('$$a_b$$', html)
        self.assertIn('$5', html)


if __name__ == '__main__':
    unittest.main()
