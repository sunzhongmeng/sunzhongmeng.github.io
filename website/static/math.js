// Arithmatex protects TeX before Markdown processing; render only its wrappers.
// All scripts and fonts are local, including when opening pages via file://.
(() => {
  for (const element of document.querySelectorAll('#content .arithmatex')) {
    const source = element.textContent;
    const displayMode = source.startsWith('\\[') && source.endsWith('\\]');
    const inline = source.startsWith('\\(') && source.endsWith('\\)');
    if (!displayMode && !inline) continue;
    const tex = source.slice(2, -2);
    try {
      katex.render(tex, element, {
        displayMode,
        throwOnError: false,
        trust: false,
        strict: 'warn',
        output: 'htmlAndMathml',
      });
    } catch (error) {
      // Keep the original equation readable if an unexpected error occurs.
      element.textContent = source;
      element.title = '公式渲染失败：' + error.message;
      console.error('公式渲染失败', error);
    }
  }
})();
