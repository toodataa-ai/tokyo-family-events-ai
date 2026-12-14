#!/usr/bin/env python3
"""Rolling-window advance (2026-12-14, user chose "1": move one week): 12/19..1/23, same
specification as the 11/18 and 12/11 rollovers.

* New week 2027-01-23 is created only from individually verified official pages committed
  unchanged under research/2026-11-20-thin-wards/pages/l75_*.html.
* Per-ward coverage rows are derived only from the real crawl receipts committed under
  research/2026-12-14-source-evidence/ (GitHub Actions run 49233453824). Failed receipts
  stay failed and are pinned by URL.
* Retired week 12/12 leaves the manifest; its files stay untouched.
* The 12/26 week moves to the full tier. Two carried announcements are re-verified
  (Family Rhythmique 12/27: official timetable; Mama Hot Kitchen 12/27: official
  "every 4th Sunday" notice plus the earlier listing, accepted by the user on 2026-12-14).
  Tomocchao 12/26 could not be re-checked and is withdrawn with the user's approval,
  recorded as an excluded decision.
The gate validator re-derives everything and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '96434e3d6fb8444ead77fbd520e2862b80628494'   # data-production after lead74 (654 active week records)
CHECKED = '2026-12-14'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この追加分は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED
GENERATED = '2026-12-14T18:00:00+09:00'
PRIOR_RECORDS = 654
PAGE_PREFIX = 'l75_'
SHARD_TAG = 'lead75-20261214'

WARDS = ['千代田区', '中央区', '港区', '新宿区', '文京区', '台東区', '墨田区', '江東区', '品川区', '目黒区', '大田区',
         '世田谷区', '渋谷区', '中野区', '杉並区', '豊島区', '北区', '荒川区', '板橋区', '練馬区', '足立区', '葛飾区', '江戸川区']
# (sat, horizon, tier) after the rollover
TARGETS = [('2026-12-19', 1, 'full'), ('2026-12-26', 2, 'full'), ('2027-01-02', 3, 'preview'),
           ('2027-01-09', 4, 'preview'), ('2027-01-16', 5, 'announcement'), ('2027-01-23', 6, 'announcement')]
CARRIED = ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16')
NEW_WEEKS = ('2027-01-23',)
RETIRED = ('2026-12-12',)
HOLIDAYS = [{'date': '2027-01-01', 'name': '元日', 'weekend_sat': '2026-12-26'},
            {'date': '2027-01-11', 'name': '成人の日', 'weekend_sat': '2027-01-09'}]
SHARDS = {sat: f'{sat}-events-{SHARD_TAG}.json' for sat in NEW_WEEKS}

# Withdrawal approved by the user on 2026-12-14 (chat choice).
WD_ID = 'tamemap-20261226-nakano-tomocchao'
WD_WEEK = '2026-12-26'
WD_SHARD = '2026-12-26-events-non-ng-verified-only-20261117.json'
WD_URL = 'https://pc.tamemap.net/1311401/event/160639?locale=ja'
WD_REASON = ('掲載元のためまっぷが取得できず（HTTP403）、12/26開催を公式に確認し直せるページが他にないため、'
             '週送りで全件確認区分になる前に利用者の承認（2026-12-14）で掲載から外した。')

# --- immutable crawl receipts --------------------------------------------------------------
EVIDENCE_DIR = 'research/2026-12-14-source-evidence'
RUN_ID = 49233453824
PINNED_SHA256 = {
    'requests.json': '08a9c73a9e1babc6cb7b5cca4e945cf97913987294d68040a12f09fbae806b4a',
    'summary.json': '3d580bbdd2fda5ae19f995bc8754244a6be4b13e2893de98ba3405a1833c7b53',
    'plan.json': '5059283348dee82d5e69c794690c30a31b70891ecabc62da9f2b8cc5c8b23e5c',
}
KNOWN_FAILURES = [
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/calendar/2026-12?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/calendar/2027-01?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('explicit', 'tamemap_nakano', 'https://pc.tamemap.net/1311401/new_arrival?lat=35.7089745&lng=139.6630981&level=5000&locale=ja'),
    ('explicit', 'itabashi_times_event', 'https://itabashi-times.com/category/event'),
    ('explicit', 'itabashi_times_event', 'https://itabashi-times.com/category/event/page/2'),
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
    if sat in ('2026-12-26', '2027-01-09'):
        block['holiday_receipts'] = derive_holidays(requests)
    return block


def ward_note(ward):
    base = '2026-12-14実測: 週別検索3件と区公式トップの取得に成功。個別の掲載はイベント単位の公式確認済みのみ。'
    if ward == '中野区':
        return base + ' ただし必須参照元 tamemap_nakano の3URLはHTTP403で取得不能（checkedにはしない）。'
    if ward == '板橋区':
        return base + ' ただし必須参照元 itabashi_times_event の一覧2ページはHTTP403（失敗のまま記録）。'
    return base


def provenance(summary):
    return {
        'as_of_jst': '2026-12-14', 'mode': 'verified_week_rollover_20261214', 'base_data_production_sha': BASE,
        'retired_week_starts': list(RETIRED), 'new_week_starts': list(NEW_WEEKS),
        'scope_added_events': len(NEW_IDS),
        'evidence_workflow_run_id': RUN_ID, 'evidence_requests_sha256': PINNED_SHA256['requests.json'],
        'evidence_committed_copy': EVIDENCE_DIR + '/',
        'required_source_failures_observed': len(KNOWN_FAILURES),
        'unresolved_required_source_failures': len(KNOWN_FAILURES),
        'unverified_candidate_links': summary['candidate_links_unverified'],
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False, 'production_release_authorized_only_after_validation': True,
        'ward_week_search_receipts_checked': 414, 'withdrawn_event_ids': [WD_ID],
    }


# --- official-page evidence ----------------------------------------------------------------
def _page_text(path):
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    i = raw.find('<h1')
    raw = raw[i:] if 0 <= i < 20000 else raw
    raw = S.re.sub(r'<(script|style).*?</\1>', '', raw, flags=S.re.S)
    raw = S.re.sub(r'<br\s*/?>|</(p|li|tr|dt|dd|h\d|div|th|td|option)>', '\n', raw)
    return S.re.sub(r'\s+', '', S.html.unescape(S.re.sub(r'<[^>]+>', '', raw)))


def _whole_text(path):
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    raw = S.re.sub(r'<(script|style).*?</\1>', '', raw, flags=S.re.S)
    return S.re.sub(r'\s+', '', S.html.unescape(S.re.sub(r'<[^>]+>', '', raw)))


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')
SPECS_RAW = []
SAT = {'23': '2027-01-23'}


def D(d, e=None):
    e = e or d
    return (d, e, f'{int(d[5:7])}/{int(d[8:])}' + (f'〜{int(e[8:])}' if e != d else ''))


SAT23, SUN24, BOTH = D('2027-01-23'), D('2027-01-24'), D('2027-01-23', '2027-01-24')


def E(slug, ward, page, name, url, when, time, venue, price, desc, cats, io, req, note, quotes, overall, basis, reason,
      grades, why, strength, limit, img=''):
    date, end, period = when
    for q in quotes:
        if len(q) < 12:
            raise ValueError(f'{slug}: quote too short: {q}')
    SPECS_RAW.append({
        'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT['23'], 'ward': ward, 'page': f'{PAGE_PREFIX}{page}.html',
        'name': name, 'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue,
        'price': price, 'price_field': 'unknown' if '記載なし' in price else 'pass', 'image': img,
        'description': desc, 'categories': cats, 'indoor_outdoor': io,
        'reservation': {'required': req, 'note': note}, 'quotes': quotes,
        'overall': overall, 'basis': basis, 'child_activity': True, 'reason': f'{reason}。{name}（{period}）',
        'axes': {k: (g, r) for k, g, r in zip(AXES_ORDER, grades.split(), why)},
        'strengths': [strength], 'limitations': [limit], 'positive': ['official_date_confirmed', 'child_activity_confirmed'],
        'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'})


ADA = 'https://www.city.adachi.tokyo.jp'
SET = 'https://www.city.setagaya.lg.jp'
GAL = 'https://www.galaxcity.jp/future-creation-hall'
SEIBUTSUEN = '足立区生物園（元渕江公園内）'

# ---------------- 足立区 ----------------
E('adachi-nishiarai-kyogen', '足立区', 'kyogen', '歓喜の演Vol.25「狂言」遊びをせんとやPART18（西新井文化ホール）',
  ADA + '/bunka/galaxy/20270123kankikyougen.html', SAT23, '14:00開演（13:30開場）', '西新井文化ホール（足立区栗原一丁目3番1号）',
  '一般1,000円、高校生以下無料（窓口で無料券）',
  '区民公募の出演者による狂言と舞の上演。高校生以下は無料で、未就学児は保護者同伴で鑑賞できる。',
  ['伝統芸能', '鑑賞'], '屋内', True, '事前申込制（12月3日受付開始、窓口・インターネット・電話）。高校生以下は窓口で無料券を受け取る。',
  ['区民公募による狂言と舞の上演をします！', '2027年1月23日（土曜日）', '※未就学児は保護者同伴募集人', '◆一般：1,000円　◆高校生以下無料'],
  'B', 'unspecified', '高校生以下無料で狂言と舞を鑑賞できる',
  'B C B C B A B B', ['どなたでも（未就学児は保護者同伴）', '鑑賞が中心', '全年齢が対象', '開演時刻が決まった公演', '座って鑑賞', '高校生以下は無料', '事前の申込が必要', '親子で伝統芸能に触れられる'],
  '高校生以下無料で伝統芸能を鑑賞できる', '事前申込が必要な公演', 'https://www.city.adachi.tokyo.jp/images/78148/kankikyougen.jpg')
E('adachi-galaxcity-kamishibai', '足立区', 'kamishibai_galax', '紙芝居！おはなしたまてばこ（ギャラクシティ）',
  GAL + '/event/20270123-009377.html', SAT23, '14:00〜14:30', 'ギャラクシティ 地下2階 レクリエーションホール2', '無料',
  '紙芝居サークルによる読み語り。どなたでも参加でき、未就学児は保護者同伴。当日直接会場へ（定員30名）。',
  ['おはなし会'], '屋内', False, '当日直接会場へ（定員30名）。',
  ['楽しい紙芝居の読み語りを行います！', '2027年1月23日（土）', 'どなたでも（未就学児は保護者同伴）', '当日直接会場へ講師語り手：紙'],
  'A', 'child_program', '親子で紙芝居を楽しめる',
  'A B A B A A A A', ['どなたでも（未就学児は保護者同伴）', '読み語りを聞く', '幼児から楽しめる', '30分の催し', '屋内', '無料', '申込不要', '親子で楽しめる'],
  '無料・当日参加の紙芝居', '定員30名',
  'https://www.galaxcity.jp/future-creation-hall/assets_c/2026/07/97eacd619c97e261a1887d201da0d809d0be0523-thumb-976x550-17648.jpg')
E('adachi-galaxcity-oekaki-0123', '足立区', 'oekaki', 'おえかきタイム（ギャラクシティ・1月）',
  GAL + '/event/20270131-009401.html', BOTH, '9:30から17:00まで30分ごと8回', 'ギャラクシティ ホワイトあとりえ', '無料',
  '水性ペンで床やかべに自由におえかきできる。対象は2歳〜中学生。当日直接会場へ（各回20名）。',
  ['工作', 'あそび'], '屋内', False, '当日直接会場へ（各回20名）。',
  ['水性ペンで床やかべに自由におえかきができます。', '16日（土）～31日（日）', '2歳～中学生定員各20名料金', '当日直接会場へ注意事項※発熱'],
  'A', 'child_program', '床やかべに自由におえかきできる',
  'A A A A A A A A', ['2歳から中学生が対象', '自由に描く', '幼児から中学生', '30分ごとの回を選べる', '屋内', '無料', '申込不要', '幼児も遊べる'],
  '無料・申込不要で自由におえかきできる', '各回20名',
  'https://www.galaxcity.jp/future-creation-hall/assets_c/2026/04/ea7fb4231f743c5cc9cc8c9ee68265b8543553b1-thumb-700x395-16939.jpg')
E('adachi-galaxcity-gamecorner-0123', '足立区', 'game', 'ギャラクシティ ゲームコーナー（1月）',
  GAL + '/event/20270131-009386.html', BOTH, '9:00〜17:00', 'ギャラクシティ デジタルきゃんばす横', '無料',
  '中高生が作ったパソコンゲームで遊べるコーナー。どなたでも参加でき、未就学児は保護者同伴（4名ずつ入替制）。',
  ['ゲーム', '体験'], '屋内', False, '当日直接会場へ（4名の入替制）。',
  ['中高生が作成したゲームであそべます。', '2027年1月2日（土）～31日（日）', 'どなたでも（未就学児は保護者同伴）', '当日直接会場へ注意事項※発熱'],
  'B', 'unspecified', '中高生が作ったゲームで遊べる',
  'B A B A A A A B', ['どなたでも（未就学児は保護者同伴）', 'ゲームで遊ぶ', '全年齢が対象', '開館中いつでも', '屋内', '無料', '申込不要', '子ども同士や親子で遊べる'],
  '無料でいつでも立ち寄れる', '4名ずつの入替制',
  'https://www.galaxcity.jp/future-creation-hall/assets_c/2022/05/aa134ede42dda9b92b8d87765ab3ea54ad2669b6-thumb-975x550-7152.png')
E('adachi-seibutsuen-imokore', '足立区', 'imokore', '足立区生物園「いもむしコレクション」',
  ADA + '/k-iji/event/seibutsuen_imokore.html', BOTH, '9:30〜16:30（11月〜1月の開園時間）', SEIBUTSUEN,
  '無料（生物園の入園料が必要：高校生以上300円、小中学生150円、未就学児無料）',
  '20種類以上のいもむし（チョウ・ガの幼虫）の生体を展示し、自分の「推しイモ」を探せる企画展。申込不要。',
  ['展示', '生きもの'], '屋内', False, '事前の申し込みは不要。開催期間中に直接会場へ。',
  ['20種類以上のいもむし（チョウ・ガの幼虫）の生体を展示します。', 'あなたの「推しイモ」を見つけてみませんか。',
   '2026年11月18日（水曜日）から2027年1月31日（日曜日）', '事前の申し込みは不要です。'],
  'B', 'unspecified', '生きたいもむしを間近に観察できる企画展',
  'B B A A A B A B', ['どなたでも', '生体を観察する', '年齢制限なし', '開園時間内に自由に見学', '屋内展示', '入園料が必要（未就学児無料）', '申込不要', '親子で生きものを観察できる'],
  '申込不要で生体展示を観察できる', '生物園の入園料が必要')
E('adachi-kuwabukuro-donguri-craft', '足立区', 'donguri', '桑袋ビオトープ公園「ドングリクラフト」',
  ADA + '/k-iji/event/20261110kuwabukuro_donguri.html', BOTH, '9:30〜11:30／13:00〜15:30',
  '桑袋ビオトープ公園（足立区花畑八丁目2番2号）', '無料',
  'ドングリを使ってコマやネックレスを作るクラフト。3歳以上が対象で、就学前の子どもは保護者の参加が必要。申込不要で時間内随時受付。',
  ['工作', '自然'], '屋内', False, '事前申込不要。開催日当日、時間内随時受付。',
  ['11月から令和9年1月：ドングリを使ってコマやネックレスを作ります。', '※就学前の子どもは保護者の参加が必要です。', '開催日当日、時間内随時受け付けを行います。'],
  'A', 'age_eligible', 'ドングリでコマやネックレスを作れる',
  'B A A A A A A A', ['3歳以上なら誰でも参加可', 'ドングリで工作する', '3歳から参加できる', '時間内に随時参加できる', '屋内', '無料', '申込不要', '自然素材で工作を楽しめる'],
  '無料・申込不要でドングリ工作ができる', '月曜休園', ADA + '/images/70098/kuwabukuro3.jpg')

# ---------------- 杉並区 ----------------
E('suginami-museum-wazaiku', '杉並区', 'jitsuen', '昔の生活技術の実演（郷土博物館の古民家・わら細工）',
  'https://www.city.suginami.tokyo.jp/s113/event/28061.html', SUN24, '13:30〜15:30', '杉並区立郷土博物館 古民家（杉並区大宮1丁目20番8号）',
  '観覧料100円（中学生以下は無料）',
  '古民家の囲炉裏の火入れに合わせて、わら細工の実演を見られる。1月24日は唐辛子の魔除け（節分飾り）となわない。実演のみで体験はない。',
  ['伝統文化', '見学'], '屋内', False, '当日直接会場へ。',
  ['古民家で藁細工（わらざいく）の実演を行います。', '2027年1月24日（日曜日）', '（注）実演のみ。藁細工の体験ではありません。', '中学生以下、障害者手帳等を提示する方及び付き添いの方は無料'],
  'B', 'unspecified', '古民家で昔の暮らしの技を見られる',
  'B C B A A A A B', ['どなたでも', '実演を見る（体験はない）', '全年齢が対象', '時間内に自由に見学', '屋内の古民家', '中学生以下は無料', '申込不要', '昔の暮らしを親子で知れる'],
  '中学生以下無料で昔の生活技術を見られる', '実演のみで体験はできない', 'https://www.city.suginami.tokyo.jp/images/28061/jituenshashin.jpg')

# ---------------- 江戸川区 ----------------
E('edogawa-makkotei-kokedama', '江戸川区', 'kokedama', '一之江抹香亭「苔玉づくり講座」',
  'https://www.city.edogawa.tokyo.jp/event/makko0124.html', SUN24, '10:00の回／13:30の回', '一之江抹香亭（江戸川区一之江5丁目13番16号）',
  '1,000円',
  'ケヤキやカエデなどの苔玉を作る講座。小学生以下は保護者同伴で参加できる（各回10人・申込順）。',
  ['工作', '自然'], '屋内', True, '1月4日9時から電話で申込（各回10人・申込順）。',
  ['ケヤキやカエデなどの苔玉を作り、小さな緑の世界を楽しみませんか。', '2027年1月24日（日曜日）', '小学生以下は保護者同伴出演者', '2027年1月4日（月曜日）'],
  'B', 'age_eligible', '親子で苔玉づくりを体験できる',
  'B A B B A B B B', ['小学生以下は保護者同伴で参加可', '苔玉を作る', '子どもも参加できる', '時刻が決まった回', '屋内', '1,000円', '1月4日から電話申込', '植物に触れる工作ができる'],
  '親子で苔玉づくりができる', '定員各回10人・有料', 'https://www.city.edogawa.tokyo.jp/images/75682/kokedama.jpg')

# ---------------- 港区 ----------------
E('minato-boccia-class', '港区', 'boccia', '港区ボッチャ教室・大会（港区スポーツセンター）',
  'https://www.city.minato.tokyo.jp/kouhou/event/270124-bocchakyoshitsu.html', SUN24, '公式ページに時刻の記載なし',
  '港区スポーツセンター（みなとパーク芝浦5階）', '公式ページに料金の記載なし',
  '3歳以上ならだれでも参加できるボッチャの教室と大会。教室は当日直接会場へ。',
  ['スポーツ', '体験'], '屋内', False, '教室は当日直接会場へ。大会の部（2〜5人の20組）のみ事前申込・抽選（12月17日締切）。',
  ['3歳以上どなたでも開催場所港', '（1）定員なし（2）20組（', '（1）当日直接会場へ（2）1', '12月3日（木曜）から12月17日（木曜）に、電話で'],
  'B', 'age_eligible', '3歳以上ならだれでもボッチャを体験できる',
  'B A B B A unknown A B', ['3歳以上どなたでも', 'ボッチャをする', '3歳から参加できる', '当日参加できる', '屋内', '料金の記載がない', '教室は申込不要', '親子で同じ競技を楽しめる'],
  '3歳から親子で参加できる', '時刻と料金の記載がない', 'https://www.city.minato.tokyo.jp/images/183469/20261127134420.jpg')

# ---------------- 世田谷区 ----------------
E('setagaya-central-library-planetarium-winter', '世田谷区', 'planetarium', '世田谷区立中央図書館プラネタリウム（冬）',
  SET + '/02261/31787.html', BOTH, '11:00〜11:50（ちびっこタイム）／13:30〜14:30／15:30〜16:30',
  '世田谷区立中央図書館プラネタリウム（世田谷区弦巻3丁目16番8号）', '18歳以下は土日祝0円、19歳以上520円、小学生未満無料',
  '冬のプラネタリウム投影。午前は幼児から小学校低学年向けの「ちびっこタイム」。当日券は9時から販売。',
  ['プラネタリウム', '科学'], '屋内', False, '当日券を午前9時から販売。',
  ['幼児から小学校低学年を対象とする、こども向けの投影です。', '2026年12月5日（土曜日）から2027年1月31日（日曜日）', '18歳以下…【土日祝】0円', '午前9時から当日券販売開始'],
  'A', 'child_program', '幼児向けの回もあるプラネタリウム',
  'A B A B A A A A', ['幼児から小中学生が対象', '投影を鑑賞する', 'ちびっこタイムがある', '約1時間の回', '屋内', '18歳以下は土日祝無料', '当日券', '親子で星に親しめる'],
  '子どもは土日無料で見られる', '上映時刻が決まっている', SET + '/images/31787/2026schoolwinterchirashi.jpg')
E('setagaya-daita-minami-nonbiri', '世田谷区', 'nonbiri', '代田南児童館「どようのおやこのんびりひろば」',
  SET + '/03069/37511.html', SAT23, '10:30〜11:30', '代田南児童館', '無料',
  '0〜3歳の子どもと保護者のひろば。出入り自由で、ゆったり遊んだりおしゃべりしたりできる。',
  ['乳幼児', '児童館'], '屋内', False, '事前申込はなし。',
  ['0歳から3歳のお子さんとその保護者を対象にしたひろば活動です。', '2027年1月23日（土曜日）', '事前申し込みはありません。お気軽にどうぞ。'],
  'A', 'child_program', '乳幼児親子がゆったり過ごせる',
  'A B A A A A A A', ['0〜3歳の親子向け', '自由に遊ぶ', '0歳から3歳', '出入り自由', '屋内', '無料', '申込不要', '親子でゆっくりできる'],
  '無料・出入り自由の乳幼児ひろば', '対象は0〜3歳')
E('setagaya-daita-minami-pottery', '世田谷区', 'yakimono', '代田南児童館つくってだいなん「やきもので小鉢をつくってみよう」',
  SET + '/03069/37498.html', SAT23, '10:00〜（作業60〜90分程度）', '代田南児童館2階工作室', '無料',
  '粘土でオリジナルの小鉢を作る。対象は小学1年生から中高生世代（各回6名）。参加する本人が児童館で申し込む。',
  ['工作'], '屋内', True, '1月9日15:30から児童館で本人が申込（先着順。申込時点で定員を超えた場合は抽選＝超過時抽選。締切日の記載なし）。',
  ['粘土を使用して、オリジナルの小鉢を作ります。', '第5回1月23日午前10時から。', '小学1年生から中高生世代。', '1月9日(土曜日)午後3時30分から受付開始。'],
  'B', 'age_eligible', '粘土で自分の小鉢を作れる',
  'B A B C B A C B', ['小学生から中高生世代が対象', '粘土で作る', '小学生以上', '作業は60〜90分', '児童館で本人が申込', '無料', '定員各回6名', '作品づくりを体験できる'],
  '無料でやきもの体験ができる', '定員6名・本人が来館して申込')
E('setagaya-kitami-mochitsuki', '世田谷区', 'mochi', '喜多見児童館 こどももちつき会',
  SET + '/03077/37516.html', SUN24, '11:00〜13:00', '喜多見児童館', 'おもち券1枚100円',
  'もちつきの実演や体験、おもちの販売、太鼓演奏がある児童館の行事。対象は幼児親子、小学生、中高生世代。',
  ['季節行事', '児童館'], '', True, '前売り券は1月13日〜23日に先着300枚。当日券もあり（100枚程度）。こどもには無料引換券を1月13日〜17日に配布。',
  ['もちつき実演や体験、おもちの販売、太鼓演奏などがあるよ。', '2027年1月24日（日曜日）', '幼児親子、小学生、中高生世代', '当日券はだれでも購入できます(100枚程度)。'],
  'A', 'child_program', '親子でもちつきを体験できる',
  'A A A A B A B A', ['幼児親子・小中高生が対象', 'もちつきを体験する', '幼児から参加できる', '時間内に参加', '屋内外の記載がない', '1枚100円', '券の前売りあり', '季節の行事を親子で楽しめる'],
  '安価にもちつき体験ができる', 'おもち券の数に限りがある', SET + '/images/37516/motituki.jpg')

# ---------------- 練馬区 ----------------
E('nerima-neritama-festival', '練馬区', 'neritama', 'ねりたままつり（ねりま事業所の施設公開まつり）',
  'https://www.nerimakanko.jp/event/detail.php?event_id=e000003000', SAT23, '10:00〜14:00', 'ねりま事業所（練馬区豊玉中4-10-6）', '入場無料',
  '福祉事業所の施設公開まつり。喫茶コーナー、ゲームコーナー、自主生産品の販売、キッチンカーがある。',
  ['まつり'], '', False, '申込の記載はない（入場無料）。',
  ['社会福祉法人　未来・ねりま　ねりま事業所の施設公開まつりです。', '2027年1月23日（土）', '喫茶店（軽食・カフェメニュー）、ゲームコーナー、自主生産品販売。'],
  'B', 'unspecified', 'ゲームコーナーもある地域のまつり',
  'B B B A A A A B', ['子ども・家族の区分で掲載', 'ゲームや買い物を楽しむ', '全年齢が対象', '時間内に自由に参加', '立ち寄りやすい', '入場無料', '申込の記載がない', '地域のまつりを親子で楽しめる'],
  '入場無料で気軽に立ち寄れる', '子ども向け内容はゲームコーナーが中心', 'https://www.nerimakanko.jp/img_data/e000003000.jpg?1796085084')
E('nerima-nakazato-yacho-0123', '練馬区', 'yacho', 'じっくり観察！ねりまの野鳥（中里郷土の森緑地）',
  'https://www.nerimakanko.jp/event/detail.php?event_id=e000003030', BOTH, '9:00〜16:30', '練馬区立中里郷土の森緑地（大泉町1-51-2）', '無料',
  '身近な野鳥の展示と参加型企画。鳥を観察してカードを集めると景品などがもらえる。',
  ['自然', '展示'], '', False, '申込の記載はない。',
  ['毎年人気の参加型企画では、鳥を観察して、カードを集めると景品', '2026年12月2日（水）から2027年3月1日（月）', '開園時間：9時から16時30分'],
  'B', 'unspecified', '野鳥を観察してカードを集める参加型企画',
  'B A B A B A A B', ['子ども・家族の区分で掲載', '観察してカードを集める', '全年齢が対象', '開園時間内に自由', '屋外の観察を含む', '無料', '申込の記載がない', '親子で自然観察ができる'],
  '無料で野鳥観察を楽しめる', '屋外観察は天候の影響を受ける', 'https://www.nerimakanko.jp/img_data/e000003030.png?1795999519')

# ---------------- 目黒区 ----------------
E('meguro-museum-kodomo-ten-0123', '目黒区', 'kodomoten', 'めぐろの子どもたち展（目黒区美術館）',
  'https://www.city.meguro.tokyo.jp/kyouikushidou/event/r8rengoutenrankai.html', BOTH, '10:00〜18:00（入館は17:30まで）', '目黒区美術館（目黒区目黒二丁目4番36号）', '無料',
  '区立の幼稚園・こども園、小中学校の子どもたちの作品を展示する。',
  ['展示', 'アート'], '屋内', False, '申込の記載はない。',
  ['区立幼稚園・こども園、小学校・中学校の子どもたちの', '2027年1月31日（日曜日）', '午前10時から午後6時まで（入館は午後5時30分まで）', '観覧料は無料です。お問い合わ'],
  'B', 'unspecified', '子どもたちの作品を鑑賞できる展覧会',
  'B C B A A A A B', ['どなたでも', '作品を鑑賞する', '全年齢が対象', '開館時間内に自由', '屋内展示', '無料', '申込不要', '同世代の作品を親子で見られる'],
  '無料で子どもの作品展を鑑賞できる', '鑑賞が中心', 'https://www.city.meguro.tokyo.jp/images/21518/rentenchirashi.png')

# ---------------- 江東区 ----------------
E('koto-mizunokagaku-kamishibai-0123', '江東区', 'drop', '東京都水の科学館 紙芝居「ドロップちゃんの大冒険」',
  'https://www.mizunokagaku.jp/event/270123_kamishibai_drop/', SAT23, '①11:00〜 ②13:30〜', '東京都水の科学館 1F オリエンテーションルーム', '公式ページに料金の記載なし',
  '水の大循環を物語で学ぶ紙芝居。小学生以下が対象で保護者同伴。各回1時間前から整理券を配布（各回50名）。',
  ['おはなし会', '科学'], '屋内', False, '予約なし。各回1時間前から先着順で整理券を配布。',
  ['水の科学館スタッフによる紙芝居！', '2027年1月23日(土)', '小学生以下のお子様会場：1F', 'ご予約は承っておりません。'],
  'A', 'child_program', '小学生以下向けの紙芝居',
  'A B A B A unknown B A', ['小学生以下が対象', '紙芝居を見る', '幼児・小学生', '短時間の回', '屋内', '料金の記載がない', '整理券が必要', '水の仕組みを親子で学べる'],
  '子ども向けの紙芝居で水を学べる', '整理券が先着順',
  'https://www.mizunokagaku.jp/wp/wp-content/uploads/2025/06/ドロップちゃんの大冒険.png')

# ---------------- 渋谷区 ----------------
E('shibuya-hachilabo-self-standing-robot', '渋谷区', 'hachilabo', 'ハチラボ ワークショップ「自立するロボットを作ろう」',
  'https://shibu-cul.jp/event/54486', SAT23, '①10:30〜12:00 ②13:30〜15:00（各回90分）', 'こども科学センター・ハチラボ（渋谷区文化総合センター大和田）', '無料',
  '自立するロボットを作る科学ワークショップ。推奨年齢は小1〜小6（小2以下は保護者同伴）、各回12名。',
  ['科学', '工作'], '屋内', True, '抽選。申込は12月28日〜1月6日（締切1月6日）、当落連絡は1月9日。',
  ['「自立するロボットを作ろう」', '小1～小6（小2以下は保護者同伴）', '募集期間：12月28日（月）0:00～1月6日（水）23:59'],
  'A', 'child_program', '小学生がロボットづくりを体験できる',
  'A A A C B A C A', ['小学生が対象', 'ロボットを作る', '小1〜小6', '90分の講座', '事前の抽選申込', '無料', '抽選・締切1月6日', '科学工作を体験できる'],
  '無料でロボットづくりを体験できる', '抽選で定員各回12名')
E('shibuya-hachilabo-jewel-scoop', '渋谷区', 'hachilabo', 'ハチラボ ひらめきワークショップ「宝石すくい」',
  'https://shibu-cul.jp/event/54486', BOTH, '土日祝 11:30／13:30／15:00（各回20分）', 'こども科学センター・ハチラボ ひらめき工房', '無料',
  '未就学児から参加できる短時間の工作ワークショップ。小3以下は保護者同伴、各回4名。',
  ['科学', '工作'], '屋内', True, '開催日の1週間前0:00から先着順で申込。',
  ['「宝石すくい」●開催期間：1', '1月19日（火）～1月31日（日）', '未就学児は保護者と作成）●定'],
  'A', 'child_program', '未就学児から参加できる工作',
  'A A A B B A B A', ['未就学児から', '作って遊ぶ', '未就学児〜小学生', '20分の回', '事前の先着申込', '無料', '1週間前から先着', '短時間で楽しめる'],
  '無料・20分で気軽に工作できる', '各回4名の先着順')

# ---------------- 武蔵野市 ----------------
E('musashino-inokashira-eto-quiz-0123', '武蔵野市', 'eto', '井の頭自然文化園 干支クイズラリー',
  'https://www.tokyo-zoo.net/inokashira/news/14087/index.html', BOTH, '開園時間内', '井の頭自然文化園', '入園料の記載なし（このページ）',
  '未年にちなみ、園内のスポットをめぐりながらヒツジや動物を学ぶクイズラリー。',
  ['動物園', 'クイズ'], '屋外', False, '動物園正門先広場で用紙を配布。',
  ['ヒツジの体つきなどの特徴にちなんだクイズラリーです。', '2027年1月2日（土）～2月14日（日）', '動物園（本園）正門先広場'],
  'B', 'unspecified', '園内をめぐって動物を学ぶクイズラリー',
  'B A B A B unknown A B', ['対象の記載はない', 'クイズに答えて歩く', '年齢の指定はない', '開園時間内に自由', '屋外を歩く', '入園料の記載がない', '申込不要', '親子で動物を観察できる'],
  '自分のペースで参加できる', '入園料はこのページに記載がない')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
HELD = {
    'brillante-winter-concert': '公式が「子ども向けのプログラムではございません」と明記。',
    'resident-only': '荒川リサイクルセンター工房、港区の茶の湯体験は区内在住等に限定。',
    'closed-or-adult': '杉並の合気道・親子体操・日本舞踊は申込締切後、囲炉裏当番は成人向け。',
}
REVERIFY = {
    'tamemap-20261227-nakano-family-rhythm': ('2026-12-26', 'resv12',
        'https://nakano-hiromatimirai.resv.jp/reserve/get_timetable_pc.php?view_mode=month&view_list=1&relation_mp=1&cur_year=2026&cur_month=12&cur_day=1&cur_mp_id=0&cur_staff_id=0&pager_current=1',
        ['26/12/27(日)9:50-ファミリーリトミック①12月', '26/12/27(日)10:50-ファミリーリトミック②12月']),
    'tamemap-20261227-nakano-mama-hot-kitchen': ('2026-12-26', 'mamahot', 'https://nakanoshakyo.com/nakanoinfo/result/?did=13971',
        ['毎月第4日曜日11:30～14:00（売り切れ終了）', '子ども無料（18歳以下、高校3年生まで）、大人300円']),
}
REVERIFY_NOTE = {
    'tamemap-20261227-nakano-family-rhythm': '2026-12-14 週送りで全件確認区分へ移るため、公式予約表で12/27の実施を再確認。',
    'tamemap-20261227-nakano-mama-hot-kitchen': ('2026-12-14 公式の「毎月第4日曜日」の案内（12/27は第4日曜）と以前の掲載情報を根拠に、'
                                                '利用者の承認で確認済み扱いにした。12/27開催を明記した公式ページは確認していない。'),
}


def reverify_evidence(pages_dir):
    out = {}
    for eid, (week, page, url, quotes) in REVERIFY.items():
        text = _whole_text(pathlib.Path(pages_dir) / f'{PAGE_PREFIX}{page}.html')
        ev = []
        for q in quotes:
            if S._strip(q) not in text:
                raise ValueError(f'{eid}: re-verification quote not found in committed official page: {q}')
            ev.append({'url': url, 'quote': q, 'checked_at': CHECKED,
                       'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                       'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                       'description': '2026-12-14 週送り時の再確認（公式ページをHTTP200で取得し不変保存）。'})
        out[eid] = (week, url, ev)
    return out


def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': '公式ページ（2026-12-14にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。'})
    return out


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
            'image': s.get('image', ''), 'period': s['period'], 'date_start': s['date'], 'date_end': s['end'], 'time': s['time'],
            'venue': s['venue'], 'price': s['price'], 'description': s['description'], 'categories': s['categories'],
            'indoor_outdoor': s['indoor_outdoor'], 'reservation': s['reservation'], 'family_fit': fit,
            'audit': {'checked_on': CHECKED, 'calendar_index_url': None, 'source_claim': 'verified',
                      'global_23_ward_source_audit_complete': False},
        }
        ver = {'id': s['id'], 'status': 'verified', 'source': s['url'], 'source_kind': 'public_official', 'verified_on': CHECKED,
               'fields': {'name': 'pass', 'date': 'pass', 'venue': 'pass', 'time': 'unknown' if '記載なし' in s['time'] else 'pass',
                          'price': s['price_field'],
                          'reservation': 'pass' if s['reservation']['required'] is not None else 'unknown', 'official_url': 'pass'},
               'corrections': {}, 'note': NOTE_AUDIT, 'evidence': ev}
        dec = {'candidate_id': s['id'], 'name': s['name'], 'ward': s['ward'], 'decision': 'published', 'family_fit': fit,
               'positive_signals': s['positive'], 'negative_signals': ['global_source_audit_pending'],
               'hard_exclusion': None, 'exclusion_type': None, 'primary_reason_code': 'family_value_high',
               'reason_codes': ['family_value_high'], 'reasons': [s['reason']],
               'evidence': [{'url': s['url'], 'basis': '2026-12-14 official individual event page (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': '',
               'discovery_sources': [{'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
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
                      'note': '多摩拡張（v1.41）。2026-12-14 公式個別ページ確認済みのみ掲載。'})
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
        'mode': 'verified_january_rollover_20261214', 'prompt': template_run['prompt'],
        'source_data': {'week_file': f'{sat}.json', 'verification_file': f'{sat}-verification.json',
                        'decision_file': f'{sat}-decisions.json'},
        'candidate_evidence': {'source_shards': [SHARDS[sat]], 'baseline_data_production_sha': BASE,
                               'pages_committed_at': 'research/2026-11-20-thin-wards/pages/'},
        'discovery_evidence': {'wards_total': 23, 'wards_fully_checked_this_run': 23,
                               'required_sources_total': len({x['source_id'] for x in block['required_sources'] if x.get('required')}),
                               'required_sources_fully_checked_this_run': len(
                                   {x['source_id'] for x in block['required_sources'] if x.get('required')} -
                                   {x['source_id'] for x in block['required_sources'] if x.get('status') != 'checked'}),
                               'evidence_ref': 'rollover_evidence_20261214'},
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
        'rollover_evidence_20261214': block,
        'lead75_addition_20261121': {'kind': 'week_rollover_individually_verified_official_events',
                                     'added_ids': [i[0]['id'] for i in items], 'held_not_published': sorted(HELD),
                                     'base_data_production_sha': BASE, 'global_source_audit_complete': False},
    }
    S.jdump(d / f'{sat}-run.json', run)


def withdraw(d):
    rows = S.jload(d / WD_SHARD)
    if sum(1 for r in rows if r.get('id') == WD_ID) != 1:
        raise ValueError('withdrawal target not found')
    S.jdump(d / WD_SHARD, [r for r in rows if r.get('id') != WD_ID])
    w = S.jload(d / f'{WD_WEEK}.json')
    c = w['coverage']
    c['published_count'] -= 1
    c['excluded_count'] = (c.get('excluded_count') or 0) + 1
    for row in c['wards']:
        if row['ward'] == '中野区':
            row['published_count'] -= 1
            row['note'] = (row.get('note') or '') + ' 2026-12-14 公式確認できない1件を利用者の承認で掲載から外した（決定記録あり）。'
    S.jdump(d / f'{WD_WEEK}.json', w)
    v = S.jload(d / f'{WD_WEEK}-verification.json')
    gone = [e for e in v['events'] if e.get('id') == WD_ID]
    if len(gone) != 1 or gone[0].get('status') != 'announced':
        raise ValueError('withdrawal verification row unexpected')
    v['events'] = [e for e in v['events'] if e.get('id') != WD_ID]
    v['summary'] = dict(v['summary'], total=v['summary']['total'] - 1, announced=v['summary']['announced'] - 1)
    S.jdump(d / f'{WD_WEEK}-verification.json', v)
    dec = S.jload(d / f'{WD_WEEK}-decisions.json')
    seen = 0
    for row in dec['decisions']:
        if row.get('candidate_id') != WD_ID:
            continue
        seen += 1
        row['decision'] = 'excluded'
        row['exclusion_type'] = 'hard'
        row['hard_exclusion'] = 'no_official_basis'
        row['reasons'] = [WD_REASON]
        row['reason_codes'] = ['no_official_basis']
        row['primary_reason_code'] = 'no_official_basis'
        row['negative_signals'] = ['no_official_basis']
        row['evidence'] = [{'url': WD_URL, 'kind': 'official_event_page', 'checked_at': CHECKED,
                            'note': '取得はHTTP403。確認できないことの記録であり、中止の確認ではない。'}]
        fit = row['family_fit']
        fit['overall'] = fit['grade'] = 'D'
        fit['reason'] = WD_REASON
        row.pop('override_reason', None)
    if seen != 1:
        raise ValueError('withdrawal decision row missing')
    s = dec['summary']
    codes = dict(s.get('reason_counts') or {})
    codes['no_official_basis'] = codes.get('no_official_basis', 0) + 1
    dec['summary'] = dict(s, published=s['published'] - 1, excluded=s['excluded'] + 1,
                          hard_excluded=(s.get('hard_excluded') or 0) + 1, reason_counts=codes)
    S.jdump(d / f'{WD_WEEK}-decisions.json', dec)
    run = S.jload(d / f'{WD_WEEK}-run.json')
    rs = dict(run['summary'])
    rs.update(published=rs['published'] - 1, excluded=rs['excluded'] + 1, announced=rs['announced'] - 1)
    run['summary'] = rs
    S.jdump(d / f'{WD_WEEK}-run.json', run)


def build(data_dir, pages_dir, evidence_dir):
    d = pathlib.Path(data_dir)
    check_pins(evidence_dir)
    requests = S.jload(pathlib.Path(evidence_dir) / 'requests.json')
    summary = S.jload(pathlib.Path(evidence_dir) / 'summary.json')
    check_failure_ledger(requests)
    derived = derive(pages_dir)
    rever = reverify_evidence(pages_dir)
    m = S.jload(d / 'manifest.json')
    template_run = S.jload(d / '2026-12-26-run.json')
    counts = {w['sat']: w['count'] for w in m['weekends']}
    # Carried weeks: tier/horizon, receipt block, carried-announcement re-verification.
    for sat, idx, tier in TARGETS:
        if sat not in CARRIED:
            continue
        w = S.jload(d / f'{sat}.json')
        w['horizon_index'], w['publication_tier'] = idx, tier
        S.jdump(d / f'{sat}.json', w)
        run = S.jload(d / f'{sat}-run.json')
        run['horizon_index'], run['publication_tier'] = idx, tier
        run['rollover_evidence_20261214'] = derive_block(requests, summary, sat)
        up = [eid for eid, (wk, _, _) in rever.items() if wk == sat]
        if up:
            v = S.jload(d / f'{sat}-verification.json')
            for row in v['events']:
                if row['id'] in up:
                    _, url, ev = rever[row['id']]
                    row['status'] = 'verified'
                    row['note'] = (row.get('note') or '') + ' ' + REVERIFY_NOTE[row['id']]
                    row['evidence'] = list(row.get('evidence') or []) + ev
                    row['reverified_on'] = CHECKED
                    row['reverification_source'] = url
            v['summary'] = dict(v['summary'], verified=v['summary']['verified'] + len(up),
                                announced=v['summary']['announced'] - len(up))
            S.jdump(d / f'{sat}-verification.json', v)
            run['summary'] = dict(run['summary'], verified=run['summary']['verified'] + len(up),
                                  announced=run['summary']['announced'] - len(up))
            run['carried_announcements_reverified_20261214'] = sorted(up)
        S.jdump(d / f'{sat}-run.json', run)
    for sat, idx, tier in TARGETS:
        if sat in NEW_WEEKS:
            build_new_week(d, sat, idx, tier, derived.get(sat, []), derive_block(requests, summary, sat), template_run)
            counts[sat] = len(derived.get(sat, []))
    withdraw(d)
    counts[WD_WEEK] -= 1
    weekends = []
    for sat, idx, tier in TARGETS:
        lab, sun = label(sat)
        weekends.append({'sat': sat, 'sun': sun, 'label': lab, 'file': f'{sat}.json', 'count': counts[sat],
                         'horizon_index': idx, 'publication_tier': tier})
    m['weekends'] = weekends
    m['default'] = TARGETS[0][0]
    m['holidays'] = HOLIDAYS
    m['previous_current_rollover_20261108'] = m.get('previous_current_rollover')
    m['previous_current_rollover'] = m.get('current_rollover')
    m['current_rollover'] = provenance(summary)
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    total = sum(counts[s] for s, _, _ in TARGETS)
    h['history'].append(dict({
        'run_id': 'lead75-week-rollover-20261214', 'run_type': 'manual_verified_lead75_week_rollover',
        'status': 'verified_subset_publication', 'executed_at': GENERATED,
        'target_weekends': [s for s, _, _ in TARGETS],
        'prior_active_week_records': PRIOR_RECORDS, 'candidate_active_week_records': total,
        'added_weekly_records': len(NEW_IDS), 'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'carried_announcements_reverified': sorted(REVERIFY),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'excluded_decisions_recorded': [WD_ID],
        'note': '6週間の表示期間を12/19〜1/23へ1週送り、1/23週を追加。退役週(12/12)のファイルは保持。ともっちゃお(12/26)は利用者の承認で決定記録付きで掲載から外した。',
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
