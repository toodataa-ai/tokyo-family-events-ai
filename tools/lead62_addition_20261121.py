#!/usr/bin/env python3
"""Daily-update additions (round 161-166, 2026-12-06).

Raw official pages are committed unchanged under research/2026-11-20-thin-wards/pages/. The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '9a3befd84a17751279f02c78167bdcf6070a8713'   # data-production after closed-registration-removal-20261205 (1176 active week records)
CHECKED = '2026-12-06'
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
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l62_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit)
W05=lambda a,b=None:D('05',a,b)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
W26=lambda a,b=None:D('26',a,b)
W05=lambda a,b=None:D('05',a,b)
W12=lambda a,b=None:D('12',a,b)
W19=lambda a,b=None:D('19',a,b)
K='https://kitasuna.ario.jp'
E('ario-kitasuna-dorami-photo','江東区','dorami.html','ドラえもんがやってくる ハッピーバースデー ドラミちゃん！（アリオ北砂 撮影会）',K+'/event/1400007607',[W12('2026-12-13')],'11:00〜／13:00〜／15:00〜','アリオ北砂 1F リーフコート','参加無料',K+'/app/14/img/event/1400007607/img_3sgs2ti5ztwkg.jpg',
 'ドラミちゃんの誕生月を祝う撮影会（ステージショーではない）。撮影は持参したカメラで行う。',['撮影会','キャラクター'],'屋内',False,'当日の参加整理券制（各回先着50組。9:30〜屋外で配布、開店後は1Fリーフコート）。',
 ['※ステージショーではありません。撮影会のみになります。','みんなで一緒にお祝いしよう！','・参加整理券は各回先着50組様。','撮影はお客さまのカメラにて撮影となりますので、カメラをご持参ください。'],'B','unspecified','無料でドラミちゃんと写真が撮れる',
 'B B A B C A C A',['家族で参加できるキャラクター撮影会','一緒に撮影する','幼児から楽しみやすい','撮影は短時間','整理券の列に並ぶ必要がある','参加無料','当日の整理券が必要','記念写真が残る'],'無料の記念撮影','先着の整理券が必要で屋外に並ぶ')
E('ario-kitasuna-precure-live','江東区','precure.html','プリキュアシンガーミニライブ（アリオ北砂）',K+'/event/1400007562',[W12('2026-12-12')],'11:00〜／14:00〜','アリオ北砂 1F リーフコート','観覧無料',K+'/app/14/img/event/1400007562/img_3sg14rjla3i8c.jpg',
 '『名探偵プリキュア！』主題歌歌手によるミニライブ。座席はファミリー向け。撮影・録音は禁止。',['音楽','キャラクター'],'屋内',False,'座席は当日配布の座席券（先着）。立見は自由。特典会はCD購入者向け。',
 ['プリキュアソング盛りだくさんのミニライブをおたのしみください。','※本イベントは、ファミリーイベントです。','※座席券は先着順です。先着数に達し次第配布終了となります。'],'A','child_program','プリキュアの歌を無料で親子で聴ける',
 'A B A B C A C A',['ファミリー向けのイベント','一緒に聴いて楽しむ','子どもに親しみやすい','回を選べる','座席券の受け取りに並ぶ','観覧無料','座席は当日の先着券','好きな作品の歌を生で聴ける'],'無料のファミリー向けライブ','座席券は先着で朝から並ぶ必要がある')
E('ario-kitasuna-snowdome','江東区','snowdome.html','楽しく作ろう♪ 手作りスノードーム（アリオ北砂）',K+'/event/1400007599',[W12('2026-12-12','2026-12-13')],'10:00〜18:00（最終受付）','アリオ北砂 1F グリーンエスカレーター前コンコース','有料（基本セット1,870円・税込、キャラクター110円〜）',K+'/app/14/img/event/1400007599/img_3sgcn5ue41ics.png',
 '好きなキャラクターを選んでスノードームを作る有料の体験。',['ワークショップ','クリスマス'],'屋内',False,'予約の記載はない。',
 ['今年はスノードームを作ってクリスマスを楽しんでみませんか？','200種類以上のキャラクターに加わるのは、寒い季節にぴったりな仲間たち。','【参加費用】基本セット 1,870円（税込）'],'B','unspecified','キャラクターを選んで自分のスノードームを作れる',
 'B A B A B C B B',['子どもも楽しめる工作','自分で作る','幅広い年齢で楽しめる','時間内に参加できる','屋内の商業施設','有料','予約の記載がない','作品を持ち帰れる'],'時間内に好きな時に作れる','参加費がかかり対象年齢の記載がない')
E('ario-kitasuna-fluid-art','江東区','fluid.html','冬を彩るフルイドアート体験（アリオ北砂）',K+'/event/1400007617',[W12('2026-12-12','2026-12-13')],'10:00〜17:30','アリオ北砂 2F アクアレストスペース（くまざわ書店前）','有料（1,200円〜、コースによる）',K+'/app/14/img/event/1400007617/img_3sh2eatwnveoo.png',
 '絵の具をキャンバスに流して作品を作る体験。子ども向けにすすめるミニキャンバスのコースがある。',['ワークショップ','アート'],'屋内',False,'公式LINEから予約を受け付けている。',
 ['気軽にアートを楽しみたい方や、お子様にもおすすめのコースです。','ご家族・ご友人・カップルでのご参加も大歓迎です','ご予約は下記リンクより公式LINEからお願いいたします'],'B','unspecified','絵が苦手でも親子で作品を作れる',
 'B A B A B C B B',['子どもにすすめるコースがある','自分で作る','初めてでも参加しやすい','短時間の体験','汚れてもよい服が必要','有料','公式LINEで予約を受付','作品が残る'],'子ども向きの小さいコースがある','コースごとに料金がかかる')
E('ario-nishiarai-chibigodzilla-rally','足立区','chibi.html','アリオ西新井＆TVアニメ ちびゴジラの逆襲 デジタルスタンプラリー','https://nishiarai.ario.jp/event/1500007013',[W05('2026-12-05','2026-12-06'),W12('2026-12-12','2026-12-13'),W19('2026-12-19','2026-12-20')],'10:00〜21:00（12/20まで）','アリオ西新井 館内各所','参加費の記載なし','https://nishiarai.ario.jp/app/15/img/event/1500007013/img_3shh0aenorack.jpg',
 '館内の二次元コードをスマホで読み取ってパズルを完成させ、フォトフレームをもらえるスタンプラリー。',['スタンプラリー','キャラクター'],'屋内',False,'予約の記載はない。参加にはスマートフォンが必要。',
 ['散らばったちびゴジラたちを集めて、パズルを完成させよう！','すべてのピースを集めると合計で２つのフォトフレームをGETできます！','※参加にはスマートフォンが必要です。'],'B','unspecified','館内を歩いてキャラクターを集められる',
 'B A B A B unknown A B',['アニメのキャラクターを集める遊び','歩いて探す','幼児は大人と一緒に楽しめる','好きな時間に参加','館内を歩く','参加費の記載がない','予約の記載がない','買い物のついでに楽しめる'],'好きな時間に館内で参加できる','スマートフォンが必要で参加費の記載がない')
E('sunshinecity-ninja','豊島区','ninja.html','忍者体験 in サンシャインシティ','https://sunshinecity.jp/event/entry-39586.html',[W12('2026-12-12','2026-12-13')],'10:00〜18:00','サンシャインシティ 噴水広場','参加無料','https://sunshinecity.jp/archives/001/202612/0d9cc7cb65d89dfaa0e55c0654646455254578d9a503c89c13ad6fc74e45c7fb.jpg',
 'お面の絵付け・手裏剣投げ・瓦割りから1つを選ぶ体験。忍者との記念撮影もできる。入場時にアンケートがある。',['体験','あそび'],'屋内',False,'予約の記載はない。混雑時は時間制限の可能性。',
 ['全て参加無料のイベントですので、ぜひ皆様ご参加ください！','お子様の年齢制限は特に設けておりませんが、保護者の方同伴でお願いいたします。','会場に忍者も遊びに来るので、一緒に記念撮影もできます。'],'A','child_program','年齢制限なく無料で忍者体験ができる',
 'A A A B B A A A',['子どもの参加を想定した体験','自分でやってみる','年齢制限がない','体験は1つ選ぶ','混雑がありうる','参加無料','予約の記載がない','忍者と記念撮影ができる'],'無料で年齢制限がない','選べる体験は1つ')
O='https://www.city.higashimurayama.tokyo.jp/tanoshimi/kanko/kankoevent/oyatsu2026.html'
E('higashimurayama-oyatsu-fes','東村山市','oyatsu.html','おやつまつり（萩山公園）',O,[W05('2026-12-06')],'10:00〜15:00（荒天中止）','東村山市萩山公園「ぽかぽか広場」周辺','入場無料（飲食などは各店で）','',
 'おやつの店が約16店集まり、子どもも大人も楽しめるワークショップもある公園の催し。',['公園','まつり・イベント'],'屋外',False,'予約の記載はない。',
 ['焼き菓子やお団子、ポテチにコーヒーなど、約16店のおやつのお店が集合。','子どもも大人も楽しめるワークショップもあります。','お散歩の途中に、親子であそぶ休日に。'],'B','unspecified','親子でおやつと公園遊びを楽しめる',
 'B B A A B A A A',['子どもも大人も対象','ワークショップがある','幅広い年齢で楽しめる','時間内に自由','屋外で駐車場がない','入場無料','予約の記載がない','公園の遊具でも遊べる'],'入場無料で公園遊びと一緒に楽しめる','駐車場がなく荒天は中止')
E('shinjuku-sdgs-fes','新宿区','sdgs.html','新宿SDGsフェス2026（第24回 まちの先生見本市！）','https://www.sean.jp/news/sdgsfes2026_event/',[W12('2026-12-13')],'10:00〜16:00（荒天中止）','新宿中央公園 ファンモアタイムひろば','入場無料（一部のブースは参加費あり）','https://www.sean.jp/wp/wp-content/uploads/2026/11/sdgsfes2026_bnr_1024_768-1.jpg',
 '約40団体の体験型ワークショップや展示、野菜マルシェがある環境の催し。',['環境','まつり・イベント'],'屋外',False,'予約の記載はない。',
 ['体験型ワークショップやパネル展示、地産野菜マルシェやフードコーナーなど、こどもから大人まで楽しめるコンテンツが盛りだくさんです。','一部、参加費が必要なブースもございます。','2026年12月13日(日) 10:00～16:00'],'B','unspecified','体験を通して環境を親子で学べる',
 'B A B A B A A A',['子どもから大人まで対象','体験型の内容','幅広い年齢で楽しめる','時間内に自由','屋外で荒天は中止','入場無料','予約の記載がない','学びと遊びを兼ねる'],'無料で多くの体験を回れる','一部のブースは有料')
E('shinjuku-kodomo-matsuri-18','新宿区','kodomo.html','しんじゅくこどもまつり 18th（新宿中央公園）','https://criacao.co.jp/festival/',[W12('2026-12-13')],'11:00〜15:00','新宿中央公園 じゃぶじゃぶ池周辺','入場無料','',
 '工作やサッカーボウリング、飲食屋台などのブースがある子ども向けのまつり。',['まつり・イベント','あそび'],'屋外',False,'予約の記載はない。',
 ['こどもたちに「好き」や「やりたい」との出会いを届けることをコンセプトに、工作やサッカーボウリング、飲食屋台など様々なブースを用意しております。','こどもたちが楽しく遊びながら、学びも得られるコンテンツが盛りだくさんです。','2026年12月13日(日) 11:00-15:00'],'A','child_program','子ども向けのブースで遊びながら学べる',
 'A A A A B A A A',['子ども向けのまつり','参加型のブース','幅広い年齢で楽しめる','時間内に自由','屋外の会場','入場無料','予約の記載がない','SDGsフェスと同じ公園で回れる'],'無料の子ども向けブースが多い','屋外の会場')
SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead62-20261206.json' for w in ('2026-12-05', '2026-12-12', '2026-12-19')}
HELD = {
    'sumida-attaka-gourmet-20261212': '子ども向けと確認できる記載がない（確認できたのは案内サイト）。',
    'tokyo-kokoro-fes-20261220': '子ども向けと確認できる記載がない。',
    'okubo-garlic-christmas-20261213': '子ども向けと確認できる記載がない（確認できたのは案内サイト）。',
    'curian-christmas-charity-dance-20261212': '有料のチャリティー公演で、子ども向けと確認できない。',
    'sunshinecity-newyear-ws-20270102': '掲載期間（12/26の週まで）の外。',
}
GENERATED = '2026-12-06T11:30:00+09:00'

def evidence(spec, pages_dir):
    text = _page_text(pathlib.Path(pages_dir) / spec['page'])
    out = []
    for q in spec['quotes']:
        if S._strip(q) not in text:
            raise ValueError(f"{spec['id']}: quote not found verbatim in the committed official page: {q}")
        out.append({'url': spec['url'], 'quote': q, 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(q.encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-06にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。引用文字列だけのUTF-8 SHA-256。"})
    for x in spec.get('extra', []):
        t2 = _page_text(pathlib.Path(pages_dir) / x['page'])
        if S._strip(x['q']) not in t2:
            raise ValueError(f"{spec['id']}: calendar quote not found verbatim in the committed official calendar page: {x['q']}")
        out.append({'url': x['url'], 'quote': x['q'], 'checked_at': CHECKED,
                    'sha256': hashlib.sha256(x['q'].encode('utf-8')).hexdigest(),
                    'hash_scope': 'quoted_text_only_not_HTTP_response_hash',
                    'description': f"公式ページ（2026-12-06にHTTP200で取得、research/2026-11-20-thin-wards/pages/に不変保存）の本文引用。"})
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
               'evidence': [{'url': s['url'], 'basis': '2026-12-06 official individual event page (HTTP200); 23 ward completeness not asserted'}],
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
            row['note'] += f' 2026-12-06 公式個別ページ確認済み{k}件を非破壊追加。'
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
        run['lead62_addition_20261121'] = {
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
        'run_id': 'lead62-addition-20261206', 'run_type': 'manual_verified_lead62_addition',
        'status': 'verified_subset_publication', 'as_of_jst': '2026-12-06', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': 1176, 'candidate_active_week_records': 1176 + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD),
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '毎日の更新で、新しい公式ページの本文を確認して追加。'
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

