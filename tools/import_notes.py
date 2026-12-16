"""Import a self-contained Markdown folder into this notebook (Python 3.10+)."""
import argparse
import html
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import re
import sys
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'website'))
from media_links import MEDIA, urls

# Tokenize complete attributes so quoted '>', data-src and title text survive.
TAG = re.compile(r"""<!--.*?-->|<(?P<tag>[a-zA-Z][\w:-]*)(?=\s|/?>)(?:[^<>"']|"[^"]*"|'[^']*')*>""", re.S)
ATTR = re.compile(r"""(?:\s+)([\w:.-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""")


def rewrite(text, source, destination, mapping):
    """Rewrite Markdown destinations while leaving fenced/inline code unchanged."""
    def link(value, *, markdown=True):
        # Markdown backslash escapes apply before URL decoding.
        if markdown:
            value = re.sub(r'\\([!"#$%&\'()*+,\-./:;<=>?@\[\]^_`{|}~\\])', r'\1', value)
        parsed = urlsplit(value.replace('\\', '/'))
        if parsed.scheme or parsed.netloc:
            if parsed.scheme.lower() == 'file' or re.match(r'^[a-zA-Z]:', value):
                raise ValueError(f'{source}: 不支持本机绝对路径：{value}')
            return value
        if not parsed.path:
            return value
        if parsed.path.startswith('/'):
            raise ValueError(f'{source}: 请将绝对路径改为文件夹内相对路径：{value}')
        target = (source.parent / unquote(parsed.path)).resolve()
        if target not in mapping:
            raise ValueError(f'{source}: 资源缺失、为目录或位于导入文件夹外：{value}')
        relative = Path(os.path.relpath(mapping[target], destination.parent)).as_posix()
        return quote(relative, safe='/') + ('?' + parsed.query if parsed.query else '') + ('#' + parsed.fragment if parsed.fragment else '')

    # Keep indices stable so replacements cannot change the meaning of later matches.
    masked = list(text)
    offset, fence, in_tag = 0, None, False
    in_media = False
    for line in text.splitlines(keepends=True):
        opening = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        if fence:
            masked[offset:offset + len(line)] = ' ' * len(line)
            if re.match(r'^\s{0,3}' + re.escape(fence[0]) + '{' + str(len(fence)) + r',}\s*$', line):
                fence = None
        elif opening:
            fence = opening[1]
            masked[offset:offset + len(line)] = ' ' * len(line)
        elif (line.startswith('    ') or line.startswith('\t')) and not (in_tag or in_media):
            masked[offset:offset + len(line)] = ' ' * len(line)
        else:
            for marker in re.finditer(r'^\s*<(/?)(?:video|audio|picture)\b', line, re.I):
                in_media = not marker[1] and not re.search(r'</(?:video|audio|picture)>', line, re.I)
            in_tag = (in_tag or bool(re.search(r'<(?:video|audio|img|a|source|track)\s*[^>]*$', line, re.I))) and '>' not in line
        offset += len(line)
    view = ''.join(masked)
    for match in re.finditer(r'(`+)(?!`)([\s\S]*?)(?<!`)\1(?!`)', view):
        masked[match.start():match.end()] = ' ' * len(match[0])
    view = ''.join(masked)
    if re.search(r'!?(?<!\\)\[\[[^\n]+?\]\]', view):
        raise ValueError(f'{source}: 请先将 Wiki/Obsidian 双括号链接转换为标准 Markdown 链接')
    edits = []
    for tag in TAG.finditer(view):
        kind = (tag['tag'] or '').lower()
        if kind:
            for attr in ATTR.finditer(tag[0]):
                key = attr[1].lower()
                if key not in ('src', 'poster', 'href', 'srcset'):
                    continue
                group = attr.lastindex
                base = tag.start() + attr.start(group)
                for left, right in urls(key, attr[group]):
                    start, end = base + left, base + right
                    value = html.unescape(text[start:end]).strip()
                    parsed = urlsplit(value)
                    if parsed.scheme == 'file' or value.startswith('\\'):
                        raise ValueError(f'{source}: 不支持本机绝对路径：{value}')
                    if parsed.netloc or len(parsed.scheme) > 1:
                        continue
                    if not parsed.path:
                        continue
                    if key not in MEDIA.get(kind, ()):
                        raise ValueError(f'{source}: 暂不支持本地 <{kind}> 的 {key} 属性：{value}')
                    result = link(value, markdown=False)
                    edits.append((start, end, html.escape(result, quote=True)))
        # Avoid interpreting attribute text or HTML comments as Markdown links.
        if not kind or ATTR.search(tag[0]):
            masked[tag.start():tag.end()] = ' ' * len(tag[0])
    view = ''.join(masked)
    spans = []
    # Reference definitions, including optional titles on the same/next line.
    for match in re.finditer(r'^ {0,3}\[[^\]\n]+\]:[ \t]*(?:<([^>\n]*)>|([^\s]+))', view, re.M):
        group = 1 if match[1] is not None else 2
        spans.append((match.start(group), match.end(group)))
    # Inline destinations: handle balanced parentheses and angle-bracket paths.
    for match in re.finditer(r'(?<!\\)\]\([ \t\n]*', view):
        start = match.end()
        if start >= len(view):
            continue
        if view[start] == '<':
            end = view.find('>', start + 1)
            if end < 0:
                continue
            spans.append((start + 1, end))
        else:
            end, depth = start, 0
            while end < len(view):
                char = view[end]
                if char == '\\' and end + 1 < len(view):
                    end += 2
                    continue
                if char == '(':
                    depth += 1
                elif char == ')':
                    if depth == 0:
                        break
                    depth -= 1
                elif char.isspace() and depth == 0:
                    break
                end += 1
            spans.append((start, end))
    edits.extend((start, end, link(text[start:end])) for start, end in set(spans))
    for start, end, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement + text[end:]
    return text


def plan(source, root, category, name, keywords=()):
    """One main article per bundle. Copy resources without breaking their layout."""
    import json
    source, root = source.resolve(), root.resolve()
    content = root / 'content'
    if not source.exists():
        raise ValueError('导入源不存在')
    folder = source if source.is_dir() else source.parent
    if folder.is_relative_to(content) or content.is_relative_to(folder):
        raise ValueError('导入源不能包含 content，也不能位于 content 内')
    def safe(part):
        return bool(part) and part not in ('.', '..') and not re.search(r'[<>:"/\\|?*\x00-\x1f]', part) and not part.endswith((' ', '.')) and part.split('.')[0].upper() not in {'CON', 'PRN', 'AUX', 'NUL', *('COM'+str(i) for i in range(1,10)), *('LPT'+str(i) for i in range(1,10))}
    category_path = Path(category)
    if not safe(name) or category_path.is_absolute() or not category_path.parts or not all(safe(x) for x in category_path.parts):
        raise ValueError('笔记名/分类必须为合法相对目录，不能包含 .. 或系统保留名称')
    files = []
    if folder.is_symlink() or (hasattr(folder, 'is_junction') and folder.is_junction()):
        raise ValueError('不支持符号链接/目录联接')
    for current, dirs, names in os.walk(folder, followlinks=False):
        for entry in [Path(current) / n for n in dirs + names]:
            if entry.is_symlink() or (hasattr(entry, 'is_junction') and entry.is_junction()):
                raise ValueError(f'不支持符号链接/目录联接：{entry}')
        dirs[:] = [d for d in dirs if d not in ('.git', '.venv', '__pycache__')]
        files.extend(Path(current) / n for n in names if n not in ('.gitkeep', '.DS_Store', 'Thumbs.db'))
    files.sort()
    if source.is_file():
        if source.suffix.lower() != '.md':
            raise ValueError('主文章必须为 Markdown (.md)')
        main = source
        # Flat todo may contain other pending notes: do not import their text.
        files = [p for p in files if p.suffix.lower() != '.md' or p == main]
    elif (folder / 'index.md').is_file():
        main = folder / 'index.md'
    else:
        candidates = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == '.md']
        if len(candidates) != 1:
            raise ValueError('每次导入一篇笔记：文件夹根目录需有 index.md 或唯一的 .md；也可直接指定 .md 文件')
        main = candidates[0]
    bundle = (content / 'notes' / category_path / name).resolve()
    if not bundle.is_relative_to(content.resolve()):
        raise ValueError('目标越界')
    if any((p / 'index.md').is_file() for p in bundle.parents if p.is_relative_to(content)):
        raise ValueError('目标分类位于已有笔记文件夹中，请选择分类目录')
    if (folder / 'index.html').exists():
        raise ValueError('index.html 与生成页面冲突，请先重命名资源')
    mapping = {p.resolve(): bundle / p.relative_to(folder) for p in files}
    mapping[main.resolve()] = bundle / 'index.md'
    # A secondary root index.md must never overwrite the main article.
    if len({str(p).casefold() for p in mapping.values()}) != len(mapping):
        raise ValueError('文件名归一化后目标冲突')
    result = []
    for path in files:
        target = mapping[path.resolve()]
        if path.suffix.lower() == '.md':
            text = rewrite(path.read_text(encoding='utf-8-sig'), path, target, mapping)
            if path == main:
                match = re.match(r'<!-- note\s+(\{.*?\})\s*-->\s*', text, re.S)
                meta = json.loads(match[1]) if match else {}
                # Reuse the original date when importing the same source again.
                if target.is_file() and 'published' not in meta:
                    old = re.match(r'<!-- note\s+(\{.*?\})\s*-->', target.read_text(encoding='utf-8-sig'), re.S)
                    if old and 'published' in (existing := json.loads(old[1])):
                        meta = {'published': existing['published'], **meta}
                if not target.exists():
                    meta.setdefault('published', datetime.now(timezone(timedelta(hours=8))).strftime('%Y-%m-%dT%H:%M:%S'))
                previous = meta.get('keywords', [])
                if not isinstance(previous, list):
                    raise ValueError('元数据 keywords 必须为数组')
                if keywords:
                    meta['keywords'] = list(dict.fromkeys(previous + list(keywords)))
                if meta:
                    text = '<!-- note ' + json.dumps(meta, ensure_ascii=False) + ' -->\n\n' + (text[match.end():] if match else text)
            data = text.encode('utf-8')
        else:
            data = path.read_bytes()
        if target.exists() and (not target.is_file() or target.read_bytes() != data):
            raise ValueError(f'目标已存在且内容不同，未写入任何文件：{target}')
        result.append((target, data, target.exists()))
    return result


def apply_plan(result):
    created = []
    try:
        for target, data, exists in result:
            if exists:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                created.append(target)
                stream.write(data)
    except Exception:
        for target in reversed(created):
            target.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description='导入单篇 Markdown 及全部资源到独立文件夹；默认预览，--apply 才复制。')
    parser.add_argument('source', type=Path, help='主 .md 文件或包含一篇笔记的文件夹')
    parser.add_argument('--category', default='imported', help='notes 下的分类，可用 electronics/fpga')
    parser.add_argument('--name', help='笔记目录名，默认源文件夹名或 Markdown 文件名')
    parser.add_argument('--apply', action='store_true', help='实际复制并写入')
    args = parser.parse_args()
    try:
        name = args.name or (args.source.stem if args.source.is_file() else args.source.resolve().name)
        result = plan(args.source, ROOT, args.category, name)
        for target, data, exists in result:
            print(f'{"跳过相同" if exists else "新增"}  {target.relative_to(ROOT)}  ({len(data)} bytes)')
        if args.apply:
            apply_plan(result)
        print(f'{"导入完成" if args.apply else "预览完成（添加 --apply 执行）"}：{len(result)} 个文件。')
    except (ValueError, OSError, UnicodeError) as exc:
        print(f'导入失败：{exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
