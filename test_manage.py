import contextlib
import io
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import manage


class ManagerTest(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        temp = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        self.repo, self.home = temp / 'repo', temp / 'home'
        self.repo.mkdir()
        self.home.mkdir()
        (self.repo / 'GLOBAL.md').write_text('rules\n')
        (self.repo / 'AGENTS.md').write_text('@GLOBAL.md\n')
        skill = self.repo / 'skills/commit'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text(
            '---\nname: commit\ndescription: Create a focused local Git commit.\n---\n# Commit\n'
        )
        self.guide = self.home / '.claude/CLAUDE.md'
        self.guide.parent.mkdir(parents=True)
        self.guide.write_text('@RTK.md\n')
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.redirect_stderr(io.StringIO()))

    def write_skill(self, name, frontmatter):
        skill = self.repo / 'skills' / name
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text(frontmatter + '\n# ' + name + '\n')

    def test_apply_remove_round_trip(self):
        manage.apply(self.repo, self.home, {})
        self.assertEqual((self.home / '.claude/AGENTS.md').resolve(), self.repo / 'GLOBAL.md')
        self.assertEqual((self.home / '.agents/skills/commit').resolve(), self.repo / 'skills/commit')
        self.assertEqual(self.guide.read_text(), '@RTK.md\n<!-- skills2.0 -->\n@AGENTS.md\n')
        manage.apply(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text().count('@AGENTS.md'), 1)
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), '@RTK.md\n')
        self.assertFalse((self.home / '.claude/AGENTS.md').exists())
        self.assertFalse((self.home / '.agents/skills/commit').exists())

    def test_remove_preserves_unmarked_imports_even_without_install(self):
        original = b'# mine\r\n\r\n@AGENTS.md\r\n\r\n'
        self.guide.write_bytes(original)
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_bytes(), original)
        manage.apply(self.repo, self.home, {})
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_bytes(), original)

    def test_remove_preserves_trailing_content_and_newlines(self):
        self.guide.write_bytes(b'# mine\r\n')
        manage.apply(self.repo, self.home, {})
        with self.guide.open('ab') as file:
            file.write(b'\r\n@AGENTS.md\r\n')
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_bytes(), b'# mine\r\n\r\n@AGENTS.md\r\n')

    def test_refuses_symlinked_claude_md(self):
        target = self.home / 'canonical.md'
        target.write_text('mine\n')
        self.guide.unlink()
        self.guide.symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'symlinked'):
            manage.apply(self.repo, self.home, {})
        with self.assertRaisesRegex(ValueError, 'symlinked'):
            manage.remove(self.repo, self.home, {})
        with self.assertRaisesRegex(ValueError, 'symlinked'):
            manage.status(self.repo, self.home, {})
        self.assertEqual(target.read_text(), 'mine\n')

    def test_bad_guide_aborts_before_link_changes(self):
        link = self.home / '.codex/AGENTS.md'
        self.guide.write_bytes(b'\xff')
        with self.assertRaises(UnicodeDecodeError):
            manage.apply(self.repo, self.home, {})
        self.assertFalse(link.is_symlink())
        self.guide.write_text('mine\n')
        manage.apply(self.repo, self.home, {})
        self.guide.write_bytes(b'\xff')
        with self.assertRaises(UnicodeDecodeError):
            manage.remove(self.repo, self.home, {})
        self.assertTrue(link.is_symlink())

    def test_import_gets_its_own_line_after_unterminated_spaces(self):
        self.guide.write_text('mine\n  ')
        manage.apply(self.repo, self.home, {})
        manage.apply(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text().splitlines().count('@AGENTS.md'), 1)
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), 'mine\n  ')

    def test_parent_file_blocks_preview_and_apply_before_any_link(self):
        parent = self.home / '.agents/skills'
        parent.parent.mkdir()
        parent.write_text('occupied')
        for dry in (True, False):
            with self.assertRaisesRegex(ValueError, 'Occupied'):
                manage.apply(self.repo, self.home, {}, dry_run=dry)
            self.assertFalse((self.home / '.codex/AGENTS.md').is_symlink())

    def test_removal_keeps_user_lines_separate(self):
        self.guide.write_text('@first.md')
        manage.apply(self.repo, self.home, {})
        with self.guide.open('a') as file:
            file.write('@second.md\n')
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), '@first.md\n@second.md\n')

    def test_relative_env_paths_anchor_to_home(self):
        links, _, _ = manage.targets(self.repo, self.home, {
            'CODEX_HOME': 'mycodex',
            'XDG_CONFIG_HOME': 'mycfg',
        })
        self.assertEqual(links[0][0], self.home / 'mycodex/AGENTS.md')
        self.assertEqual(links[2][0], self.home / 'mycfg/opencode/AGENTS.md')
        self.assertEqual(manage.env_path('~/.cfg', '', self.home), Path.home() / '.cfg')

    def test_rejects_block_scalar_description(self):
        self.write_skill('ponytail', '---\nname: ponytail\ndescription: >-\n  Keep it minimal.\n---\n')
        self.assertEqual(manage.apply(self.repo, self.home, {}), 1)

    def test_rejects_multiline_description(self):
        self.write_skill('ponytail', '---\nname: ponytail\ndescription: Keep it\n  minimal.\n---\n')
        self.assertEqual(manage.apply(self.repo, self.home, {}), 1)

    def test_rejects_indented_colon_description_continuation(self):
        self.write_skill('ponytail', '---\nname: ponytail\ndescription: Keep it\n  note: minimal\n---\n')
        self.assertEqual(manage.apply(self.repo, self.home, {}), 1)

    def test_accepts_description_followed_by_comment(self):
        self.write_skill('ponytail', '---\nname: ponytail\ndescription: Keep it minimal.\n# note\n---\n')
        _, _, skills = manage.targets(self.repo, self.home, {})
        self.assertEqual(manage.validate_skills(skills), [])

    def test_keeps_trailing_quote_in_description(self):
        self.write_skill('quoted', "---\nname: quoted\ndescription: Use the team's\n---\n")
        info = manage.load_skill(self.repo / 'skills/quoted')
        self.assertEqual(info['description'], "Use the team's")

    def test_accepts_quoted_leading_angle_description(self):
        self.write_skill('quoted', '---\nname: quoted\ndescription: ">fast"\n---\n')
        _, _, skills = manage.targets(self.repo, self.home, {})
        self.assertEqual(manage.validate_skills(skills), [])

    def test_creates_claude_md_without_leading_blank_line(self):
        self.guide.unlink()
        manage.apply(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), '<!-- skills2.0 -->\n@AGENTS.md\n')

    def test_does_not_add_a_second_blank_line(self):
        self.guide.write_text('@RTK.md\n\n')
        manage.apply(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), '@RTK.md\n\n<!-- skills2.0 -->\n@AGENTS.md\n')

    def test_dry_run_rejected_for_status(self):
        result = subprocess.run(
            [sys.executable, str(Path(manage.__file__)), 'status', '--dry-run'],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn('--dry-run is only valid', result.stderr)

    def test_dry_run_changes_nothing(self):
        manage.apply(self.repo, self.home, {}, dry_run=True)
        self.assertFalse((self.home / '.codex/AGENTS.md').exists())
        self.assertEqual(self.guide.read_text(), '@RTK.md\n')
        manage.remove(self.repo, self.home, {}, dry_run=True)
        self.assertEqual(self.guide.read_text(), '@RTK.md\n')

    def test_refuses_occupied_path(self):
        dest = self.home / '.codex/AGENTS.md'
        dest.parent.mkdir(parents=True)
        dest.write_text('mine\n')
        with self.assertRaisesRegex(ValueError, 'Occupied'):
            manage.apply(self.repo, self.home, {})
        self.assertEqual(dest.read_text(), 'mine\n')

    def test_occupied_destination_aborts_before_any_link(self):
        dest = self.home / '.config/opencode/AGENTS.md'
        dest.parent.mkdir(parents=True)
        dest.write_text('mine\n')
        with self.assertRaisesRegex(ValueError, 'Occupied'):
            manage.apply(self.repo, self.home, {})
        self.assertFalse((self.home / '.codex/AGENTS.md').exists())
        self.assertEqual(self.guide.read_text(), '@RTK.md\n')

    def test_rejects_invalid_name(self):
        self.write_skill('bad_name', '---\nname: Bad_Name\ndescription: Invalid name.\n---\n')
        self.assertEqual(manage.apply(self.repo, self.home, {}), 1)

    def test_rejects_mismatched_name(self):
        self.write_skill('ponytail', '---\nname: commit\ndescription: Smallest sound change.\n---\n')
        rc = manage.apply(self.repo, self.home, {})
        self.assertEqual(rc, 1)

    def test_rejects_missing_name(self):
        self.write_skill('ponytail', '---\ndescription: Keep it minimal.\n---\n')
        self.assertEqual(manage.apply(self.repo, self.home, {}), 1)
        self.assertFalse((self.home / '.codex/AGENTS.md').exists())

    def test_rejects_missing_description(self):
        self.write_skill('ponytail', '---\nname: ponytail\n---\n')
        rc = manage.apply(self.repo, self.home, {})
        self.assertEqual(rc, 1)

    def test_list_prints_skills(self):
        self.write_skill('ponytail', '---\nname: ponytail\ndescription: Keep it minimal.\n---\n')
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            manage.list_skills(self.repo, self.home, {})
        out = buf.getvalue()
        self.assertIn('Available skills:', out)
        self.assertIn('commit', out)
        self.assertIn('Create a focused local Git commit.', out)
        self.assertIn('ponytail', out)
        self.assertIn('Keep it minimal.', out)


class RepoDocsTest(unittest.TestCase):
    """README, llms.txt, and the skills directory must describe the same set."""

    def test_readme_and_llms_links_match_skill_folders(self):
        repo = Path(__file__).parent
        present = {path.parent.name for path in (repo / 'skills').glob('*/SKILL.md')}
        for name in ('README.md', 'llms.txt'):
            text = (repo / name).read_text(encoding='utf-8')
            linked = set(re.findall(r'\]\(skills/([^/]+)/SKILL\.md\)', text))
            with self.subTest(document=name):
                self.assertEqual(linked, present)

    def test_relative_markdown_links_resolve(self):
        repo = Path(__file__).parent
        for doc in repo.rglob('*.md'):
            if '.git' in doc.parts:
                continue
            text = doc.read_text(encoding='utf-8')
            for target in re.findall(r'\]\(([^)]+)\)', text):
                if '://' in target or target.startswith('#'):
                    continue
                path = target.split('#')[0]
                with self.subTest(document=str(doc.relative_to(repo)), target=target):
                    self.assertTrue((doc.parent / path).resolve().exists())


if __name__ == '__main__':
    unittest.main()
