#!/usr/bin/env python3
"""Seed missing German databases without overwriting existing learner data."""
import json
from datetime import date
from fluent_paths import ensure_data_dir, plugin_root

def main():
    data = ensure_data_dir()
    replacements = {'{YYYY-MM-DD}':date.today().isoformat(), '{target_language}':'German', '{name}':'Learner'}
    for template in sorted((plugin_root() / 'data-examples').glob('*-template.json')):
        name = template.name.replace('-template', '')
        target = data / name
        if target.exists():
            continue
        text = template.read_text()
        for old, new in replacements.items():
            text = text.replace(old, new)
        obj = json.loads(text)
        if name == 'learner-profile.json':
            obj['learner'] = dict(name='Learner', native_language='Russian', other_languages=[], target_language='German', current_level='A2', current_sublevel='A2.2', target_level=None, daily_goal_minutes=15, learning_style='balanced', motivation='everyday_communication')
            obj['preferences'].update(gamification_enabled=False, use_emojis=False, explanation_language='Russian')
            obj['setup_notes'] = {'level_status':'provisional_default_not_assessed', 'daily_goal_status':'provisional_default', 'target_level_status':'not_specified'}
            obj['achievements'] = []
        elif name == 'mastery-db.json': obj['patterns'] = {}
        elif name == 'mistakes-db.json': obj['error_patterns'] = {}
        elif name == 'progress-db.json': obj.update(accuracy_trend=[], weekly_summary=[])
        elif name == 'session-log.json': obj.update(sessions=[], milestones=[])
        elif name == 'spaced-repetition.json':
            obj['items'] = {}
            obj['daily_limits'] = {'review_items_per_day':20}
        with target.open('x', encoding='utf-8') as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print(f'Created {target}')
    for folder in ('results', 'pending'):
        (data / folder).mkdir(exist_ok=True)

if __name__ == '__main__':
    main()
