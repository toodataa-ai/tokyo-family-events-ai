#!/usr/bin/env python3
"""Daily-update additions (round 185-187, 2026-12-10).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = 'f897b9c0e755a0a757618e94021977c6d88017eb'   # data-production after lead66 (1233 active week records)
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
        _add(slug=slug,ward=ward,page=(f'l67_{page}.txt' if page=='yacho' else f'l67_{page}.html'),name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
WE12=W12('2026-12-12','2026-12-13'); WE19=W19('2026-12-19','2026-12-20'); WE26=W26('2026-12-26','2026-12-27')

FUR='https://www.furusatotokyofes.com/'
FQ=['美味しいグルメ、ライブ音楽、心温まるマーケットコーナーなど、楽しみが盛りだくさん♪','家族や友人、恋人と特別なひとときを。','代々木公園（イベント広場・野外ステージ）']
FAX='B B B A B B A B'
FWHY=['子ども不可の記載がない','キッチンカーのグルメを食べ歩く','年齢の指定はない','入場無料で好きな時間に出入りできる','屋外で防寒が必要','入場は無料で飲食は別料金','予約は不要','家族で冬のグルメを味わえる']
E('furusato-tokyo-oen-sai-shibuya','渋谷区','furusato','第五回ふるさと東京応援祭 in SHIBUYA Christmas（代々木公園）',FUR,[W12('2026-12-12','2026-12-13')],'平日16:00〜22:00、土日11:00〜22:00（予定）',
 '代々木公園 イベント広場・野外ステージ','入場無料（飲食は有料、LIVEは整理券・一部有料）','https://www.furusatotokyofes.com/assets/images/og_img.png?20261207',
 '日本各地の食とクリスマスが集まる代々木公園のフェス。キッチンカーのグルメと音楽を楽しめる（1部12/11〜20、2部12/23〜27）。',['グルメ','クリスマス'],'屋外',False,'予約の記載はない。',
 FQ+['2026年12月11日(金) ～ 12月20日(日) 計10日間'],'B','unspecified','子ども不可の記載がないグルメフェス',FAX,FWHY,'入場無料でグルメを食べ歩ける','飲食とLIVEは別料金（参加費は会場で確認）')
E('furusato-tokyo-oen-sai-shibuya','渋谷区','furusato','第五回ふるさと東京応援祭 in SHIBUYA Christmas（代々木公園）',FUR,[W19('2026-12-19','2026-12-20')],'平日16:00〜22:00、土日11:00〜22:00（予定）',
 '代々木公園 イベント広場・野外ステージ','入場無料（飲食は有料、LIVEは整理券・一部有料）','https://www.furusatotokyofes.com/assets/images/og_img.png?20261207',
 '日本各地の食とクリスマスが集まる代々木公園のフェス。キッチンカーのグルメと音楽を楽しめる（1部12/11〜20、2部12/23〜27）。',['グルメ','クリスマス'],'屋外',False,'予約の記載はない。',
 FQ+['2026年12月11日(金) ～ 12月20日(日) 計10日間'],'B','unspecified','子ども不可の記載がないグルメフェス',FAX,FWHY,'入場無料でグルメを食べ歩ける','飲食とLIVEは別料金（参加費は会場で確認）')
E('furusato-tokyo-oen-sai-shibuya','渋谷区','furusato','第五回ふるさと東京応援祭 in SHIBUYA Christmas（代々木公園）',FUR,[W26('2026-12-26','2026-12-27')],'平日16:00〜22:00、土日11:00〜22:00（予定）',
 '代々木公園 イベント広場・野外ステージ','入場無料（飲食は有料、LIVEは整理券・一部有料）','https://www.furusatotokyofes.com/assets/images/og_img.png?20261207',
 '日本各地の食とクリスマスが集まる代々木公園のフェス。キッチンカーのグルメと音楽を楽しめる（1部12/11〜20、2部12/23〜27）。',['グルメ','クリスマス'],'屋外',False,'予約の記載はない。',
 FQ+['2026年12月23日(水) ～ 12月27日(日) 計5日間'],'B','unspecified','子ども不可の記載がないグルメフェス',FAX,FWHY,'入場無料でグルメを食べ歩ける','飲食とLIVEは別料金（参加費は会場で確認）')
E('sumida-attaka-gourmet-fes','墨田区','sumida','すみだあったかグルメフェス2026（隅田公園）','https://attaka-gourmet-fes.com/sumida2026',[W12('2026-12-12','2026-12-13')],'12/12 10:00〜20:00、12/13 10:00〜18:00',
 '隅田公園 そよ風ひろば（墨田区向島1丁目）','入場無料（飲食は有料）','https://attaka-gourmet-fes.com/sumida2026/ogp-2026winter.jpg',
 '鍋・汁物・ご当地グルメなど44店が集まる冬のグルメフェス。ステージで相撲ショーやマジックなども行う（12/11〜13）。',['グルメ','ステージ'],'屋外',False,'予約の記載はない。',
 ['冬の墨田を、あったかグルメで満たす3日間。','入場 無料 雨天 決行','隅田公園 そよ風ひろば'],'B','unspecified','子ども不可の記載がない冬のグルメフェス',
 'B A B A B B A B',['子ども不可の記載がない','鍋や串など食べ歩く','年齢の指定はない','入場無料で時間内に自由に寄れる','屋外で防寒が必要','入場は無料で飲食は有料','予約は不要','ステージも見られる'],'無料で44店のグルメを選べる','飲食は有料で屋外のため防寒が必要')
E('tobu-ikebukuro-christmas-market','豊島区','tobu','東武百貨店 池袋店 Christmas Market 2026（屋上）','https://tobu-ikebukuro-beerfesta.com/christmasmarket/',[W12('2026-12-12','2026-12-13'),W19('2026-12-19','2026-12-20')],'11:00〜21:00（フードL.O. 20:00）',
 '東武百貨店池袋店 本館8F屋上','入場の記載なし（フード・ドリンクはオーダー制、BBQは大人3,500円〜）','https://tobu-ikebukuro-beerfesta.com/images/ogp_image2026.png',
 '屋上でクリスマスの飾りと、スープやパン・スイーツなどを楽しめるマーケット。キッズBBQプランやスモアづくりもある（11/7〜12/25）。',['グルメ','クリスマス'],'屋外',False,'マーケットは予約不要で当日注文できる。BBQプランは予約制。',
 ['カップルやファミリーはもちろん、お子様連れや女子会など','キッズBBQプランもご用意しておりますので、お子様連れでも安心してお楽しみいただけます。','期間2026年11月7日(土)〜12月25日(金)'],'B','unspecified','お子様連れ歓迎と明記されたグルメマーケット',
 'B A B A B C A B',['お子様連れ歓迎の記載がある','スモアづくりやゲームがある','年齢の指定はない','時間内に好きなときに寄れる','屋上で防寒が必要','飲食代がかかる','マーケットは予約不要','親子でクリスマスの雰囲気を味わえる'],'キッズ向けのメニューやプランがある','飲食代がかかり、BBQは予約制')
E('kichijoji-yabu-xana','武蔵野市','yabu','『吉祥寺やぶ』に『蒼象神ザナ』やってくる（コラボ蕎麦セット）','https://www.musashino-kanko.com/musashino-event/xana_yabu202612/',[W19('2026-12-20')],'1部11:00〜12:00、2部13:00〜14:00、3部17:00〜18:00',
 '吉祥寺やぶ 店舗内（武蔵野市吉祥寺南町2-10-15）','ザナ蕎麦ガラ蕎麦セット3,700円、キッズメニュー1,700円（税込）','https://musashino-kanko.com/wp/wp-content/uploads/2026/12/1a377d42454c14a795383863f5acab5f.jpg',
 'キャラクターとのコラボ蕎麦セットを食べて、クリスマスプレゼントをもらえる店内イベント。キッズメニューがある。',['グルメ','クリスマス'],'屋内',True,'完全予約制（公式ページのQRコードから申込）。',
 ['限定おそばセットをいただいてザナと吉祥寺やぶさんのコラボクリスマスプレゼントをもらおう！','完全予約制イベント','キッズメニュー 1,700円'],'B','unspecified','キッズメニューがあるコラボ蕎麦のイベント',
 'B B B C A C C B',['キッズメニューがある','食べてプレゼントをもらう','年齢の指定はない','3つの時間帯から選ぶ','屋内','セット料金がかかる','完全予約制','親子でコラボ限定の食事を楽しめる'],'キッズメニューがある','完全予約制で料金がかかる')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead67-20261210.json' for w in ('2026-12-12', '2026-12-19', '2026-12-26')}
HELD = {'ueno-thai-festival-20261212': '主催者の公式ページを確認できず、確認できたのは第三者の案内サイトだけ。'}
GENERATED = '2026-12-10T11:30:00+09:00'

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
        run['lead67_addition_20261121'] = {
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
        'run_id': 'lead67-addition-20261210', 'run_type': 'manual_verified_lead67_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-10', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1233, 'candidate_active_week_records': 1233 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新（第185〜187回）で、公式・主催者の本文を確認して追加。'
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

