"""One-time migration of the legacy split-resource layout; preview by default."""
import argparse
from datetime import datetime
from pathlib import Path
import sys
import zipfile

from import_notes import ROOT, rewrite, apply_plan

LEGACY_IDS = {'Altium_24_3D_Model_Alignment_TE1410142-1': 'altium-te1410142'}


def layout_plan(root):
    content = (root / 'content').resolve()
    files = sorted(p.resolve() for p in content.rglob('*') if p.is_file())
    notes = [p for p in files if p.is_relative_to(content / 'notes') and p.suffix.lower() == '.md']
    if any(p.name == 'index.md' for p in notes):
        raise ValueError('检测到新布局 index.md，无需再次迁移；请使用 import_notes.py 新增笔记')
    destinations = {p: (p.parent if p.parent.name == p.stem else p.with_suffix('')) / 'index.md' for p in notes}
    if len({str(p).casefold() for p in destinations.values()}) != len(destinations):
        raise ValueError('多个旧文章将迁移到同一个笔记文件夹，请先调整名称')
    writes, used = {}, set(notes)
    for note in notes:
        class References(dict):
            def __getitem__(self, key):
                refs.add(key)
                return super().__getitem__(key)
        refs = set()
        rewrite(note.read_text(encoding='utf-8-sig'), note, note, References({p: p for p in files}))
        bundle = destinations[note].parent
        mapping = dict(destinations)
        resources = set(p for p in refs if p not in notes)
        # Include unlinked companions, not just links present in the article.
        if note.parent.name == note.stem:
            resources.update(p for p in files if p not in notes and p.is_relative_to(note.parent))
        for kind in ('images', 'attachments', 'code'):
            legacy = content / kind / LEGACY_IDS.get(note.stem, note.stem)
            resources.update(p for p in files if p.is_relative_to(legacy))
        for resource in resources:
            rel = resource.relative_to(content)
            if rel.parts[0] in ('images', 'attachments', 'code'):
                # Preserve all neighboring files and relative program dependencies.
                group = content / rel.parts[0] / rel.parts[1]
                neighbors = [p for p in files if p.is_relative_to(group)]
                for p in neighbors:
                    mapping[p] = bundle / rel.parts[0] / p.relative_to(group)
            elif resource.is_relative_to(note.parent) and note.parent.name == note.stem:
                mapping[resource] = bundle / resource.relative_to(note.parent)
            else:
                mapping[resource] = bundle / 'attachments' / resource.relative_to(content)
        for source, target in mapping.items():
            if source in notes:
                continue
            data = source.read_bytes()
            if target in writes and writes[target] != data:
                raise ValueError(f'资源冲突：{target}')
            writes[target] = data
            used.add(source)
        text = rewrite(note.read_text(encoding='utf-8-sig'), note, destinations[note], mapping)
        writes[destinations[note]] = text.encode('utf-8')
    orphaned = set(files) - used
    if orphaned:
        raise ValueError('有无法确定归属的资源，未迁移：' + ', '.join(str(p) for p in orphaned))
    for target, data in writes.items():
        if not target.resolve().is_relative_to(content):
            raise ValueError(f'目标越界：{target}')
        if target.exists() and target.read_bytes() != data:
            raise ValueError(f'目标冲突：{target}')
    return files, writes, destinations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    files, writes, notes = layout_plan(ROOT)
    for source, target in notes.items():
        print(f'{source.relative_to(ROOT)} -> {target.relative_to(ROOT)}')
    if not args.apply:
        print('预览完成；添加 --apply 执行，迁移前自动备份。')
        return
    backup = ROOT / 'build' / 'backups' / f'layout-{datetime.now():%Y%m%d-%H%M%S-%f}.zip'
    backup.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(backup, 'x', zipfile.ZIP_DEFLATED) as archive:
        for p in files:
            archive.write(p, p.relative_to(ROOT))
    apply_plan([(p, data, p.exists()) for p, data in writes.items()])
    # Verify every byte before removing legacy files. The archive retains originals.
    assert all(p.read_bytes() == data for p, data in writes.items())
    content = (ROOT / 'content').resolve()
    for p in files:
        if p not in writes and p.resolve().is_relative_to(content):
            p.unlink()
    for folder in sorted(content.rglob('*'), key=lambda p: len(p.parts), reverse=True):
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
    print(f'已迁移 {len(notes)} 篇笔记；原始文件备份：{backup}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        print(f'迁移失败：{exc}', file=sys.stderr)
        sys.exit(1)
