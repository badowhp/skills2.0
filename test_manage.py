import contextlib
import io
from pathlib import Path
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
        (self.repo / 'AGENTS.md').write_text('rules\n')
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
        self.assertEqual((self.home / '.claude/AGENTS.md').resolve(), self.repo / 'AGENTS.md')
        self.assertEqual((self.home / '.agents/skills/commit').resolve(), self.repo / 'skills/commit')
        self.assertEqual(self.guide.read_text(), '@RTK.md\n\n@AGENTS.md\n')
        manage.apply(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), '@RTK.md\n\n@AGENTS.md\n')
        manage.remove(self.repo, self.home, {})
        self.assertEqual(self.guide.read_text(), '@RTK.md\n')
        self.assertFalse((self.home / '.claude/AGENTS.md').exists())
        self.assertFalse((self.home / '.agents/skills/commit').exists())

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


if __name__ == '__main__':
    unittest.main()
