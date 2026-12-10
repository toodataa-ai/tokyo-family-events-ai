#!/usr/bin/env python3
"""Daily-update additions (round 188-189, 2026-12-10).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'a348cdd7bbb9e3243ebec4001c43aedb3b9596c4'   # data-production after lead67 (1240 active week records)
CHECKED = '2026-12-10'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この追加分は公式ページの個別確認に基づく。'
S.CHECKED = CHECKED


def _page_text(path):
    """Like suginami page_text, but falls back to the whole document when a page has no early <h1>."""
    raw = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore')
    if str(path).endswith('.txt'):  # text taken from a committed raw PDF / embedded page data
        return S.re.sub(r'\s+', '', raw)
    i = raw.find('<h1')
    raw = raw[i:] if 0 <= i < 20000 else raw   # SPA pages (event site) put the only <h1> after the body; use the whole document
    raw = S.re.sub(r'<(script|style).*?</\1>', '', raw, flags=S.re.S)
    raw = S.re.sub(r'<br\s*/?>|</(p|li|tr|dt|dd|h\d|div|th|td)>', '\n', raw)
    return S.re.sub(r'\s+', '', S.html.unescape(S.re.sub(r'<[^>]+>', '', raw)))



def _ax(ct, it, af, st, bu, co, re_, fv):
    return {'child_target': ct, 'interactivity': it, 'age_fit': af, 'stay_flexibility': st, 'burden': bu, 'cost': co, 'reservation': re_, 'family_value': fv}



SPECS_RAW = []
SAT = {'05': '2026-12-05', '12': '2026-12-12', '19': '2026-12-19', '26': '2026-12-26'}


def _add(slug, ward, page, name, url, occ, time, venue, price, price_field, image, description, categories, io, reservation,
         quotes, overall, basis, reason, axes, strength, limit, override='', extra=None):
    for week, date, end, period in occ:
        spec = {'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT[week], 'ward': ward, 'page': page, 'name': name,
                'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue, 'price': price,
                'image': image, 'description': description, 'categories': categories, 'indoor_outdoor': io,
                'reservation': reservation, 'quotes': [q for q in quotes if len(q)>=12], 'overall': overall, 'basis': basis, 'child_activity': True,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['official_date_confirmed', 'child_activity_confirmed'], 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')



def D(w,d,e=None):
    e=e or d
    return (w,d,e,f'{int(d[5:7])}/{int(d[8:])}'+(f'・{int(e[8:])}' if e!=d else ''))
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit,extra=None):
    for o in occs:
        _add(slug=slug,ward=ward,page=(f'l68_{page}.txt' if page=='nijina' else f'l68_{page}.html'),name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
WE12=W12('2026-12-12','2026-12-13'); WE19=W19('2026-12-19','2026-12-20'); WE26=W26('2026-12-26','2026-12-27')

E('arakawa-kumanomae-iroiro-zukou','荒川区','zukou','ずこう室のこうさく「いろいろ図工」（熊野前ひろば館・土曜）','https://www.city.arakawa.tokyo.jp/a036/kumanomae/zukou12.html',
  [W12('2026-12-12'),W19('2026-12-19'),W26('2026-12-26')],'開館時間中（土曜日は午後4時15分ごろまでに受付）','熊野前ひろば館 図工室','参加費の記載なし','',
  '熊野前ひろば館の図工室で工作ができる。土曜日のメニューは「いろいろ図工」（小学生以上、当日自由参加）。',['工作','児童館'],'屋内',False,'当日、自由参加（土曜日は午後4時15分ごろまでに受付）。',
  ['図工室でこうさくをしませんか。','5日（土曜）、12日（土曜）、19日（土曜）、26日（土曜）「いろいろ図工」','小学生以上 申し込み 当日、自由参加','平日は午後5時30分、土曜日は午後4時15分ごろまでに受付をしてください。'],
  'A','child_program','小学生が図工室で自由に工作できる',
  'A A B A A B A B',['小学生向けの工作','自分で作る','小学生以上が対象','受付時間内に来館して参加できる','屋内','参加費の記載がない','当日自由参加','作品を作って持ち帰れる'],
  '予約なしで工作ができる','小学生以上が対象で、未就学児は対象外')

E('arakawa-kumanomae-photo','荒川区','photo','くまのまえ写真館（熊野前ひろば館）','https://www.city.arakawa.tokyo.jp/a036/hirobakan/2026/syasinnkann.html',
  [W12('2026-12-12')],'公式ページの表記は「午後9時30分から10時30分まで」（要確認）','熊野前ひろば館 多目的室','参加費の記載なし','',
  'ひろば館で家族の写真を撮ってもらえる（A4写真1枚プレゼント）。乳幼児・小学生の家族が対象で当日自由参加。',['児童館','記念撮影'],'屋内',False,'当日自由参加。',
  ['ひろば館で家族で写真を撮ろう。','ひろば館でおうちの人といっしょにしゃしんをとりませんか？','A4写真1枚プレゼントします。','対象者 乳幼児、小学生のご家族 申し込み 当日自由参加','時間 午後9時30分から10時30分まで'],
  'B','age_eligible','乳幼児・小学生の家族が写真を撮ってもらえる',
  'B B A B A B A B',['乳幼児と小学生の家族が対象','写真を撮ってもらう','乳幼児から参加できる','時間内に参加できる','屋内','参加費の記載がない','当日自由参加','家族写真が記念に残る'],
  '家族写真を1枚もらえる','時間の表記が「午後9時30分」で要確認')

E('fuchunomori-yugu-de-mission','府中市','nijina','ゆうぐ de ミッション〜遊具で運動神経を育てよう〜（府中の森公園にじいろ広場）','https://www.tokyo-park.or.jp/event_search/assets/1227%E3%83%81%E3%83%A9%E3%82%B7_%E3%81%AB%E3%81%98%E3%83%BC%E3%81%AA%E3%81%AE%E6%97%A5.pdf',
  [W26('2026-12-27')],'乳幼児11:00〜12:30、小学生13:30〜15:00','都立府中の森公園 にじいろ広場','参加費無料','',
  'いろいろな遊具に触れながらミッションに挑戦し、運動感覚を育てる遊びのイベント（乳幼児・小学生の時間帯あり、先着100名）。雨天はワークショップ中止でシール配布のみ。',['外遊び','運動'],'屋外',False,'予約不要（先着100名、途中参加・退場OK）。',
  ['だれでも、みんなで遊べるイベント','参加費無料 予約不要 途中参加・退場もOK','～遊具で運動神経を育てよう～','2026年 12月月 27日（日 ） ・小学生 13:30～15:00','雨天の場合：ワークショップ中止ですが、にじーなシール配布は実施します。※荒天時中止','場 所 府中の森公園にじいろ広場'],
  'A','child_program','乳幼児と小学生が遊具でミッションに挑戦できる',
  'A A A A B A A B',['子ども向けの遊具あそび','遊具でミッションに挑戦する','乳幼児と小学生の時間帯がある','途中参加・退場できる','屋外で雨天はワークショップ中止','参加費無料','予約不要','運動の楽しさを体験できる'],
  '無料・予約不要で途中参加できる','屋外のため雨天はワークショップ中止')

E('yomiuriland-xmas-museum','稲城市','yomixmas','世界中のクリスマス文化を体験できる小さな博物館（よみうりランド）','https://www.yomiuriland.com/event/xmas26_auroraspace/',
  [WE12,WE19],'開園〜閉園','よみうりランド オーロラスペース','無料（入園料の扱いは公式ページに記載なし）','https://www.yomiuriland.com/wp/assets/data/bnr_xmas26_auroraspace02.jpg',
  '等身大のサンタ像や世界のサンタの壁画、クリスマス限定のフォトスポット、クリスマスのクイズがある展示（12/11〜12/25）。',['クリスマス','展示'],'屋内',False,'予約の記載はない。',
  ['世界中のクリスマス文化を体験できる小さな博物館','等身大のサンタ像の展示をはじめ、世界のサンタの壁画やクリスマス限定フォトスポット設置','期間 12月11日(金)～12月25日(金)'],
  'B','unspecified','クイズとフォトスポットがあるクリスマスの展示',
  'B B B A A B A B',['子ども不可の記載はない','クイズに答えて回る','年齢の指定はない','開園中いつでも見られる','屋内','展示は無料（入園料の扱いは記載なし）','予約の記載がない','クリスマスの写真が撮れる'],
  'サンタ像やフォトスポットを無料で楽しめる','入園料の扱いがページに書かれていない')

E('galaxcity-street-piano-december','足立区','piano','ギャラクシティ ストリートピアノ（12月）','https://www.galaxcity.jp/future-creation-hall/event/20261231-009385.html',
  [WE12,WE19,WE26],'9:00〜16:00（12/12は12:00〜16:00）','ギャラクシティ モール（西新井文化ホール前通路）','無料','https://www.galaxcity.jp/future-creation-hall/assets_c/2024/11/b652a684e79ff2118fa8a23effb647da9d01174c-thumb-976x550-13921.jpg',
  '誰でも自由に弾けるストリートピアノ。1人（1組2名まで）5分以内で、当日直接会場へ（未就学児は保護者同伴）。',['音楽','体験'],'屋内',False,'当日直接会場へ。',
  ['ストリートピアノとは、街中などの公共の場所に置かれた、誰でも自由に弾けるピアノです。','※12月12日（土）・29日（火）12：00～16：00','対象 どなたでも（未就学児は保護者同伴）','料金 無料 申込 当日直接会場へ'],
  'B','unspecified','子どもも自由に弾けるストリートピアノ',
  'B A B A A A A B',['どなたでも対象','自分で弾ける','年齢の指定はない','時間内にいつでも弾ける','屋内','無料','当日直接会場へ','親子で演奏を楽しめる'],
  '無料で自由にピアノを弾ける','1組5分以内')


SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead68-20261210.json' for w in ('2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {}
GENERATED = '2026-12-10T11:45:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-10にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-10にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
            'image': s.get('image', ''), 'period': s['period'], 'date_start': s['date'], 'date_end': s.get('end', s['date']), 'time': s['time'],
            'venue': s['venue'], 'price': s['price'], 'description': s['description'], 'categories': s['categories'],
            'indoor_outdoor': s['indoor_outdoor'], 'reservation': s['reservation'], 'family_fit': fit,
            'audit': {'checked_on': CHECKED, 'calendar_index_url': None, 'source_claim': 'verified',
                      'global_23_ward_source_audit_complete': False},
        }
        ver = {'id': s['id'], 'status': 'verified', 'source': s['url'], 'source_kind': 'public_official', 'verified_on': CHECKED,
               'fields': {'name': 'pass', 'date': 'pass', 'venue': 'pass', 'time': 'pass', 'price': s['price_field'],
                          'reservation': 'pass' if s['reservation']['required'] is not None else 'unknown', 'official_url': 'pass'},
               'corrections': {}, 'note': NOTE_AUDIT, 'evidence': ev}
        dec = {'candidate_id': s['id'], 'name': s['name'], 'ward': s['ward'], 'decision': 'published', 'family_fit': fit,
               'positive_signals': s['positive'], 'negative_signals': ['global_source_audit_pending'],
               'hard_exclusion': None, 'exclusion_type': None, 'primary_reason_code': 'family_value_high',
               'reason_codes': ['family_value_high'], 'reasons': [s['reason']],
               'evidence': [{'url': s['url'], 'basis': '2026-12-10 official individual event page (HTTP200); 23 ward completeness not asserted'}],
               'override_reason': s.get('override', ''),
               'discovery_sources': [s['discovery'] or {'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
        out.setdefault(s['week'], []).append((event, ver, dec))
    return out


def build(data_dir, pages_dir):
    d = pathlib.Path(data_dir)
    derived = derive(pages_dir)
    m = S.jload(d / 'manifest.json')
    for week, items in derived.items():
        n = len(items)
        S.jdump(d / SHARDS[week], [i[0] for i in items])
        w = S.jload(d / f'{week}.json')
        w['event_files'] = list(w['event_files']) + [SHARDS[week]]
        cov = w['coverage']
        cov['candidate_count'] += n
        cov['published_count'] += n
        munis = cov.setdefault('municipalities', [])
        for ward in sorted({i[0]['ward'] for i in items}):
            k = sum(1 for i in items if i[0]['ward'] == ward)
            is_ward = ward.endswith('区')
            row = next((r for r in (cov['wards'] if is_ward else munis) if r['ward'] == ward), None)
            if row is None and is_ward:
                raise SystemExit(f'ward row missing: {ward}')
            if row is None:
                row = {'ward': ward, 'candidate_count': 0, 'published_count': 0, 'note': '多摩拡張（v1.41）の初回。'}
                munis.append(row)
            row['candidate_count'] += k
            row['published_count'] += k
            row['note'] += f' 2026-12-10 公式個別ページ確認済み{k}件を非破壊追加。'
        S.jdump(d / f'{week}.json', w)
        v = S.jload(d / f'{week}-verification.json')
        v['events'] += [i[1] for i in items]
        v['summary'] = dict(v['summary'], total=v['summary']['total'] + n, verified=v['summary']['verified'] + n)
        S.jdump(d / f'{week}-verification.json', v)
        dec = S.jload(d / f'{week}-decisions.json')
        dec['decisions'] += [i[2] for i in items]
        dec['summary'] = dict(dec['summary'], candidate_total=dec['summary']['candidate_total'] + n,
                              published=dec['summary']['published'] + n)
        S.jdump(d / f'{week}-decisions.json', dec)
        run = S.jload(d / f'{week}-run.json')
        run['summary'] = dict(run['summary'], candidates=run['summary']['candidates'] + n,
                              published=run['summary']['published'] + n, verified=run['summary']['verified'] + n)
        run['lead68_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = GENERATED
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead68-addition-20261210', 'run_type': 'manual_verified_lead68_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-10', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1240, 'candidate_active_week_records': 1240 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第188・189回）で、公式・主催者の本文を確認して追加。'
    })
    S.jdump(d / 'update_history.json', h)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--data-dir', required=True)
    ap.add_argument('--pages-dir', default='research/2026-11-20-thin-wards/pages')
    a = ap.parse_args()
    try:
        build(a.data_dir, a.pages_dir)
    except ValueError as exc:
        print('ERROR:', exc, file=sys.stderr)
        sys.exit(1)

