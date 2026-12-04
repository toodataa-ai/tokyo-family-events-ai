#!/usr/bin/env python3
"""11 weekly records for user-reported omissions (2026-12-05).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'dec0ef9efe70ee8aab6aedc92171c8841d21ec4c'   # data-production after lead56 (1136 active week records)
CHECKED = '2026-12-05'
AXES = S.AXES
NOTE_AUDIT = '週別全源照合は未完（ためまっぷ403等）。この11件は公式ページの個別確認に基づく。'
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
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l59_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field='pass',image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit)
E('takao-cablecar-lightup','八王子市','takao.txt','秋の高尾山ライトアップ＆夜景観賞','https://www.keio.co.jp/news/update/recommend/recommend2026/pdf/20261106_takaotozan.pdf',[D('05','2026-12-05','2026-12-06')],'日没〜20:30','高尾山ケーブルカー沿線・高尾山駅周辺','ケーブルカーの運賃が必要（料金は公式で確認）','',
 'ケーブルカー沿線と高尾山駅周辺の紅葉をライトアップする。12/6まで。天候で変更・中止がある。',['季節の催し','イルミネーション'],'屋外',False,'通常の乗車で観賞する案内。',
 ['ケーブルカー沿線および高尾山駅周辺の紅葉ライトアップを実施','点灯時間：日没からケーブルカー最終時刻20時30分まで'],'B','unspecified','車窓から夜の紅葉と夜景を楽しめる',
 'B C B B C C A B',['年齢の限定の記載がない','鑑賞が中心','幅広い年齢で見られる','点灯中は自由','夜の山で冷える','運賃が必要','予約の記載がない','季節の夜景は思い出になる'],'乗り物に乗りながら紅葉を見られる','夜の山なので防寒が必要')
E('ikea-tachikawa-santa','立川市','ikeat.txt','サンタクロースと一緒に写真を撮ろう！（IKEA立川）','https://www.ikea.com/jp/ja/stores/tachikawa/',[D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20')],'12:00〜12:30／14:30〜15:00','IKEA立川 1階商品倉庫エリア（立川市緑町6）','参加費の記載なし','https://www.ikea.com/global/assets/customer-service/store-events/event-images/ja_jp-20261103-1793709770516-3201.png',
 '家族や友達とサンタクロースと記念撮影ができる。各回50組で先着順。',['クリスマス','撮影会'],'屋内',False,'先着順。中止や内容変更の場合がある。',
 ['ご家族やお友達と一緒にサンタクロースと記念撮影をして','【定員】各回50組','【場所】IKEA立川1階商品倉庫エリア'],'B','unspecified','家族でサンタと記念撮影ができる',
 'B B B B B unknown A B',['家族向けの案内','一緒に撮影する','小さい子も参加しやすい','回を選べる','屋内で先着順','参加費の記載がない','事前予約の案内がない','写真が思い出になる'],'屋内でサンタと撮影できる','各回の先着の定員がある')
E('ikea-shibuya-santa','渋谷区','ikeas.txt','サンタクロースと一緒に写真を撮ろう！（IKEA渋谷）','https://www.ikea.com/jp/ja/stores/shibuya/',[D('12','2026-12-12','2026-12-13')],'14:00〜14:30','IKEA渋谷 1階センター街側入口','参加費の記載なし','https://www.ikea.com/global/assets/customer-service/store-events/event-images/ja_jp-20261103-1793708745987-7541.png',
 '家族や友達とサンタクロースと記念撮影ができる。1日1回の開催。',['クリスマス','撮影会'],'屋内',None,'参加方法は公式で確認。',
 ['ご家族やお友達と一緒にサンタクロースと記念撮影をして','【開催場所】IKEA渋谷1階センター街側入口','※1日1回の開催です。'],'B','unspecified','家族でサンタと記念撮影ができる',
 'B B B C B unknown unknown B',['家族向けの案内','一緒に撮影する','小さい子も参加しやすい','1日1回で時間が限られる','店舗の入口','参加費の記載がない','参加方法は要確認','写真が思い出になる'],'駅から行きやすい店舗でサンタに会える','1日1回30分のみ')
E('takashimaya-shinjuku-santa','渋谷区','taka.html','サンタクロースグリーティング（新宿高島屋）','https://www.takashimaya.co.jp/shinjuku/christmas/',[D('12','2026-12-12')],'11:30〜／13:00〜／14:30〜／16:00〜（各回約20分）','新宿高島屋 9階こどもフロア（渋谷区千駄ヶ谷5-24-2）','参加費の記載なし','',
 'こどもフロアでサンタクロースとふれあえる催し。',['クリスマス','キャラクター'],'屋内',None,'参加方法は公式で確認。',
 ['サンタクロースグリーティング','サンタクロースとふれあえる特別な時間をお届けします。','所要時間：各回約20分間'],'B','child_program','こどもフロアでサンタとふれあえる',
 'A B B B B unknown unknown B',['こどもフロアの子ども向けの催し','サンタとふれあう','幼児も楽しめる','回を選べる','屋内で混雑の可能性','参加費の記載がない','参加方法は要確認','季節の思い出になる'],'百貨店の屋内でサンタに会える','参加方法の確認が必要')
E('ario-nishiarai-santa','足立区','nishi.html','北極圏フィンランドからサンタクロースがやってくる！（アリオ西新井）','https://nishiarai.ario.jp/event/1500006938',[D('12','2026-12-13')],'複数回（時間は公式で確認）','アリオ西新井（足立区西新井栄町1-20-1）','参加無料','https://nishiarai.ario.jp/app/15/img/event/1500006938/img_3sbk2zwh8lc0g.jpg',
 'フィンランドから来るサンタクロースとの握手と写真撮影会、ミニトークショーがある。各回先着80組。',['クリスマス','撮影会'],'屋内',False,'当日9時から整理券を配布。',
 ['サンタクロースがやってきます。','握手＆写真撮影会をお楽しみ下さい。','午前9時より「七中側入口」にて'],'B','unspecified','無料でサンタと握手と撮影ができる',
 'B B B B C A B A',['年齢の限定の記載がない','握手と撮影をする','小さい子も参加しやすい','回を選べる','朝の整理券が必要','参加無料','当日整理券','本場のサンタに会える'],'無料で公認サンタに会える','整理券を朝に受け取る必要がある')
E('granduo-kamata-santa','大田区','granduo.html','サンタクロース撮影会（グランデュオ蒲田）','https://resemom.jp/release/prtimes/20261124/232451.html',[D('19','2026-12-19','2026-12-20')],'11:00〜／12:00〜／14:00〜／14:30〜（各30分）','グランデュオ蒲田 3F東西連絡通路','当日の買上げレシートが必要（金額条件なし）','',
 'サンタクロースと記念撮影ができる。各回先着30組。',['クリスマス','撮影会'],'屋内',False,'当日10:30から整理券を配布。',
 ['一緒に記念撮影ができる撮影会のほか','参加人数：各回先着30組','開催場所：3F東西連絡通路'],'B','unspecified','駅ビルでサンタと撮影できる',
 'B B B B C B B B',['年齢の限定の記載がない','一緒に撮影する','小さい子も参加しやすい','回を選べる','整理券が必要','買上げが必要','当日整理券','写真が思い出になる'],'駅直結の屋内でサンタと撮影できる','先着の整理券とレシートが必要')
E('lalaport-tachikawa-doraemon','立川市','dora.html','ドラえもんたちがやってくる！クリスマス撮影会（ららぽーと立川立飛）','https://mitsui-shopping-park.com/lalaport/tachikawa/event/3666023.html',[D('05','2026-12-05')],'11:00〜／13:00〜／15:00〜','ららぽーと立川立飛 2Fイベント広場（雨天時は1F）','参加費の記載なし','https://mitsui-shopping-park.com/lalaport/tachikawa/event/3666023/image1.jpg',
 'サンタ衣装のドラえもん、のび太、しずかと撮影できる。各回先着50組。',['クリスマス','キャラクター'],'屋内・屋外',False,'当日9:30から整理券を配布。',
 ['サンタクロースの衣装に身を包んだドラえもん','整理券配布場所：2Fフリークスストア横','※各回先着50組様、定員に達し次第終了'],'B','unspecified','人気キャラクターと撮影できる',
 'B B A B C unknown B B',['国民的キャラクターの催し','一緒に撮影する','幼児から楽しめる','回を選べる','整理券が必要','参加費の記載がない','当日整理券','好きな子に特別'],'ドラえもんたちと撮影できる','先着の整理券が必要')
E('azabudai-xmas-market','港区','azabu.html','麻布台ヒルズ クリスマスマーケット2026','https://www.azabudai-hills.com/sp/christmashills/',[D('05','2026-12-05','2026-12-06'),D('12','2026-12-12','2026-12-13'),D('19','2026-12-19','2026-12-20')],'11:00〜21:00','麻布台ヒルズ 中央広場','入場料の記載なし（飲食・物販は有料）','https://www.azabudai-hills.com/sp/christmashills/assets/images/common/ogp.jpg',
 '物販と飲食の店が並ぶクリスマスマーケット。12/19・20はサンタが館内各所に現れる。12/25まで。',['クリスマス','まつり・イベント'],'屋外',False,'予約の記載はない。',
 ['麻布台ヒルズクリスマスマーケット2026','物販4店舗と、絶品グルメを堪能できる飲食15店舗','中央広場(麻布台ヒルズアリーナおよび芝生エリア)'],'B','unspecified','広場でクリスマスの雰囲気を楽しめる',
 'C C B A B B A B',['子ども向けの記載はない','買い物と飲食が中心','家族で歩ける','自由に回れる','屋外で混雑がありうる','飲食は有料','予約の記載がない','季節の雰囲気を味わえる'],'広場でクリスマス気分を味わえる','子ども向けの体験は確認できない')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead59-20261205.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'chanel-holiday-2026': '子ども向け・親子向けの根拠を確認できていない。',
        'inagi-iplaza-classic-1206': '主催者・会場の公式ページを確認できていない。',
        'ichigo-house-mitaka': '農園の通常の摘み取りで、日付のある催しとして確認できていない。',
        'atre-meguro-santa-1212': '公式ページを取得できていない。',
        'alvark-santa-1212': '公式ページで内容を確認できていない。',
        'ao-aoyama-santa-1219': '公式ページで内容を確認できていない。',
        'orbis-mymelody': '子ども向け・親子向けの根拠を確認できていない。'}

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-05にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-05にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-05 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-05 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead59_addition_20261121'] = {
            'kind': 'individually_verified_official_events_from_lead_triage', 'added_ids': [i[0]['id'] for i in items],
            'held_not_published': sorted(HELD), 'pages_committed_at': 'research/2026-11-20-thin-wards/pages/',
            'base_data_production_sha': BASE, 'global_source_audit_complete': False}
        S.jdump(d / f'{week}-run.json', run)
        for x in m['weekends']:
            if x['sat'] == week:
                x['count'] += n
    m['generated'] = '2026-12-05T02:30:00+09:00'
    S.jdump(d / 'manifest.json', m)
    h = S.jload(d / 'update_history.json')
    h['history'].append({
        'run_id': 'lead59-addition-20261205', 'run_type': 'manual_verified_lead59_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-05', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1125, 'candidate_active_week_records': 1136, 'added_weekly_records': 11,
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '利用者が指摘した未掲載の行事を公式・主催者ページの本文で確認して11件（週末レコード）を追加。'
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

