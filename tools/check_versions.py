"""Check system changes before local commit or across a Pages push."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LOG = 'website/CHANGELOG.md'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8')


def system_file(path):
    return (path.startswith(('website/', 'tools/', 'deploy/', '.github/workflows/'))
            or path.endswith('.cmd')) and not path.endswith('.md')


def check(base):
    if not base.strip('0'):
        return
    paths = git('diff', '--name-only', '-z', '--no-renames', base).split('\0')
    paths += git('ls-files', '--others', '--exclude-standard', '-z').split('\0')
    if not any(map(system_file, paths)):
        return
    current = (ROOT / LOG).read_text(encoding='utf-8')
    old = git('show', f'{base}:{LOG}') if LOG in git('ls-tree', '--name-only', base, LOG).splitlines() else ''
    def entries(text):
        return {line.strip() for line in text.splitlines() if re.match(r'^- \S', line)}
    if not entries(current) - entries(old):
        raise SystemExit('系统代码发生变化，请在 website/CHANGELOG.md 对应版本下新增一条 “- 变化说明” 再发布。')


if __name__ == '__main__':
    check(sys.argv[1] if len(sys.argv) > 1 else 'HEAD')
