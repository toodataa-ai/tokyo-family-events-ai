#!/usr/bin/env python3
"""Rolling-window advance (2027-01-02, "1週の窓送り"): 12/26..1/30, same specification as the earlier rollovers.

* New week 2027-01-30 is created only from individually verified official pages committed unchanged under
  research/2026-11-20-thin-wards/pages/l101_*. Specs live in research/2027-01-02-lead104/specs_*.json.
* Per-ward coverage rows derive only from the real crawl receipts committed under research/2027-01-02-source-evidence/
  (GitHub Actions run 52202816071). Failed receipts stay failed and are pinned by URL.
* Retired week 12/19 leaves the manifest; its files stay untouched. 12/26 and 1/2 are full tier (no announced rows exist).
* Famous multi-week events confirmed from organizer pages are appended to the carried weeks they cover.
The gate validator re-derives everything and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '4c2ac0cbdf7e9ed34f802630891effa0ffef8a18'   # data-production after lead103 (757 active week records)
CHECKED = '2027-01-02'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この追加分は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED
GENERATED = '2027-01-02T20:00:00+09:00'
PRIOR_RECORDS = 757
SPEC_DIR = 'research/2027-01-02-lead104'
SPEC_FILES = ('specs_g1.json', 'specs_g2.json', 'specs_g3.json', 'specs_g4.json', 'specs_g5.json')

WARDS = ['千代田区', '中央区', '港区', '新宿区', '文京区', '台東区', '墨田区', '江東区', '品川区', '目黒区', '大田区',
         '世田谷区', '渋谷区', '中野区', '杉並区', '豊島区', '北区', '荒川区', '板橋区', '練馬区', '足立区', '葛飾区', '江戸川区']
TARGETS = [('2027-01-02', 1, 'full'), ('2027-01-09', 2, 'full'), ('2027-01-16', 3, 'preview'),
           ('2027-01-23', 4, 'preview'), ('2027-01-30', 5, 'announcement'), ('2027-02-06', 6, 'announcement')]
CARRIED = ('2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23', '2027-01-30')
NEW_WEEKS = ('2027-02-06',)
RETIRED = ('2026-12-26',)
HOLIDAYS = [{'date': '2027-01-11', 'name': '成人の日', 'weekend_sat': '2027-01-09'}]
SHARDS = {sat: f'{sat}-events-lead104-20270102.json' for sat, _, _ in TARGETS}

EVIDENCE_DIR = 'research/2027-01-02-source-evidence'
RUN_ID = 53229958505
PINNED_SHA256 = {
    'requests.json': '5101ae04960170b444dc80d6c82c4affceff53d623233ffca59cd4a2bc0a4c6b',
    'summary.json': '3e26e05622a72b2ae2117dffbecf4895d54f98318d742177f6125205ed329786',
    'plan.json': 'eb9d0bc2613d74e51c7a918ec371bec3d3b2e37302f2e41dede6900795ae3313',
}
KNOWN_FAILURES = [
    ('explicit', 'itabashi_times_event', 'https://itabashi-times.com/category/event'),
    ('explicit', 'itabashi_times_event', 'https://itabashi-times.com/category/event/page/2'),
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/calendar/2026-12?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/calendar/2027-01?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/calendar/2027-02?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/new_arrival?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('holiday_calendar', 'nerima_kids_monthly', 'https://www.city.nerima.tokyo.jp/nerimakids/event/calendar/list_calendar202701.html'),
    ('holiday_calendar', 'nerima_kids_monthly', 'https://www.city.nerima.tokyo.jp/nerimakids/event/calendar/list_calendar202701.html'),
    ('holiday_calendar', 'nerima_monthly', 'https://www.city.nerima.tokyo.jp/kankomoyoshi/event/calendar/list_calendar202701.html'),
    ('holiday_calendar', 'nerima_monthly', 'https://www.city.nerima.tokyo.jp/kankomoyoshi/event/calendar/list_calendar202701.html'),
]


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def check_pins(evidence_dir):
    for name, want in PINNED_SHA256.items():
        got = sha256_file(pathlib.Path(evidence_dir) / name)
        if got != want:
            raise ValueError(f'evidence file {name} sha256 {got} != pinned {want}')


def check_failure_ledger(requests):
    got = sorted((r['kind'], r.get('source_id'), r['url']) for r in requests if r.get('status') != 'checked')
    if got != sorted(KNOWN_FAILURES):
        raise ValueError(f'failed-receipt ledger changed: {got!r}')


def _q(rec):
    return {k: rec.get(k) for k in ('query', 'url', 'checked_at', 'status', 'http_status', 'sha256',
                                    'search_results_total', 'search_results_event_leads')}


def _s(rec):
    return {k: rec.get(k) for k in ('url', 'checked_at', 'status', 'http_status', 'sha256')}


def derive_wards(requests, sat):
    rows = []
    for ward in WARDS:
        qs = [r for r in requests if r['kind'] == 'ai_cross' and r['ward'] == ward and r['week'] == sat]
        home = [r for r in requests if r['kind'] == 'ward_official' and r['ward'] == ward]
        if len(qs) != 3 or len(home) != 1:
            raise ValueError(f'{sat}/{ward}: expected 3 query receipts and 1 official-home receipt, got {len(qs)}/{len(home)}')
        if any(r['status'] != 'checked' for r in qs + home):
            raise ValueError(f'{sat}/{ward}: failed ward receipt would have to be recorded as error, not checked')
        rows.append({'ward': ward, 'query_logs': [_q(r) for r in qs], 'source_checks': [_s(r) for r in home]})
    return rows


def derive_required_sources(requests):
    out = []
    for r in requests:
        if r['kind'] != 'explicit':
            continue
        row = {k: r.get(k) for k in ('source_id', 'required', 'url', 'checked_at', 'status', 'http_status', 'sha256')}
        if r['status'] != 'checked':
            row['error'] = r.get('error')
        out.append(row)
    return out


def derive_holidays(requests):
    return {
        'holidays': [h['date'] for h in HOLIDAYS],
        'ward_queries': [dict(_q(r), ward=r['ward']) for r in requests if r['kind'] == 'holiday_ai_cross'],
        'calendar_checks': [
            dict({k: r.get(k) for k in ('source_id', 'ward', 'calendar_mode', 'url', 'checked_at', 'status',
                                        'http_status', 'sha256')},
                 **({'error': r.get('error')} if r['status'] != 'checked' else {}))
            for r in requests if r['kind'] == 'holiday_calendar'],
    }


def derive_block(requests, summary, sat):
    block = {
        'source': {'workflow_run_id': RUN_ID, 'requests_sha256': PINNED_SHA256['requests.json'],
                   'committed_copy': EVIDENCE_DIR + '/'},
        'as_of_jst': summary['as_of_jst'],
        'base_data_production_sha': BASE,
        'request_count': summary['request_count'],
        'requests_success': summary['requests_success'],
        'wards': derive_wards(requests, sat),
        'required_sources': derive_required_sources(requests),
        'known_unresolved_failures': [
            {'kind': k, 'source_id': s, 'url': u, 'recorded_as': 'error', 'never_marked_checked': True}
            for k, s, u in KNOWN_FAILURES],
        'unverified_candidate_links': summary['candidate_links_unverified'],
        'full_23_ward_25_source_audit_complete': False,
    }
    if sat in ('2027-01-09',):
        block['holiday_receipts'] = derive_holidays(requests)
    return block


def ward_note(ward):
    base = '2027-01-02実測: 週別検索3件と区公式トップの取得に成功。個別の掲載はイベント単位の公式確認済みのみ。'
    if ward == '中野区':
        return base + ' ただし必須参照元 tamemap_nakano の4URLはHTTP403で取得不能（checkedにはしない）。'
    if ward == '板橋区':
        return base + ' ただし必須参照元 itabashi_times_event の一覧2ページはHTTP403（失敗のまま記録）。'
    return base


def provenance(summary):
    return {
        'as_of_jst': '2027-01-02', 'mode': 'verified_week_rollover_20270102', 'base_data_production_sha': BASE,
        'retired_week_starts': list(RETIRED), 'new_week_starts': list(NEW_WEEKS),
        'scope_added_events': len(NEW_IDS),
        'evidence_workflow_run_id': RUN_ID, 'evidence_requests_sha256': PINNED_SHA256['requests.json'],
        'evidence_committed_copy': EVIDENCE_DIR + '/',
        'required_source_failures_observed': len(KNOWN_FAILURES),
        'unresolved_required_source_failures': len(KNOWN_FAILURES),
        'unverified_candidate_links': summary['candidate_links_unverified'],
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False, 'production_release_authorized_only_after_validation': True,
        'ward_week_search_receipts_checked': 414,
    }


def _page_text(path):
    """Like suginami page_text, but falls back to the whole document when a page has no early <h1>."""
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    if str(path).endswith('.txt'):  # text taken from a committed raw PDF / embedded page data
        return S.re.sub(r'\s+', '', raw)
    raw = S.re.sub(r'<!--.*?-->', '', raw, flags=S.re.S)  # never quote text the page author commented out
    i = raw.find('<h1')
    raw = raw[i:] if 0 <= i < 20000 else raw   # SPA pages (event site) put the only <h1> after the body; use the whole document
    raw = S.re.sub(r'<(script|style).*?</\1>', '', raw, flags=S.re.S)
    raw = S.re.sub(r'<br\s*/?>|</(p|li|tr|dt|dd|h\d|div|th|td)>', '\n', raw)
    return S.re.sub(r'\s+', '', S.html.unescape(S.re.sub(r'<[^>]+>', '', raw)))




def _src_desc(page):
    if page.endswith('.txt'):
        return '主催者名義のプレスリリースPDF（2027-01-02に取得。PDFと抽出テキストをresearch/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2027-01-02利用者承認）。'
    if '_pr.' in page:
        return '主催者名義のプレスリリース（2027-01-02にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。公式ページが読めない場合の根拠（2027-01-02利用者承認）。'
    return '公式ページ（2027-01-02にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。'


def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': _src_desc(spec['page']) + '引用文字列だけのUTF-8 SHA-256。'})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': _src_desc(x['page'])})
    return out




def load_specs():
    out = []
    for f in SPEC_FILES:
        j = json.loads((pathlib.Path(__file__).resolve().parent.parent / SPEC_DIR / f).read_text(encoding='utf-8'))
        out += j['specs'] if isinstance(j, dict) else j
    return out


def load_held():
    held = {}
    for f in SPEC_FILES:
        j = json.loads((pathlib.Path(__file__).resolve().parent.parent / SPEC_DIR / f).read_text(encoding='utf-8'))
        if isinstance(j, dict):
            held.update(j.get('held') or {})
    return held


SPECS = load_specs()
NEW_IDS = [s['id'] for s in SPECS]
HELD = load_held()

def derive(pages_dir):
    out = {}
    for s in SPECS:
        ev = evidence(s, pages_dir)
        if s.get('image'):
            _raw = S.html.unescape((pathlib.Path(pages_dir) / s['page']).read_text(encoding='utf-8', errors='ignore'))
            _declared = {_up.urljoin(s['url'], m) for m in S.re.findall(r'<img[^>]+src="([^"]+)"', _raw)}
            if s['image'] not in _raw and S.re.sub(r'^https?://[^/]+', '', s['image']) not in _raw and s['image'] not in _declared:
                raise ValueError(f"{s['id']}: image URL is not declared on the committed official page")
        fit = S.family_fit(s, ev)
        event = {
            'id': s['id'], 'ward': s['ward'], 'name': s['name'], 'url': s['url'], 'official_url': s['url'], 'source': s['url'],
            'image': s.get('image', ''), 'period': s['period'], 'date_start': s['date'], 'date_end': s.get('end', s['date']), 'time': s['time'],
            'venue': s['venue'], 'price': s['price'], 'description': s['description'], 'categories': s['categories'],
            'indoor_outdoor': s['indoor_outdoor'], 'reservation': s['reservation'], 'family_fit': fit,
            'audit': {'checked_on': CHECKED, 'calendar_index_url': None, 'source_claim': 'verified',
                      'global_23_ward_source_audit_complete': False},
        }
        ver = {'id': s['id'], 'status': 'verified', 'source': s['url'], 'source_kind': 'public_official', 'verified_on': CHECKED,
               'fields': {'name': 'pass', 'date': 'pass', 'venue': 'pass', 'time': 'unknown' if '記載なし' in s['time'] else 'pass', 'price': s['price_field'],
                          'reservation': 'pass' if s['reservation']['required'] is not None else 'unknown', 'official_url': 'pass'},
               'corrections': {}, 'note': NOTE_AUDIT, 'evidence': ev}
        dec = {'candidate_id': s['id'], 'name': s['name'], 'ward': s['ward'], 'decision': 'published', 'family_fit': fit,
               'positive_signals': s['positive'], 'negative_signals': ['global_source_audit_pending'],
               'hard_exclusion': None, 'exclusion_type': None, 'primary_reason_code': 'family_value_high',
               'reason_codes': ['family_value_high'], 'reasons': [s['reason']],
               'evidence': [{'url': s['url'], 'basis': '2027-01-02 official page or organizer-issued press release (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': s.get('override', ''),
               'discovery_sources': [s['discovery'] or {'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
        out.setdefault(s['week'], []).append((event, ver, dec))
    return out




def label(sat):
    from datetime import date, timedelta
    d = date.fromisoformat(sat)
    e = d + timedelta(days=1)
    return f'{d.month}/{d.day}(土)〜{e.month}/{e.day}(日)', e.isoformat()


def build_new_week(d, sat, idx, tier, items, block, template_run):
    n = len(items)
    lab, sun = label(sat)
    S.jdump(d / SHARDS[sat], [i[0] for i in items])
    rows = []
    for ward in WARDS:
        k = sum(1 for i in items if i[0]['ward'] == ward)
        rows.append({'ward': ward, 'status': 'checked', 'queries': 3, 'sources_checked': 1,
                     'candidate_count': k, 'published_count': k, 'note': ward_note(ward)})
    munis = []
    for ward in sorted({i[0]['ward'] for i in items if not i[0]['ward'].endswith('区')}):
        k = sum(1 for i in items if i[0]['ward'] == ward)
        munis.append({'ward': ward, 'candidate_count': k, 'published_count': k,
                      'note': '多摩拡張（v1.41）。2027-01-02 公式個別ページ確認済みのみ掲載。'})
    week = {'sample': False, 'sat': sat, 'sun': sun, 'label': lab, 'generated': CHECKED, 'horizon_index': idx,
            'publication_tier': tier, 'verification_file': f'{sat}-verification.json', 'run_file': f'{sat}-run.json',
            'coverage': {'sources_checked': 23, 'candidate_count': n, 'duplicate_removed': 0, 'excluded_count': 0,
                         'published_count': n, 'wards': rows, 'municipalities': munis},
            'event_files': [SHARDS[sat]], 'events': []}
    S.jdump(d / f'{sat}.json', week)
    S.jdump(d / f'{sat}-verification.json', {'schema_version': 1, 'verified_on': CHECKED,
                                             'summary': {'total': n, 'verified': n, 'announced': 0},
                                             'events': [i[1] for i in items]})
    S.jdump(d / f'{sat}-decisions.json', {'schema_version': 1, 'rubric_version': 'family-fit-v2', 'generated': CHECKED,
                                          'migration_incomplete': False,
                                          'summary': {'candidate_total': n, 'published': n, 'excluded': 0, 'duplicate': 0,
                                                      'hard_excluded': 0, 'soft_excluded': 0, 'reason_counts': {}},
                                          'decisions': [i[2] for i in items]})
    run = {
        'schema_version': 1, 'target': {'sat': sat, 'sun': sun}, 'horizon_index': idx, 'publication_tier': tier,
        'mode': 'verified_week_rollover_20270102', 'prompt': template_run['prompt'],
        'source_data': {'week_file': f'{sat}.json', 'verification_file': f'{sat}-verification.json',
                        'decision_file': f'{sat}-decisions.json'},
        'candidate_evidence': {'source_shards': [SHARDS[sat]], 'baseline_data_production_sha': BASE,
                               'pages_committed_at': 'research/2026-11-20-thin-wards/pages/'},
        'discovery_evidence': {'wards_total': 23, 'wards_fully_checked_this_run': 23,
                               'required_sources_total': len({x['source_id'] for x in block['required_sources'] if x.get('required')}),
                               'required_sources_fully_checked_this_run': len(
                                   {x['source_id'] for x in block['required_sources'] if x.get('required')} -
                                   {x['source_id'] for x in block['required_sources'] if x.get('status') != 'checked'}),
                               'evidence_ref': 'rollover_evidence_20270102'},
        'explicit_source_checks': [], 'official_schedule_checks': [],
        'stages': [{'name': 'candidate_shards_prepared', 'status': 'passed'},
                   {'name': 'official_event_subset', 'status': 'partial'},
                   {'name': 'discover_23_wards', 'status': 'passed'},
                   {'name': 'mandatory_explicit_source_crawl', 'status': 'partial'},
                   {'name': 'strict_validation', 'status': 'pending'},
                   {'name': 'deploy', 'status': 'not_attempted'}],
        'summary': {'wards_checked': 23, 'candidates': n, 'published': n, 'excluded': 0, 'duplicate_removed': 0,
                    'verified': n, 'announced': 0, 'thumbnail_count': sum(1 for i in items if i[0].get('image')),
                    'source_audit_complete': False, 'publication_ready': False},
        'rollover_evidence_20270102': block,
        'lead104_addition_20261121': {'kind': 'week_rollover_individually_verified_official_events',
                                     'added_ids': [i[0]['id'] for i in items], 'held_not_published': sorted(HELD),
                                     'base_data_production_sha': BASE, 'global_source_audit_complete': False},
    }
    S.jdump(d / f'{sat}-run.json', run)



def append_to_carried(d, sat, items):
    n = len(items)
    S.jdump(d / SHARDS[sat], [i[0] for i in items])
    w = S.jload(d / f'{sat}.json')
    w['event_files'] = list(w['event_files']) + [SHARDS[sat]]
    cov = w['coverage']
    cov['candidate_count'] += n
    cov['published_count'] += n
    for ward in sorted({i[0]['ward'] for i in items}):
        k = sum(1 for i in items if i[0]['ward'] == ward)
        row = next((r for r in cov['wards'] if r['ward'] == ward), None)
        if row is None:
            raise ValueError(f'ward row missing: {ward}')
        row['candidate_count'] += k
        row['published_count'] += k
        row['note'] += f' 2027-01-02 公式ページ確認済み{k}件を非破壊追加（窓送り）。'
    S.jdump(d / f'{sat}.json', w)
    v = S.jload(d / f'{sat}-verification.json')
    v['events'] += [i[1] for i in items]
    v['summary'] = dict(v['summary'], total=v['summary']['total'] + n, verified=v['summary']['verified'] + n)
    S.jdump(d / f'{sat}-verification.json', v)
    dec = S.jload(d / f'{sat}-decisions.json')
    dec['decisions'] += [i[2] for i in items]
    dec['summary'] = dict(dec['summary'], candidate_total=dec['summary']['candidate_total'] + n, published=dec['summary']['published'] + n)
    S.jdump(d / f'{sat}-decisions.json', dec)
    run = S.jload(d / f'{sat}-run.json')
    run['summary'] = dict(run['summary'], candidates=run['summary']['candidates'] + n,
                          published=run['summary']['published'] + n, verified=run['summary']['verified'] + n)
    run['lead104_addition_20261121'] = {'kind': 'individually_verified_official_events', 'added_ids': [i[0]['id'] for i in items],
                                        'base_data_production_sha': BASE, 'global_source_audit_complete': False}
    S.jdump(d / f'{sat}-run.json', run)


def build(data_dir, pages_dir, evidence_dir):
    d = pathlib.Path(data_dir)
    check_pins(evidence_dir)
    requests = S.jload(pathlib.Path(evidence_dir) / 'requests.json')
    summary = S.jload(pathlib.Path(evidence_dir) / 'summary.json')
    check_failure_ledger(requests)
    derived = derive(pages_dir)
    m = S.jload(d / 'manifest.json')
    template_run = S.jload(d / '2027-01-02-run.json')
    counts = {w['sat']: w['count'] for w in m['weekends']}
    for sat, idx, tier in TARGETS:
        if sat not in CARRIED:
            continue
        w = S.jload(d / f'{sat}.json')
        w['horizon_index'], w['publication_tier'] = idx, tier
        S.jdump(d / f'{sat}.json', w)
        run = S.jload(d / f'{sat}-run.json')
        run['horizon_index'], run['publication_tier'] = idx, tier
        run['rollover_evidence_20270102'] = derive_block(requests, summary, sat)
        S.jdump(d / f'{sat}-run.json', run)
        if derived.get(sat):
            append_to_carried(d, sat, derived[sat])
            counts[sat] += len(derived[sat])
    for sat, idx, tier in TARGETS:
        if sat in NEW_WEEKS:
            build_new_week(d, sat, idx, tier, derived.get(sat, []), derive_block(requests, summary, sat), template_run)
            counts[sat] = len(derived.get(sat, []))
    weekends = []
    for sat, idx, tier in TARGETS:
        lab, sun = label(sat)
        weekends.append({'sat': sat, 'sun': sun, 'label': lab, 'file': f'{sat}.json', 'count': counts[sat],
                         'horizon_index': idx, 'publication_tier': tier})
    m['weekends'] = weekends
    m['default'] = TARGETS[0][0]
    m['holidays'] = HOLIDAYS
    m['previous_current_rollover_20261214'] = m.get('previous_current_rollover')
    m['previous_current_rollover'] = m.get('current_rollover')
    m['current_rollover'] = provenance(summary)
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    total = sum(counts[s] for s, _, _ in TARGETS)
    h['history'].append(dict({
        'run_id': 'lead104-week-rollover-20270102', 'run_type': 'manual_verified_lead104_week_rollover',
        'status': 'verified_subset_publication', 'as_of_jst': CHECKED, 'executed_at': GENERATED,
        'target_weekends': [s for s, _, _ in TARGETS],
        'prior_active_week_records': PRIOR_RECORDS, 'candidate_active_week_records': total,
        'added_weekly_records': len(NEW_IDS), 'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0, 'excluded_decisions_recorded': [],
        'note': '6週間の表示期間を1/2〜2/6へ1週送り、2/6週を追加（2/6・2/7に確認できた公式ページの行事）。退役週(12/26、1/1の元日を含む)のファイルは保持。'
    }, **provenance(summary)))
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--pages-dir', default='research/2026-11-20-thin-wards/pages')
    ap.add_argument('--evidence-dir', default=EVIDENCE_DIR)
    a = ap.parse_args()
    try:
        build(a.data_dir, a.pages_dir, a.evidence_dir)
    except ValueError as exc:
        print('ERROR:', exc, file=sys.stderr)
        sys.exit(1)
