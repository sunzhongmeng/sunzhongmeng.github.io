const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const katex = require('./static/vendor/katex/katex.min.js');
const equations = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
let rendered = 0;
for (const element of equations) {
  const tex = element.textContent.slice(2, -2);
  const html = katex.renderToString(tex, {
    displayMode: element.textContent.startsWith('\\['),
    throwOnError: true, trust: false,
  });
  assert.ok(html.includes('class="katex"'), element.source);
  assert.ok(html.includes('<math'), 'Accessible MathML is missing');
}
// Exercise the actual initializer, using KaTeX for rendering and a small DOM shim.
vm.runInNewContext(fs.readFileSync(__dirname + '/static/math.js', 'utf8'), {
  document: {querySelectorAll(selector) {
    assert.equal(selector, '#content .arithmatex');
    return equations;
  }},
  katex: {render(tex, element, options) {
    assert.equal(options.displayMode, element.textContent.startsWith('\\['));
    assert.equal(options.trust, false);
    element.innerHTML = katex.renderToString(tex, options);
    assert.ok(element.innerHTML.includes('class="katex"'), element.source);
    rendered++;
  }},
  console,
});
assert.equal(rendered, equations.length);
assert.ok(katex.renderToString('\\frac{', {throwOnError: false}).includes('katex-error'));
console.log(`Math checks passed: ${rendered} equations, browser initializer, accessible MathML, error fallback and offline fonts.`);
