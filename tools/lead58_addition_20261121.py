#!/usr/bin/env python3
"""Data correction: the CoComelon record added by lead57 linked to event/5951 (another artist).
The evidence page (l57_cocomelon2.html) is event/5952. Only that URL is replaced; one history entry is appended."""
import argparse, json, pathlib
BASE = '5bb6808a93e2a149c34fb8143c7203e63c7dfeb8'
OLD = 'https://ariake.shopping-sumitomo-rd.com/event/5951/'
NEW = 'https://ariake.shopping-sumitomo-rd.com/event/5952/'
FILES = ['2026-12-05-verification.json', '2026-12-05-decisions.json', '2026-12-05-events-lead57-20261205.json']
ENTRY = {'run_id': 'lead58-correction-20261205', 'run_type': 'manual_verified_lead58_correction',
         'executed_at': '2026-12-05T03:00:00+09:00', 'base_data_production_sha': BASE,
         'corrected_event_ids': ['verified-20261206-ariake-cocomelon-stage'], 'new_event_ids': [],
         'existing_event_records_physically_deleted': 0, 'global_source_audit_complete': False,
         'source_failures_remain_unverified': True, 'note': 'CoComelonの公式リンクを正しいページに訂正。'}
def correct(name, text):
    out = text.replace(OLD, NEW)
    if name == '2026-12-05-verification.json':
        j = json.loads(out)
        row = [r for r in j['events'] if r.get('id') == 'verified-20261206-ariake-cocomelon-stage']
        assert len(row) == 1
        row[0].setdefault('field_changes', {})['official_url'] = {'from': OLD, 'to': NEW, 'reason': '別イベントのページを指していたため、本文を確認したCoComelonのページに訂正。', 'source': NEW}
        out = json.dumps(j, ensure_ascii=False, indent=2 if '\n ' in text else None) + ('\n' if text.endswith('\n') else '')
    return out

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--data-dir', default='site/data'); d = pathlib.Path(ap.parse_args().data_dir)
    for f in FILES:
        p = d / f; t = p.read_text(encoding='utf-8'); assert OLD in t; p.write_text(correct(f, t), encoding='utf-8')
    p = d / 'update_history.json'; raw = p.read_text(encoding='utf-8'); h = json.loads(raw); h['history'].append(ENTRY)
    p.write_text(json.dumps(h, ensure_ascii=False, indent=2 if '\n ' in raw else None) + '\n', encoding='utf-8')
