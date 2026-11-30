#!/usr/bin/env python3
"""Link personal rules and skills into client defaults. Reversible. No dependencies."""
import argparse
import os
import re
import sys
from pathlib import Path

IMPORT = '@AGENTS.md'
FRONTMARK = '---'
NAME = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def targets(repo, home, env):
    codex = Path(env.get('CODEX_HOME') or home / '.codex').expanduser().resolve()
    claude = Path(env.get('CLAUDE_CONFIG_DIR') or home / '.claude').expanduser().resolve()
    opencode = (Path(env.get('XDG_CONFIG_HOME') or home / '.config') / 'opencode').resolve()
    links = [(codex / 'AGENTS.md', repo / 'AGENTS.md'),
             (claude / 'AGENTS.md', repo / 'AGENTS.md'),
             (opencode / 'AGENTS.md', repo / 'AGENTS.md')]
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
    info = {'name': skill_dir.name, 'description': ''}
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
    for line in lines[1:end]:
        if ':' not in line:
            continue
        key, _, value = line.partition(':')
        key = key.strip().lower()
        value = value.strip().strip('"\'')
        if key == 'name':
            info['name'] = value
        elif key == 'description':
            info['description'] = value
    return info


def validate_skills(skills):
    """Enforce the SKILL.md contract: name matches folder, description present."""
    problems = []
    for source, info in skills:
        name = info['name']
        if not NAME.fullmatch(name) or len(name) > 64:
            problems.append(f'{source.name}: invalid frontmatter name "{name}"')
        if name != source.name:
            problems.append(f'{source.name}: frontmatter name "{name}" does not match folder "{source.name}"')
        if not 1 <= len(info['description']) <= 1024:
            problems.append(f'{source.name}: description must be 1-1024 characters')
    return problems


def active(dest, source):
    return dest.is_symlink() and dest.resolve() == source.resolve()


def apply(repo, home, env, dry_run=False):
    links, claude_md, skills = targets(repo, home, env)
    problems = validate_skills(skills)
    if problems:
        print('skills2.0: invalid SKILL.md frontmatter:', file=sys.stderr)
        for problem in problems:
            print(f'  {problem}', file=sys.stderr)
        return 1
    occupied = [dest for dest, source in links
                if not active(dest, source) and (dest.exists() or dest.is_symlink())]
    if occupied:
        raise ValueError(f'Occupied: {occupied[0]}. Move it aside first.')
    for dest, source in links:
        if active(dest, source):
            continue
        print(f'Link {dest} -> {source}')
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.symlink_to(source)
    lines = claude_md.read_text(encoding='utf-8').splitlines() if claude_md.exists() else []
    if IMPORT not in lines:
        print(f'Append {IMPORT} to {claude_md}')
        if not dry_run:
            with claude_md.open('a', encoding='utf-8') as file:
                file.write(f'\n{IMPORT}\n')
    return 0


def remove(repo, home, env, dry_run=False):
    links, claude_md, skills = targets(repo, home, env)
    for dest, source in links:
        if active(dest, source):
            print(f'Unlink {dest}')
            if not dry_run:
                dest.unlink()
    if claude_md.exists():
        lines = claude_md.read_text(encoding='utf-8').splitlines()
        if IMPORT in lines:
            print(f'Remove {IMPORT} from {claude_md}')
            if not dry_run:
                claude_md.write_text('\n'.join(line for line in lines if line != IMPORT).rstrip() + '\n', encoding='utf-8')
    return 0


def status(repo, home, env):
    links, claude_md, skills = targets(repo, home, env)
    for dest, source in links:
        if active(dest, source):
            print(f'Active: {dest}')
    if claude_md.exists() and IMPORT in claude_md.read_text(encoding='utf-8').splitlines():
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
    return 0


if __name__ == '__main__':
    sys.exit(main())
