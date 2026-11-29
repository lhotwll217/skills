#!/usr/bin/env python3
"""Install Owner Operator skills from published main, never from the authoring tree."""
import os
import re
import subprocess
import tempfile
from pathlib import Path

REMOTE = 'https://github.com/lhotwll217/skills.git'
ROOT = Path(__file__).resolve().parents[1]
home = Path(os.environ.get('OO_HOME', Path.home() / '.owner-operator')).resolve()
store = home / 'skill-releases'
workspace = home / 'workspace/skills'
store.mkdir(parents=True, exist_ok=True)
workspace.mkdir(parents=True, exist_ok=True)

with tempfile.TemporaryDirectory(dir=store) as tmp:
    tmp = Path(tmp)
    repo = tmp / 'repo'
    subprocess.run(['git', 'clone', '-q', '--depth=1', '--branch=main', REMOTE, repo], check=True)
    commit = subprocess.check_output(['git', '-C', repo, 'rev-parse', 'HEAD'], text=True).strip()
    release = store / commit
    current = store / 'current'
    links = {}
    for pattern in ('lotwell/skills/*', 'pstack/skills/*', 'mattpocock-skills/skills/engineering/*', 'mattpocock-skills/skills/productivity/*'):
        for doc in (repo / 'plugins').glob(pattern + '/SKILL.md'):
            name = re.search(r'^name: *([\w-]+) *$', doc.read_text(), re.M)[1]
            if name in ('pocock-writing-for-agents', 'pocock-handoff'):
                continue
            dest = workspace / name
            rel = doc.parent.relative_to(repo / 'plugins')
            if dest in links or ((dest.exists() or dest.is_symlink()) and not (dest.is_symlink() and (dest.resolve() == ROOT / 'plugins' / rel or Path(os.readlink(dest)) == current / rel))):
                raise SystemExit(f'Refusing to replace unrelated skill: {dest}')
            links[dest] = current / rel
    if not release.exists():
        tree = repo / 'plugins'
        for path in tree.rglob('*'):
            if not path.is_symlink():
                path.chmod(path.stat().st_mode & ~0o222)
        tree.rename(release)
        release.chmod(release.stat().st_mode & ~0o222)
    def point(link, target):
        staged = tmp / 'link'
        staged.symlink_to(target)
        staged.replace(link)
    point(current, release)
    for dest, target in links.items():
        point(dest, target)
    for dest in workspace.iterdir():
        if dest.is_symlink() and Path(os.readlink(dest)).is_relative_to(current) and dest not in links:
            dest.unlink()
    print(f'Installed {len(links)} skills from main at {commit}')
