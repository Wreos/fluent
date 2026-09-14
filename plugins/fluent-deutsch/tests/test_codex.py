import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from fluent_paths import data_dir, plugin_root

class CodexIntegrationTest(unittest.TestCase):
    def test_paths_ignore_cwd_and_claude(self):
        from unittest.mock import patch
        with patch.dict(os.environ, {'CLAUDE_PROJECT_DIR':'/tmp/unrelated'}, clear=True):
            data_dir.cache_clear()
            self.assertEqual(data_dir(), Path.home() / 'Documents/Deutsch/data')
            self.assertEqual(plugin_root(), ROOT)
        data_dir.cache_clear()

    def test_init_read_update_backup_and_duplicate(self):
        with tempfile.TemporaryDirectory(prefix='fluent-codex-') as temp:
            data=Path(temp) / 'german'
            env={**os.environ, 'FLUENT_DATA_DIR':str(data)}
            def run(script, payload=None):
                return subprocess.run([sys.executable,str(ROOT/'scripts'/script)], env=env, cwd='/', input=payload, text=True, capture_output=True)
            self.assertEqual(run('init-deutsch.py').returncode,0)
            original={p.name:p.read_bytes() for p in data.glob('*.json')}
            self.assertEqual(run('init-deutsch.py').returncode,0)
            self.assertEqual(original,{p.name:p.read_bytes() for p in data.glob('*.json')})
            state=json.loads(run('read-db.py').stdout)
            self.assertEqual(state['computed']['next_session_id'],'session-001')
            self.assertEqual(state['databases']['session_log']['sessions'],[])
            report=json.dumps({'session_id':'session-001','date':'2026-09-14','duration_minutes':5,'skill_scores':{'vocabulary':{'exercises':1,'correct':1,'time_minutes':5}},'new_vocabulary':[{'item_id':'termin','content':'der Termin, die Termine','answer':'встреча по записи','item_type':'vocabulary','initial_quality':4}]})
            result=run('update-db.py',report)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(len(list((data/'.backups/pre-update-session-001').glob('*.json'))),6)
            saved={p.name:p.read_bytes() for p in data.glob('*.json')}
            self.assertEqual(run('update-db.py',report).returncode,1)
            self.assertEqual(saved,{p.name:p.read_bytes() for p in data.glob('*.json')})
            self.assertEqual(run('session-end.py','').returncode,0)
            state=json.loads(run('read-db.py').stdout)
            self.assertEqual(state['databases']['learner_profile']['total_sessions'],1)
            self.assertEqual(state['computed']['next_session_id'],'session-002')

if __name__=='__main__': unittest.main()
