import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'hooks/hooks.json').read_text())['hooks']

class NativeHookTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='fluent hooks ')
        self.workspace = Path(self.temp.name) / 'Deutsch'
        self.data = self.workspace / 'data'
        self.env = {**os.environ, 'FLUENT_DATA_DIR':str(self.data),
                    'FLUENT_WORKSPACE_DIR':str(self.workspace), 'PLUGIN_ROOT':str(ROOT)}
        subprocess.run([sys.executable,str(ROOT/'scripts/init-deutsch.py')],env=self.env,check=True,capture_output=True)
        self.before = self.state()

    def tearDown(self):
        self.temp.cleanup()

    def state(self):
        return {p.name:p.read_bytes() for p in self.data.glob('*.json')}

    def fire(self,event,**extra):
        payload={'hook_event_name':event,'cwd':str(self.workspace),'session_id':'test',**extra}
        handler=CONFIG[event][0]['hooks'][0]
        return subprocess.run(['bash','-c',handler['command']],env=self.env,
                              input=json.dumps(payload),text=True,capture_output=True,
                              timeout=handler['timeout'])

    def test_start_injects_context_without_recording_session(self):
        result=self.fire('SessionStart',source='startup')
        self.assertEqual(result.returncode,0,result.stderr)
        output=json.loads(result.stdout)['hookSpecificOutput']
        self.assertEqual(output['hookEventName'],'SessionStart')
        self.assertIn('German',output['additionalContext'])
        self.assertEqual(self.state(),self.before)

    def test_patch_and_shell_without_file_path_validate_and_backup(self):
        for tool in ['Bash','apply_patch']:
            result=self.fire('PostToolUse',tool_name=tool,tool_input={'command':'opaque tool input'})
            self.assertEqual(result.returncode,0,result.stderr)
            for name in self.before:
                self.assertTrue(list(self.data.glob(name+'.backup-*')))
        self.assertEqual(self.state(),self.before)

    def test_invalid_json_reports_failure_without_overwriting(self):
        target=self.data/'progress-db.json'
        target.write_text('{broken')
        result=self.fire('PostToolUse',tool_name='Bash',tool_input={})
        self.assertEqual(result.returncode,1)
        self.assertIn('Invalid JSON',json.loads(result.stdout)['systemMessage'])
        self.assertEqual(target.read_text(),'{broken')
        self.assertFalse(list(self.data.glob('progress-db.json.backup-*')))

    def test_compact_and_end_backups_preserve_progress(self):
        from datetime import datetime
        for event,folder in [('PreCompact','precompact'),('SessionEnd',datetime.now().strftime('%Y%m%d'))]:
            result=self.fire(event)
            self.assertEqual(result.returncode,0,result.stderr)
            snapshot=self.data/'.backups'/folder
            self.assertEqual({p.name:p.read_bytes() for p in snapshot.glob('*.json')},self.before)
        self.assertEqual(self.state(),self.before)

    def test_other_projects_no_context_or_writes(self):
        for event in CONFIG:
            result=self.fire(event,cwd=self.temp.name)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout,'')
        self.assertFalse((self.data/'.backups').exists())
        self.assertEqual(self.state(),self.before)

if __name__=='__main__': unittest.main()
