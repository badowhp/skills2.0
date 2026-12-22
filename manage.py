#!/usr/bin/env python3
"""Link personal rules and skills into client defaults. Reversible. No dependencies."""
import argparse
import os
import re
import sys
from pathlib import Path

IMPORT = '@AGENTS.md'
BLOCK = f'<!-- skills2.0 -->\n{IMPORT}\n'
# Keep the separator we added distinguishable from a user's final newline.
JOINED_BLOCK = f'\n<!-- skills2.0 joined -->\n{IMPORT}\n'
FRONTMARK = '---'
NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def env_path(value, default, home):
    path = Path(value or default).expanduser()
    return (path if path.is_absolute() else home / path).resolve()


def targets(repo, home, env):
    codex = env_path(env.get('CODEX_HOME'), home / '.codex', home)
    claude = env_path(env.get('CLAUDE_CONFIG_DIR'), home / '.claude', home)
    opencode = env_path(env.get('XDG_CONFIG_HOME'), home / '.config', home) / 'opencode'
    global_rules = repo / 'GLOBAL.md'
    links = [(codex / 'AGENTS.md', global_rules),
             (claude / 'AGENTS.md', global_rules),
             (opencode / 'AGENTS.md', global_rules)]
    roots = [(home / '.agents/skills').resolve(), (claude / 'skills').resolve()]
    skills = []
    for skill in sorted((repo / 'skills').glob('*/SKILL.md')):
        source = skill.parent
        info = load_skill(source)
        skills.append((source, info))
        for root in roots:
            links.append((root / source.name, source))
    return links, claude / 'CLAUDE.md', skills


def load_skill(skill_dir):
    """Read SKILL.md frontmatter; return {name, description} or raise."""
    skill_file = skill_dir / 'SKILL.md'
    text = skill_file.read_text(encoding='utf-8')
    info = {'name': '', 'description': '', 'single_line': True}
    lines = text.splitlines()
    if not lines or lines[0].strip() != FRONTMARK:
        return info
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == FRONTMARK:
            end = index
            break
    if end is None:
        return info
    last = ''
    for line in lines[1:end]:
        entry = line.strip()
        if not entry or entry.startswith('#'):
            continue
        if line[:1].isspace() or ':' not in line:
            if last == 'description':
                info['single_line'] = False
            continue
        key, _, value = line.partition(':')
        key = key.strip().lower()
        last = key
        raw = value.strip()
        marker = raw[:1]
        if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in '"\'':
            raw = raw[1:-1]
        if key == 'name':
            info['name'] = raw
        elif key == 'description':
            info['description'] = raw
            if marker in ('|', '>'):
                info['single_line'] = False
    return info


def validate_skills(skills):
    """Enforce the SKILL.md contract: name matches folder, description present."""
    problems = []
    for source, info in skills:
        name = info['name']
        if not NAME.fullmatch(name) or len(name) > 64:
            problems.append(f'{source.name}: invalid frontmatter name "{name}"')
        elif name != source.name:
            problems.append(f'{source.name}: frontmatter name "{name}" does not match folder "{source.name}"')
        if not 1 <= len(info['description']) <= 1024:
            problems.append(f'{source.name}: description must be 1-1024 characters')
        if not info['single_line']:
            problems.append(f'{source.name}: description must be a single line')
    return problems


def active(dest, source):
    return dest.is_symlink() and dest.resolve() == source.resolve()


def read_guide(path):
    """Validate the Claude import file before changing any links."""
    if path.is_symlink():
        raise ValueError(f'Refusing symlinked {path}. Expected a regular file.')
    if not path.exists():
        return ''
    if not path.is_file():
        raise ValueError(f'Expected a regular file at {path}')
    with path.open(encoding='utf-8', newline='') as file:
        return file.read()


def apply(repo, home, env, dry_run=False):
    links, claude_md, skills = targets(repo, home, env)
    problems = validate_skills(skills)
    if problems:
        print('skills2.0: invalid SKILL.md frontmatter:', file=sys.stderr)
        for problem in problems:
            print(f'  {problem}', file=sys.stderr)
        return 1
    guide = read_guide(claude_md)
    for dest, source in links:
        if not active(dest, source) and (dest.exists() or dest.is_symlink()):
            raise ValueError(f'Occupied: {dest}. Move it aside first.')
        for parent in dest.parents:
            if parent.is_dir():
                break
            if parent.exists() or parent.is_symlink():
                raise ValueError(f'Occupied: {parent}. Expected a directory.')
    for dest, source in links:
        if active(dest, source):
            continue
        print(f'Link {dest} -> {source}')
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.symlink_to(source)
    if IMPORT not in guide.splitlines():
        print(f'Append {IMPORT} to {claude_md}')
        if not dry_run:
            with claude_md.open('a', encoding='utf-8', newline='') as file:
                file.write(JOINED_BLOCK if guide and not guide.endswith(('\r', '\n')) else BLOCK)
    return 0


def remove(repo, home, env, dry_run=False):
    links, claude_md, _ = targets(repo, home, env)
    guide = read_guide(claude_md)
    owned = active(claude_md.parent / 'AGENTS.md', repo / 'GLOBAL.md')
    for dest, source in links:
        if active(dest, source):
            print(f'Unlink {dest}')
            if not dry_run:
                dest.unlink()
    remaining = guide.replace(BLOCK, '', 1)
    if JOINED_BLOCK in guide:
        separator = '' if guide.endswith(JOINED_BLOCK) else '\n'
        remaining = guide.replace(JOINED_BLOCK, separator, 1)
    if owned and remaining != guide:
        print(f'Remove {IMPORT} from {claude_md}')
        if not dry_run:
            with claude_md.open('w', encoding='utf-8', newline='') as file:
                file.write(remaining)
    return 0


def status(repo, home, env):
    links, claude_md, _ = targets(repo, home, env)
    guide = read_guide(claude_md)
    for dest, source in links:
        if active(dest, source):
            print(f'Active: {dest}')
    if IMPORT in guide.splitlines() and active(claude_md.parent / 'AGENTS.md', repo / 'GLOBAL.md'):
        print(f'Active: {IMPORT} in {claude_md}')
    return 0


def list_skills(repo, home, env):
    links, claude_md, skills = targets(repo, home, env)
    if not skills:
        print('No skills found.')
        return
    width = max(len(source.name) for source, _ in skills)
    print('Available skills:')
    for source, info in skills:
        print(f'  {source.name:<{width}}  {info["description"]}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['status', 'apply', 'remove', 'list'])
    parser.add_argument('--dry-run', action='store_true', help='Preview without changes')
    args = parser.parse_args()
    if args.dry_run and args.action in ('status', 'list'):
        parser.error('--dry-run is only valid for apply and remove')
    repo, home = Path(__file__).parent.resolve(), Path.home()
    try:
        if args.action == 'list':
            list_skills(repo, home, os.environ)
            return 0
        return {'status': lambda: status(repo, home, os.environ),
                'apply': lambda: apply(repo, home, os.environ, args.dry_run),
                'remove': lambda: remove(repo, home, os.environ, args.dry_run)}[args.action]()
    except (OSError, ValueError) as error:
        print(f'skills2.0: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
