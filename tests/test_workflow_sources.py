"""Offline registry checks. No model, accounts or installed tools required."""
import copy
import io
import json
from pathlib import Path
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
import toolbox


class WorkflowSources(unittest.TestCase):
    def menu(self, *args):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(toolbox.main(['list', *args]), 0)
        return json.loads(output.getvalue())

    def test_registered_scope(self):
        menu = self.menu('--workflow', 'game-development', '--tool', 'glb-inspect')
        self.assertEqual([t['id'] for t in menu['tools']], ['glb-inspect'])
        self.assertEqual(menu['tools'][0]['actions'], ['inspect'])
        self.assertEqual(menu['workflows'][0]['tools'], ['glb-inspect'])
        with self.assertRaisesRegex(ValueError, 'not registered'):
            toolbox.plan('research', 'glb-inspect', 'inspect')

    def test_missing_dispatch_sources(self):
        targets = {
            'decisions': ('research', 'research_adapter.py'),
            'knowledge-feedback': ('knowledge-feedback', 'cli.mjs'),
            'bilibili-capture': ('bilibili-capture', 'capture.py'),
            'collaboration-checks': ('code-review', 'check.py'),
            'metaphysics-charting': ('metaphysics-charting', 'restore.py'),
            'glb-inspect': ('game-development', 'glb-container.mjs'),
        }
        tools, _ = toolbox.catalog()
        real = Path.is_file
        with patch.object(toolbox.subprocess, 'run') as run:
            for name, (workflow, entry) in targets.items():
                row = tools[name]
                self.assertIn(entry, row['required_sources'])
                self.assertEqual(toolbox.health(workflow)['status'], 'pass')
                for leaf in row['required_sources']:
                    with self.subTest(tool=name, source=leaf):
                        missing = BASE / row['root'] / leaf
                        with patch.object(Path, 'is_file', lambda path: path != missing and real(path)):
                            result = toolbox.health(workflow)
                        self.assertEqual(result['status'], 'error')
                        check = next(c for c in result['checks'] if c['check'] == name)
                        self.assertIn(leaf, check['missing_sources'])
            run.assert_not_called()

    def test_action_subsets_and_invalid_scopes(self):
        # Synthetic consumers. No changes to the installed registry.
        original = toolbox.data
        registry = copy.deepcopy(original(BASE / 'registry.json'))
        flow = copy.deepcopy(original(BASE / 'workflows.json'))
        row = next(r for r in registry['tools'] if r['id'] == 'glb-inspect')
        row['actions'] = ['inspect', 'guide']
        next(w for w in flow['workflows'] if w['id'] == 'research')['tools'].append(row['id'])
        def load(path):
            return {'registry.json': registry, 'workflows.json': flow}[path.name]
        with patch.object(toolbox, 'data', load), patch.object(toolbox.subprocess, 'run') as run:
            allowed = {'research': ['guide'], 'game-development': ['inspect']}
            row['workflow_actions'] = allowed
            self.assertEqual(self.menu('--workflow','research','--tool',row['id'])['tools'][0]['actions'], ['guide'])
            self.assertEqual(self.menu('--tool',row['id'])['tools'][0]['workflow_actions'], allowed)
            self.assertEqual(toolbox.plan('research', row['id'], 'guide')['action'], 'guide')
            with self.assertRaisesRegex(ValueError, 'action is not registered'):
                toolbox.plan('research', row['id'], 'inspect')
            with self.assertRaisesRegex(ValueError, 'action is not registered'):
                toolbox.launch('research', row['id'], 'inspect', [])
            for invalid in (None, {}, {'research':['inspect']}, dict(allowed, other=['guide']),
                            dict(allowed, research=[]), dict(allowed, research=['guide','guide']),
                            dict(allowed, research=['missing']), dict(allowed, research=['inspect'])):
                row['workflow_actions'] = invalid
                with self.subTest(actions=invalid), self.assertRaises(ValueError):
                    toolbox.catalog()
            run.assert_not_called()


if __name__ == '__main__':
    unittest.main()
