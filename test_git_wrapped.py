import collections
import datetime
import html
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import git_wrapped


class GitWrappedTests(unittest.TestCase):
    def test_computes_longest_streak_from_unique_dates(self):
        dates = [
            datetime.date(2026, 1, 1),
            datetime.date(2026, 1, 1),
            datetime.date(2026, 1, 2),
            datetime.date(2026, 1, 4),
            datetime.date(2026, 1, 5),
        ]
        self.assertEqual(git_wrapped.compute_streak(dates), 2)
        self.assertEqual(git_wrapped.compute_streak([]), 0)

    def test_classifies_developer_personas_english(self):
        self.assertEqual(
            git_wrapped.classify_persona(collections.Counter({23: 4, 2: 2}), collections.Counter({0: 6}), 6, 'en')[0],
            'Night Owl Architect',
        )
        self.assertEqual(
            git_wrapped.classify_persona(collections.Counter({12: 6}), collections.Counter({5: 3, 6: 3}), 6, 'en')[0],
            'Weekend Warrior',
        )
        self.assertEqual(
            git_wrapped.classify_persona(collections.Counter({9: 4}), collections.Counter({0: 4}), 4, 'en')[0],
            'Early Bird Builder',
        )
        self.assertEqual(
            git_wrapped.classify_persona(collections.Counter({15: 4}), collections.Counter({0: 4}), 4, 'en')[0],
            'Steady Shipper',
        )

    def test_classifies_developer_personas_chinese_by_default(self):
        self.assertEqual(
            git_wrapped.classify_persona(collections.Counter({23: 4, 2: 2}), collections.Counter({0: 6}), 6)[0],
            '夜猫子架构师',
        )

    def test_parses_local_git_history_and_year_filter(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(['git', 'init', '-q', repo], check=True)
            Path(repo, 'demo.py').write_text("print('demo')\n", encoding='utf-8')
            subprocess.run(['git', '-C', repo, 'add', 'demo.py'], check=True)
            env = os.environ.copy()
            env.update({
                'GIT_AUTHOR_NAME': 'Test Author',
                'GIT_AUTHOR_EMAIL': 'test@example.invalid',
                'GIT_COMMITTER_NAME': 'Test Author',
                'GIT_COMMITTER_EMAIL': 'test@example.invalid',
                'GIT_AUTHOR_DATE': '2026-11-28T12:00:00+00:00',
                'GIT_COMMITTER_DATE': '2026-11-28T12:00:00+00:00',
            })
            subprocess.run(['git', '-C', repo, 'commit', '-qm', 'demo'], check=True, env=env)
            commits = git_wrapped.parse_repo(repo, 2026)
            self.assertEqual(len(commits), 1)
            self.assertEqual(commits[0]['author'], 'Test Author')
            self.assertEqual(commits[0]['added'], 1)
            self.assertEqual(commits[0]['files'], ['demo.py'])
            self.assertEqual(git_wrapped.parse_repo(repo, 2025), [])

    def test_renders_empty_report_without_crashing(self):
        zh = git_wrapped.build_html('empty-repo', 2026, [])
        self.assertIn('隐形贡献者', zh)
        self.assertIn('在当前筛选条件下还没有找到任何提交。', zh)
        self.assertIn('提交总数', zh)
        self.assertIn('<html lang="zh-CN"', zh)
        self.assertIn('全年提交热力图', zh)
        en = git_wrapped.build_html('empty-repo', 2026, [], 'en')
        self.assertIn('Ghost Committer', en)
        self.assertIn('No commits found for this filter yet.', en)
        self.assertIn('Total Commits', en)
        self.assertIn('<html lang="en"', en)

    def test_renders_metrics_and_escapes_dynamic_values(self):
        commits = [
            {
                'hash': 'a' * 40,
                'author': '<img src=x onerror=alert(1)>',
                'dt': datetime.datetime(2026, 11, 27, 23, 30),
                'subject': '<script>alert(1)</script>',
                'added': 3,
                'deleted': 1,
                'files': ['<unsafe>.py'],
            },
            {
                'hash': 'b' * 40,
                'author': 'Test Author',
                'dt': datetime.datetime(2026, 11, 28, 9, 0),
                'subject': 'demo',
                'added': 2,
                'deleted': 0,
                'files': ['demo.py'],
            },
        ]
        report = git_wrapped.build_html('<repo>', 2026, commits, 'en')
        self.assertIn('Night Owl Architect', report)
        # total commits = 2, net lines = (3+2)-(1+0) = 4, streak = 2 days
        self.assertIn('data-count="2"', report)
        self.assertIn('data-count="4"', report)
        self.assertNotIn('<img src=x onerror=alert(1)>', report)
        self.assertNotIn('<script>alert(1)</script>', report)
        self.assertIn(html.escape('<repo>'), report)
        self.assertIn(html.escape('<unsafe>.py'), report)
        self.assertIn('Contribution Year', report)

    def test_cli_help_exposes_year_and_author_options(self):
        result = subprocess.run(
            [sys.executable, str(Path(git_wrapped.__file__)), '--help'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        self.assertIn('--year', result.stdout)
        self.assertIn('--author', result.stdout)
        self.assertIn('--lang', result.stdout)


if __name__ == '__main__':
    unittest.main()
