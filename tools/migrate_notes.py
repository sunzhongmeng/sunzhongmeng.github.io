"""Interactive todo -> self-contained article migration."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from import_notes import ROOT, plan, apply_plan


def keywords_from(text):
    words = list(dict.fromkeys(w for w in re.split(r'[,，;；\s]+', text.strip()) if w))
    if not words:
        raise ValueError('请至少输入一个分类关键词')
    return words


def choose_category(words, rules):
    # Highest number of exact keyword matches wins; ties follow config order.
    scores = [(sum(w.casefold() in {a.casefold() for a in aliases} for w in words), category)
              for category, aliases in rules.items()]
    best = max(scores, key=lambda item: item[0], default=(0, ''))
    return best[1] if best[0] else words[0]


def find_source(todo, name):
    if not name or Path(name).name != name or name in ('.', '..'):
        raise ValueError('请输入 todo 中的笔记名称，不要输入路径')
    candidates = [p for p in todo.iterdir() if p.name == name or (p.is_file() and p.suffix.lower() == '.md' and p.stem == name)]
    if len(candidates) != 1:
        raise ValueError(f'todo 中未找到唯一的“{name}”；请将每篇笔记放在独立文件夹或直接放置同名 .md')
    return candidates[0]


def main():
    parser = argparse.ArgumentParser(description='输入笔记名称、分类关键词，从 todo 一键导入并构建检查。')
    parser.add_argument('--name', help='todo 下的文件夹名或 Markdown 文件名（可省略 .md）')
    parser.add_argument('--keywords', help='用逗号或空格分隔，例如 射频,电感')
    parser.add_argument('--category', help='直接指定分类目录，覆盖关键词匹配结果')
    parser.add_argument('--dry-run', action='store_true', help='仅预览，不复制或构建')
    args = parser.parse_args()
    todo = ROOT / 'todo'
    todo.mkdir(exist_ok=True)
    if not args.name:
        print('待整理笔记：')
        for p in sorted(todo.iterdir()):
            if p.is_dir() or p.suffix.lower() == '.md':
                print('  ' + p.name)
    name = args.name or input('笔记名称：').strip()
    words = keywords_from(args.keywords or input('分类关键词（逗号或空格分隔）：'))
    source = find_source(todo, name)
    rules = json.loads((ROOT / 'tools/import_categories.json').read_text(encoding='utf-8'))
    category = args.category or choose_category(words, rules)
    note_id = source.stem if source.is_file() else source.name
    result = plan(source, ROOT, category, note_id, words)
    print(f'分类：{category}；关键词：{", ".join(words)}')
    for target, _, exists in result:
        print(f'{"跳过相同" if exists else "新增"}  {target.relative_to(ROOT)}')
    if args.dry_run:
        print('仅预览，未写入文件。')
        return
    apply_plan(result)
    print('已导入；todo 原稿保留。正在构建并检查……', flush=True)
    subprocess.run([sys.executable, str(ROOT / 'website/check.py')], cwd=ROOT, check=True)
    print(f'完成：{ROOT / "content/notes" / category / note_id / "index.md"}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, UnicodeError, subprocess.CalledProcessError) as exc:
        print(f'操作失败：{exc}', file=sys.stderr)
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print('\n已取消。')
        sys.exit(1)
