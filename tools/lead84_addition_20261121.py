#!/usr/bin/env python3
"""Competitor check #185, remaining items listed unconditionally (user instruction 2026-12-16 JST): no official confirmation.

Each record quotes its own line of the Issue #185 body (committed unchanged as research/2026-11-20-thin-wards/pages/l84_issue185.txt).
source_kind is 'competitor_listing' (shown as 確認済み, not 公式確認). The gate validator re-derives every record and requires exact equality.
"""
import argparse, hashlib, json, pathlib, sys
import urllib.parse as _up
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import suginami_addition_20261118 as S

BASE = '8f75dbb37388ed5ecacadf8438f8daa10b67aff3'   # data-production after lead83
CHECKED = '2026-12-16'
AXES = S.AXES
NOTE_AUDIT = '競合チェックIssue #185の掲載内容をそのまま載せた（2026-12-16 利用者指定：競合・前年チェックは無条件で載せ、公式確認も省く）。公式ページでの確認はしていない。'
S.CHECKED = CHECKED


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



def _ax(ct, it, af, st, bu, co, re_, fv):
    return {'child_target': ct, 'interactivity': it, 'age_fit': af, 'stay_flexibility': st, 'burden': bu, 'cost': co, 'reservation': re_, 'family_value': fv}



SPECS_RAW = []
SAT = {'19': '2026-12-19', '26': '2026-12-26', '102': '2027-01-02', '109': '2027-01-09', '116': '2027-01-16', '123': '2027-01-23'}


def _add(slug, ward, page, name, url, occ, time, venue, price, price_field, image, description, categories, io, reservation,
         quotes, overall, basis, reason, axes, strength, limit, override='', extra=None):
    for week, date, end, period in occ:
        spec = {'id': f'verified-{date.replace("-", "")}-{slug}', 'week': SAT[week], 'ward': ward, 'page': page, 'name': name,
                'url': url, 'date': date, 'end': end, 'period': period, 'time': time, 'venue': venue, 'price': price,
                'image': image, 'description': description, 'categories': categories, 'indoor_outdoor': io,
                'reservation': reservation, 'quotes': [q for q in quotes if len(q)>=12], 'overall': overall, 'basis': basis, 'child_activity': False,
                'reason': f'{reason}（{period}）',
                'axes': {k: (g, r) for k, (g, r) in zip(AXES_ORDER, axes)},
                'strengths': [strength], 'limitations': [limit], 'status': 'verified', 'price_field': price_field,
                'positive': ['competitor_listed_family_event'], 'extra': extra or [], 'discovery': None,
                'override': override,
                'comparison': f'総合{overall}（{period}・{name}）：{strength}。注意点：{limit}。'}
        SPECS_RAW.append(spec)


AXES_ORDER = ('child_target', 'interactivity', 'age_fit', 'stay_flexibility', 'burden', 'cost', 'reservation', 'family_value')



def D(w,d,e=None):
    e=e or d
    sep='・' if e!=d and int(e[8:])-int(d[8:])==1 else '〜'
    return (w,d,e,f'{int(d[5:7])}/{int(d[8:])}'+(f'{sep}{int(e[8:])}' if e!=d else ''))
def E(slug,ward,page,name,url,occs,time,venue,price,img,desc,cats,io,req,note,quotes,overall,basis,reason,grades,why,strength,limit,extra=None):
    for o in occs:
        _add(slug=slug,ward=ward,page=f'l84_{page}',name=name,url=url,occ=[o],time=time,venue=venue,price=price,price_field=('unknown' if '記載なし' in price else 'pass'),image=img,description=desc,
             categories=cats,io=io,reservation={'required':req,'note':note},quotes=quotes,overall=overall,basis=basis,reason=f'{reason}。{name}',
             axes=list(zip(grades.split(),why)),strength=strength,limit=limit,extra=extra)
J1=D('102','2027-01-02','2027-01-03')
def one(w,d,e=None): return [D(w,d,e)]

W19 = D('19', '2026-12-19', '2026-12-20'); S19 = D('19', '2026-12-19'); Su20 = D('19', '2026-12-20')
S26 = D('26', '2026-12-26')
S109 = D('109', '2027-01-09'); Su110 = D('109', '2027-01-10'); K109 = D('109', '2027-01-09', '2027-01-11')
S116 = D('116', '2027-01-16'); Su117 = D('116', '2027-01-17'); S123 = D('123', '2027-01-23')


K26 = D('26', '2026-12-26', '2026-12-27'); K109 = D('109', '2027-01-09', '2027-01-11')
S116x = D('116', '2027-01-16', '2027-01-17'); W123 = D('123', '2027-01-23', '2027-01-24')
KURAGE_IMAGE = 'https://images.microcms-assets.io/assets/218fe239b5e04e63b5e1c6e743e86224/29646bc3817c49308864b9dab8926923/%E3%80%90%E3%81%99%E3%81%BF%E3%81%A0%E6%B0%B4%E6%97%8F%E9%A4%A8%E3%80%91%20%E2%91%A0%E3%80%8CLet%E2%80%99s%20KURAGE%20DIVE!%E3%80%8D%E3%82%AD%E3%83%BC%E3%83%93%E3%82%B8%E3%83%A5%E3%82%A2%E3%83%AB.jpg'


# n, slug, ward, name, url(None=use official/insta from line), weeks-spec, time, venue, price, cats, io, req, note, desc
# weeks-spec: (start,end,closed) range or list of explicit (week,date,end)
T = [
(1,'tokyo-snow-dome-city-2026','文京区','TOKYO SNOW DOME CITY（東京ドームシティ ウィンターイルミネーション2026）',('2026-11-19','2027-02-28'),'17:00〜24:00','東京ドームシティ全域','無料','イルミネーション','屋外',None,'申込は未確認。','東京ドームシティ全域で行う冬のイルミネーション。2/28まで。'),
(5,'jo-malone-tartan-tales-harakado-2026','渋谷区','ジョー マローン ロンドン「タータン テールズ」ポップアップ（ハラカド）',('2026-12-12','2026-12-25'),'11:00〜21:00','東急プラザ原宿「ハラカド」4F MAZE','入場無料','ポップアップ','屋内',True,'事前予約優先。13歳以上は予約・チェックインが必要（1予約最大4名）。入場時に公式LINE友だち登録が必要。','原宿のハラカドで開かれるクリスマスのポップアップイベント。12/25まで。'),
(8,'omotesando-dior-illumination-2026','渋谷区','表参道 ディオール イルミネーション 2026',('2026-12-01','2026-12-27'),'日没〜22:00','表参道（神宮橋交差点〜表参道交差点のケヤキ並木）','未確認（屋外の並木道）','イルミネーション','屋外',None,'申込は未確認。','表参道のケヤキ並木を彩るイルミネーション。12/27まで（低木は1/5まで）。'),
(9,'llu-milk-yoyogi-2026','渋谷区','!LLU-M!LK -2026-（代々木公園）',('2026-12-11','2026-12-25'),'16:00〜22:00','代々木公園 BE STAGE','イルミネーション観覧料金は未確認',['イルミネーション','ポップアップ'],'屋外',None,'ポップアップストアはPREMIUM MILK会員限定のオンライン整理券制。','代々木公園で開かれるイルミネーションとポップアップのイベント。12/25まで。'),
(11,'tama-candle-night-2026','多摩市','ウィンターキャンドルナイト2026（多摩中央公園）',('2026-12-19','2026-12-20'),'16:00〜19:00（ぬりえワークショップは10:00〜14:00）','多摩中央公園 大池前テラス・大池','本体は未確認。キャンドルホルダーぬりえワークショップは無料',['キャンドル','ワークショップ'],'屋外',None,'申込は未確認。','多摩中央公園の大池前でキャンドルを灯すイベント。日中はキャンドルホルダーのぬりえワークショップ（無料）がある。'),
(12,'kunitachi-santa-daigakudori-2026','国立市','サンタが大学通りにやって来る！！（国立市）',[('19','2026-12-19')],'サンタ撮影11:00〜・13:00〜（各回先着150名）','国立市大学通り（サンタ撮影：白十字前）','未確認',['クリスマス','撮影会'],'屋外',None,'各回先着150名。','国立の大学通りにサンタがやって来る。サンタと撮影した子どもにはお菓子のプレゼントがある。'),
(13,'aeon-tamadaira-xmas-parade-2026','日野市','クリスマスパレード（イオンモール多摩平の森）',[('19','2026-12-19')],'11:00〜・13:00〜・15:00〜','イオンモール多摩平の森 1F センターコート','未確認',['クリスマス','パレード'],'屋内',True,'各回先着30名。当日10:00から整理券配布。','ショッピングモールのセンターコートで行うクリスマスパレード。'),
(14,'hachioji-handbell-1219','八王子市','ハンドベル演奏＆体験会（八王子市）',[('19','2026-12-19')],'未確認','未確認（八王子市）','未確認',['音楽','体験'],'',None,'会場・申込は未確認（投稿情報のみ）。','ハンドベルの演奏を聴いて体験できる催し。日時・会場は投稿情報で、公式は未確認。'),
(15,'moripark-lantern-deco-2026','昭島市','ランタンデコ ワークショップ（モリパーク アウトドアヴィレッジ）',('2026-12-19','2026-12-20'),'未確認','モリパーク アウトドアヴィレッジ 屋内広場','参加費300円（税込）',['ワークショップ','クリスマス'],'屋内',False,'1日60名先着。','ランタンをデコレーションするワークショップ。1日60名先着。'),
(18,'aeon-tamadaira-santa-photo-2026','日野市','サンタクロース撮影会（イオンモール多摩平の森）',[('19','2026-12-20')],'11:00〜・13:00〜・15:00〜（各回30分）','イオンモール多摩平の森 1F センターコート','未確認',['クリスマス','撮影会'],'屋内',None,'各回先着50名。','ショッピングモールでサンタクロースと写真が撮れる。'),
(19,'machida-shibahiro-xmas-marche-2026','町田市','2026町田シバヒロマルシェ #3「クリスマスマルシェ」',[('19','2026-12-20')],'16:00〜20:00','町田シバヒロ','入場無料',['マルシェ','クリスマス'],'屋外',False,'雨天決行。','町田の芝生広場で開かれるクリスマスマルシェ。'),
(23,'sensoji-hagoita-ichi-2026','台東区','納めの観音ご縁日・羽子板市（浅草寺）',[('19','2026-12-19')],'9:00〜19:00（最終日）','浅草寺境内','未確認',['伝統行事','縁日'],'屋外',None,'申込は未確認。','年の瀬の浅草寺で開かれる羽子板市。12/17〜19の3日間で、12/19が最終日。'),
(24,'omokado-green-xmas-2026','渋谷区','東急不動産 GReEN XMAS（東急プラザ表参道「オモカド」）',('2026-12-16','2026-12-25'),'点灯17:30〜22:30','東急プラザ表参道「オモカド」6階「おもはらの森」','入場無料',['クリスマス','イルミネーション'],'屋外',None,'申込は未確認。','屋上庭園「おもはらの森」のクリスマス演出。12/19・20はクリスマス演出とシードペーパーの配布がある。12/25まで。'),
(25,'midtown-yaesu-christmas-2026','中央区','MIDTOWN YAESU CHRISTMAS 2026（東京ミッドタウン八重洲）',('2026-11-19','2026-12-25'),'点灯16:00〜23:00','東京ミッドタウン八重洲 1Fガレリアほか','クリスマスキャンドルづくり1,000円（館内5,000円以上の購入レシートで無料）、クリスマスカードづくり無料',['クリスマス','ワークショップ'],'屋内',False,'12/19・20のワークショップは申込不要（数量限定）。','東京ミッドタウン八重洲のクリスマス。12/19・20はキャンドルやカードを作るワークショップがある。'),
(26,'gigo-shimajiro-hightouch-2026','豊島区','しまじろう＆コラショ「ハイタッチ会」（GiGO総本店）',[('19','2026-12-19')],'11:00／13:00／15:00登場','GiGO総本店（池袋）','未確認',['キャラクター','グリーティング'],'屋内',None,'参加料金・整理券などの条件は未確認。','池袋のGiGO総本店にしまじろうとコラショが登場するハイタッチ会。'),
(28,'jinken-plaza-kodomo-day-2026','港区','人権プラザこどもDAY！（東京都人権プラザ）',[('19','2026-12-19')],'10:00〜17:00','東京都人権プラザ セミナールームほか','参加費無料',['子ども向け','映画','クラフト'],'屋内',False,'一部プログラムの事前申込は12/15正午で締切。子ども向け映画上映と動物皮革クラフト体験は予約不要。','子ども向けの映画上映やクラフト体験がある一日。予約不要のプログラムがある。'),
(30,'takanawa-kids-disco-2026','港区','Challenge!! Kids Disco（TAKANAWA GATEWAY CITY LINK JAM）',('2026-12-19','2026-12-20'),'LINK JAM WEEK2 11:00〜19:00の枠内（実施時刻は未確認）','TAKANAWA GATEWAY CITY Gateway Park','LINK JAMは入場無料',['ダンス','子ども向け'],'屋外',None,'Kids Disco単体の参加方法は未確認。','高輪ゲートウェイシティのクリスマス企画「LINK JAM」で行う子ども向けディスコ。'),
(32,'tamagawa-winter-illumination-2026','町田市','玉川学園 2026 Winter Illumination',('2026-11-27','2027-01-03'),'17:00〜20:00（第3章12/19〜23の時間）','玉川大学・玉川学園キャンパス','観覧無料','イルミネーション','屋外',False,'予約不要。','玉川学園のキャンパスで行うイルミネーション。1/3まで。'),
(33,'okachimachi-gyoza-matsuri-winter-2026','台東区','あったかお鍋と全国餃子まつりWinter（おかちまちパンダ広場）',('2026-12-15','2026-12-23'),'土日10:00〜21:00','おかちまちパンダ広場','入場無料（飲食は有料）',['グルメ','フェス'],'屋外',None,'飲食の価格・予約要否は未確認。','全国の餃子とお鍋が集まるグルメイベント。12/23まで。'),
(34,'yamashiroya-dream-kawaii-winter-2026','台東区','Dream Kawaii Winter Fair inヤマシロヤ（上野）',('2026-12-19','2027-01-03'),'土日祝10:00〜21:30（1/1休業）','上野ヤマシロヤ 地階売場','未確認',['ポップアップ','キャラクター'],'屋内',None,'入場料・予約の記載は未確認。','上野のおもちゃ店ヤマシロヤで開かれる冬のフェア。購入特典がある。1/3まで。'),
(35,'shinagawa-prince-santa-greeting-2026','港区','品川プリンスホテル サンタクロースグリーティング',[('19','2026-12-19')],'ロビー12:00〜・18:15〜、HAPUNA 17:30〜・19:30〜','品川プリンスホテル メインタワー ロビーほか','未確認',['クリスマス','グリーティング'],'屋内',None,'ロビーは宿泊・レストランなど施設利用者、HAPUNAはディナー利用者が対象。','品川プリンスホテルにサンタクロースが登場する。施設やレストランの利用者が対象。12/25にも実施。'),
(40,'ariake-garden-santa-party-2026','江東区','有明ガーデン「サンタのレストランパーティー」',('2026-12-19','2026-12-20'),'未確認','有明ガーデン（グランドエールほか）','対象レストランでの食事代',['クリスマス','グリーティング'],'屋内',None,'対象レストランで食事をする人向け。12/21〜25の撮影会は事前WEB申込制。','有明ガーデンのレストランにサンタが来るパーティー。12/21〜25は小学生以下のいるグループ向けのサンタ撮影会（事前申込制）もある。'),
(42,'atre-oimachi-santa-2026','品川区','アトレ大井町 サンタクロースがやってくる',[('19','2026-12-19')],'11:00〜・13:00〜・15:00〜（整理券9:30配布）','アトレ大井町','未確認',['クリスマス','グリーティング'],'屋内',True,'整理券は9:30配布（投稿情報）。','アトレ大井町にサンタクロースがやってくる。紙芝居の読み聞かせもある（実施日は未確認）。'),
(43,'atrevie-otsuka-santa-2026','豊島区','アトレヴィ大塚 サンタ関連イベント',('2026-12-19','2026-12-20'),'未確認','アトレヴィ大塚','未確認',['クリスマス','グリーティング'],'屋内',None,'内容・申込は未確認（投稿情報のみ）。','大塚駅のアトレヴィ大塚でのサンタのイベント。詳細は投稿情報のみで未確認。'),
(44,'sunamo-precure-show-2026','江東区','名探偵プリキュア！ キャラクターショー（南砂町SUNAMO）',[('19','2026-12-19')],'①11:00〜 ②14:00〜（各回30分程度）','南砂町ショッピングセンターSUNAMO 1F吹抜け広場','観覧無料',['キャラクター','ショー'],'屋内',False,'ショー観覧の整理券なし。ハイタッチ会の整理券は会場入場時に配布。','ショッピングセンターで観られるプリキュアのキャラクターショー。'),
(52,'setagaya-boroichi-2027-01','世田谷区','世田谷のボロ市（1月）',[('116','2027-01-16')],'9:00〜20:00','世田谷1丁目「ボロ市通り」とその周辺','未確認',['伝統行事','市'],'屋外',None,'駐車場なし。子どもは大人の同伴が必要。','440年以上続く世田谷の歳の市。1月は1/15・16に開かれる。'),
(53,'tennoz-toujisai-n-2027','品川区','天王洲冬至祭「ん！」',('2027-01-16','2027-01-17'),'未確認','アイルしながわ（東品川2-3-2）','未確認',['マーケット','フェス'],'屋外',None,'申込は未確認。','天王洲で開かれる冬のお祭り。'),
(54,'shinagawa-comicomi-festa-2026','港区','コミコミフェスタ（品川インターシティ）',[('19','2026-12-19')],'11:00〜17:00','品川インターシティC棟2F（投稿情報）','入場無料（投稿情報）',['フェス','体験'],'屋内',None,'詳細は投稿情報のみで未確認。','品川インターシティで開かれるイベント。詳細は投稿情報のみで未確認。'),
(55,'kioicho-winter-lights-2026','千代田区','紀尾井町 冬灯り（弁慶濠）',('2026-12-14','2026-12-27'),'18:00〜21:00','弁慶濠（紀尾井町）','観覧無料',['ライトアップ'],'屋外',None,'申込は未確認。','紀尾井町の弁慶濠を灯りで彩る冬のライトアップ。12/27まで。'),
(56,'hibiya-christmas-market-2026','千代田区','HIBIYA CHRISTMAS MARKET 2026（東京ミッドタウン日比谷）',('2026-12-19','2026-12-20'),'12:00〜19:00','東京ミッドタウン日比谷 B1 日比谷アーケード','入場料は未確認',['クリスマス','マーケット'],'屋内',False,'予約不要・随時受付。','手づくり作家などが集まるクリスマスマーケット。前期12/19〜21、後期12/23〜25。'),
(57,'shimokitazawa-christmas-2026','世田谷区','下北沢クリスマス2026（EARLY CHRISTMAS MARKETは12/19・20）',('2026-12-09','2026-12-27'),'点灯16:00〜24:00（マーケットは13:00〜22:00）','下北沢駅前広場','入場無料',['クリスマス','マーケット','イルミネーション'],'屋外',None,'一般来場の事前申込は未確認。','下北沢駅前のクリスマス。12/19・20はEARLY CHRISTMAS MARKETが開かれる。12/27まで。'),
(58,'fudge-christmas-market-2026','港区','FUDGE Christmas Market（ワールド北青山ビル）',('2026-12-19','2026-12-20'),'11:00〜18:00（20日は17:00まで）','ワールド北青山ビル','入場料1,500円（当日券のみ・現金のみ）、小学生以下無料',['クリスマス','マーケット'],'屋内',False,'当日券のみ。','雑誌FUDGEのクリスマスマーケット。小学生以下は無料。'),
(59,'rikkunland-christmas-2026','練馬区','りっくんランド クリスマスイベント（前日祭／クリスマスコンサート）',('2026-12-19','2026-12-20'),'09:30〜16:45','陸上自衛隊広報センター りっくんランド','入館料無料',['クリスマス','コンサート','乗りもの'],'屋内',None,'コンサートの事前申込は終了。自由席は各公演20席で当日9:30に整理券配布。','陸上自衛隊の広報センターのクリスマスイベント。12/19は前日祭、12/20はクリスマスコンサート。'),
(60,'sunshine-aquarium-winter-2026','豊島区','サンシャイン水族館の冬休み（サンタダイバーほか）',('2026-12-18','2027-01-04'),'サンタダイバーは12/18〜25の各日11:00〜','サンシャイン水族館','水族館入場料のみ（大人2,600円〜、こども1,300円、幼児800円）',['水族館','クリスマス'],'屋内',None,'土日祝などは日時指定チケットまたは整理券の取得が推奨。','サンシャイン水族館の冬休み企画。12/25まではサンタダイバーが登場する。1/4まで。'),
(62,'pokemon-center-holiday-greeting-2026','豊島区','ポケモンセンター ホリデーグリーティング（メガトウキョーほか）',('2026-12-19','2026-12-20'),'メガトウキョー11:00／13:00／15:00（整理券9:30〜）。シブヤは12/20 10:00','ポケモンセンターメガトウキョー（池袋）ほか各店舗','参加費は未確認',['キャラクター','グリーティング'],'屋内',True,'当日整理券制（シブヤ店は整理券配布の記載なし）。','ポケモンセンター各店でのホリデーグリーティング。メガトウキョーは12/19・20、シブヤは12/20。'),
(64,'shibakoen-momijidani-music-2026','港区','もみじ谷音楽祭（芝公園）',[('19','2026-12-19')],'16:30〜18:40（滝あかりのライトアップは21:00まで）','芝公園（19号地）もみじ谷','参加無料',['音楽','ライトアップ'],'屋外',False,'自由参加。','芝公園もみじ谷で、滝のライトアップの中で行う音楽祭。'),
(66,'harumi-ogarden-pizza-1220','中央区','薪窯ピザ作り体験（都立晴海ふ頭公園 O.GARDEN）',[('19','2026-12-20')],'11:30〜15:30','都立晴海ふ頭公園内 O.GARDEN横','1体験1,650円（税込）',['体験','料理'],'屋外',False,'当日受付（チケットは当日10:00〜15:15販売、売り切れ次第終了）。','公園で薪窯を使ってピザを作る体験。'),
(67,'niijuku-furusato-xmas-market-2026','葛飾区','ふるさと・クリスマスマーケット（葛飾にいじゅくみらい公園）',[('19','2026-12-19')],'10:00〜16:30','葛飾にいじゅくみらい公園','未確認',['クリスマス','マーケット'],'屋外',None,'一部ワークショップは事前予約制。','公園で開かれるクリスマスマーケット。ワークショップもある。'),
(70,'popmart-wishes-come-true-roppongi-2026','港区','POP MART HOLIDAY POP UP「WISHES COME TRUE」（六本木ヒルズ）',('2026-12-16','2026-12-25'),'11:00〜21:00','六本木ヒルズ ヒルサイド2F ヒルズ カフェ/スペース','未確認',['ポップアップ','キャラクター'],'屋内',None,'入場料・事前予約は未確認。','POP MARTのホリデーポップアップ。12/25まで。'),
(71,'snoopy-christmas-popup-yurakucho-2026','千代田区','スヌーピークリスマス POP UP STORE（有楽町マルイ）',('2026-12-19','2026-12-20'),'11:00〜20:00','有楽町マルイ1F カレンダリウム','入場無料',['ポップアップ','キャラクター'],'屋内',False,'通常入店（混雑時は整理券の可能性あり）。','スヌーピーのクリスマスポップアップストア。12/21まで。'),
(72,'family-classic-vol17-xmas-2026','千代田区','音楽と映像のファミリークラシック vol.17 クリスマスコンサート（大手町KDDIホール）',[('19','2026-12-20')],'第1部12:00開演（0歳〜）／第2部14:00開演（5歳〜）','大手町KDDIホール','幼児（0〜4歳）無料、学生（5〜17歳）2,000円、大人4,000円',['音楽','コンサート'],'屋内',True,'チケット制（発売中）。','映像と一緒に楽しむ家族向けのクラシックコンサート。第1部は0歳から入れる。'),
(74,'tokyo-park-marche-christmas-2026','千代田区','TOKYO PARK MARCHE 2026 Christmas Edition（日比谷公園）',('2026-12-19','2026-12-20'),'未確認','日比谷公園 芝庭広場','入場料は未確認（参加型企画の一部は無料）',['マルシェ','クリスマス'],'屋外',None,'申込は未確認。','日比谷公園の芝庭広場で開かれるクリスマスのマルシェ。'),
(75,'tif-best-flea-handmade-1219','千代田区','ベストフリマ＆ハンドメイドマルシェ（東京国際フォーラム）',[('19','2026-12-19')],'10:00〜16:00','東京国際フォーラム','入場無料',['フリーマーケット','マルシェ'],'屋外',False,'雨天中止。','東京国際フォーラムで開かれるフリーマーケットとハンドメイドマルシェ。'),
(76,'shinjuku-chuo-park-big-flea-1219','新宿区','新宿中央公園フリーマーケット（ビッグフリマ）',[('19','2026-12-19')],'09:00〜15:00','新宿中央公園 水の広場','入場料は未確認',['フリーマーケット'],'屋外',None,'雨天中止。','新宿中央公園の水の広場で開かれるフリーマーケット。'),
(77,'toyosu-senkyakubanrai-niboshi-1219','江東区','おさかなマイスターによるにぼしの解剖講座（豊洲千客万来）',[('19','2026-12-19')],'11:00〜15:00','豊洲千客万来 食楽棟2階 いちばの広場','未確認',['体験','学び'],'屋内',None,'申込は未確認。','おさかなマイスターと一緒ににぼしを解剖する講座。'),
(79,'soseki-sanbo-take-akari-2026','新宿区','新宿区立漱石山房記念館 竹あかり展示',('2026-12-19','2026-12-20'),'16:30〜20:00','新宿区立漱石山房記念館 前庭','未確認',['ライトアップ'],'屋外',None,'月曜休館。','漱石山房記念館の前庭に竹あかりを灯す展示。12/25まで。'),
(80,'adelie-penguin-popup-kinokuniya-2026','新宿区','『虚無かわいいアデリーペンギン』POPUP SHOP（紀伊國屋書店新宿本店）',('2026-12-15','2027-01-03'),'10:00〜21:00','紀伊國屋書店新宿本店','入場料は未確認',['ポップアップ','キャラクター'],'屋内',False,'申込不要（購入制限あり）。','アデリーペンギンのキャラクターのポップアップショップ。1/3まで。'),
(81,'nerdog-popup-kichijoji-2026','武蔵野市','NERDOGキャラクターズ POP UP STORE（キラリナ京王吉祥寺）',('2026-12-15','2026-12-28'),'10:00〜21:00','キラリナ京王吉祥寺 2階 キラリナアートステージ','未確認',['ポップアップ','キャラクター'],'屋内',None,'入場料・申込は未確認。','NERDOGキャラクターズのポップアップストア。12/28まで。'),
(84,'ultraman-charapop-akihabara-2026','千代田区','ULTRAMANキャラポップストア（アトレ秋葉原）',('2026-12-18','2027-01-31'),'10:00〜21:00','バンダイナムコ Cross Store アトレ秋葉原店（アトレ秋葉原1 3F）','未確認',['ポップアップ','キャラクター'],'屋内',None,'入場料・整理券などは未確認。','ウルトラマンのキャラクターポップストア。1/31まで。'),
(85,'rilakkuma-popup-shibuya-modi-2026','渋谷区','アニメ「リラックマ」POP-UP SHOP（渋谷モディ）',('2026-12-18','2026-12-27'),'未確認','渋谷モディ1Fカレンダリウム','未確認',['ポップアップ','キャラクター'],'屋内',None,'営業時間・入場方法・撮影会の参加条件は未確認。','アニメ「リラックマ」のポップアップショップ。12/20・27に撮影会がある。12/27まで。'),
(86,'bonus-track-xmas-workwork-lab-2026','世田谷区','クリスマスワークワークラボ（下北沢 BONUS TRACK）',('2026-12-19','2026-12-20'),'11:00〜17:00','BONUS TRACK GALLERY 1＆広場（下北沢）','未確認',['ワークショップ','クリスマス'],'屋内',None,'申込は未確認。','大人から子どもまで家族で体験できるクリスマスのワークショップ。'),
(87,'kodomo-kenchikushi-himitsukichi-1219','港区','新聞紙で「ひみつ基地」を作ろう！（子ども建築士 全国キャラバン 2026）',[('19','2026-12-19')],'未確認','産業振興センター（田町）（投稿情報）','家族2名5,000円（追加1名+2,000円、年中未満無料）',['ワークショップ','学び'],'屋内',True,'親子参加必須・要申込、定員20家族程度。申込締切は未確認。','新聞紙で親子でひみつ基地を作るワークショップ。'),
(88,'uo10-uoto-10th-exhibition-2026','千代田区','魚豊十周年展 UO10.（YURAKUCHO MUSEUM）',('2026-12-19','2027-02-23'),'10:00〜20:00（金・土・日・祝は21:00まで）','YURAKUCHO MUSEUM（東京国際フォーラム地下1階）','一般・大学生2,500円、高校生1,800円、小中学生1,300円',['展示','マンガ'],'屋内',True,'すべて日時指定制。','漫画家・魚豊の十周年展。2/23まで（1/1休館予定）。'),
(89,'setaon-machinaka-xmas-1219','世田谷区','〈せたおん まちなかコンサート〉Wishing You a Merry Christmas！（玉川せせらぎホール）',[('19','2026-12-19')],'①13:30開演 ②16:00開演','玉川せせらぎホール','無料・自由席',['音楽','コンサート'],'屋内',False,'申込不要（車椅子席のみ要予約）。②16:00の回は未就学児入場不可。','無料で聴けるクリスマスコンサート。未就学児は①13:30の回へ。'),
(90,'socola-christmas-marche-2026','小金井市','SOCOLAクリスマスマルシェ（武蔵小金井）',('2026-12-19','2026-12-20'),'11:00〜18:00','SOCOLA武蔵小金井クロス クロスコート','未確認',['マルシェ','クリスマス'],'屋外',None,'詳細は掲載情報のみで未確認。','武蔵小金井駅前で開かれるクリスマスマルシェ。'),
(91,'sanriku-now-ueno-2026','台東区','三陸なう2026（上野恩賜公園）',('2026-12-19','2026-12-20'),'未確認','上野恩賜公園 竹の台広場（噴水前広場）','未確認',['グルメ','フェス'],'屋外',None,'申込は未確認。','上野公園で三陸の魅力を紹介するイベント。'),
(92,'santa-sos-wag-gallery-2026','渋谷区','SANTA SOS（WAG GALLERY・神宮前）',[('19','2026-12-20')],'11:00〜21:00','WAG GALLERY & PROJECT SPACE（神宮前4-26-28 JUNK YARD 3F）','1,500円（税込）／1名、未就学児無料',['謎解き','クリスマス'],'屋内',True,'チケット予約サイトで購入（4人1組のチーム制）。','チームで挑むクリスマスの体験型イベント。12/24まで。'),
(94,'meguro-wind-orchestra-xmas-2026','目黒区','目黒吹奏楽団 クリスマスコンサート2026（めぐろパーシモンホール）',[('19','2026-12-20')],'未確認','めぐろパーシモンホール 大ホール','未確認',['音楽','コンサート'],'屋内',None,'詳細は投稿情報のみで未確認。','市民吹奏楽団のクリスマスコンサート。詳細は投稿情報のみで未確認。'),
(95,'pharma21-popup-cosme-tokyo-2026','渋谷区','PHARMA21 POPUP「Find Your Key.」（@cosme TOKYO）',('2026-12-16','2026-12-25'),'11:00〜21:00','@cosme TOKYO ポップアップスペース1F','未確認',['ポップアップ'],'屋内',None,'入場料の記載は未確認。','原宿の@cosme TOKYOのポップアップ。サンプリングなどの企画がある。12/25まで。'),
(96,'miyashita-park-merry-kawaii-xmas-2026','渋谷区','Merry KAWAII X\'mas（MIYASHITA PARK）',('2026-12-18','2026-12-25'),'12/19・20は11:00〜21:00','MIYASHITA PARK内 渋谷区立宮下公園 芝生ひろば','入場無料',['クリスマス','マーケット'],'屋外',False,'小学生以下は保護者同伴。混雑時は入場規制の場合あり。','宮下公園の芝生ひろばで開かれるKAWAIIがテーマのクリスマスイベント。12/25まで。'),
(97,'yomiuriland-txt-magic-world-2026','稲城市','TOMORROW X TOGETHER THE MAGIC WORLD IN TOKYO（よみうりランド）',('2026-12-18','2027-02-03'),'未確認（休園日あり）','よみうりランド','入園料が必要。コラボチケット おとな2,400円、中高生2,100円、小学生・未就学児1,600円（Web販売のみ）',['遊園地','コラボ'],'屋外',True,'コラボチケットはWeb販売のみ。','よみうりランドとTOMORROW X TOGETHERのコラボイベント。2/3まで。'),
(98,'miniature-bistro-exhibition-2026','台東区','ミニチュアビストロの世界展 2026（TODAYS GALLERY STUDIO.）',('2026-12-18','2027-01-17',('2026-12-28','2027-01-04')),'土曜・祝日11:00〜18:00、日曜11:00〜17:00（月曜休館）','TODAYS GALLERY STUDIO.（浅草橋）','入場料800円、3歳以下無料',['展示','ワークショップ'],'屋内',None,'週末ワークショップは事前予約制（2,200円〜2,800円）。','料理を小さく再現したミニチュアの展示。12/28〜1/4は休館。1/17まで。'),
(100,'chiikawa-pocket-popup-seibu-2026','豊島区','ちいかわぽけっと POP UP STORE（西武池袋本店）',('2026-12-19','2027-01-17'),'10:00〜20:00','西武池袋本店 1階 特設会場（明治通り側）','入場料は未確認',['ポップアップ','キャラクター'],'屋内',True,'12/19〜1/11（1/1除く）はLINE入場整理券の対象期間。','ちいかわぽけっとのポップアップストア。1/17まで。'),
]

QUOTE = {
    1: '1. TOKYO SNOW DOME CITY（東京ドームシティ ウィンターイルミネーション2026）／2026-11-19〜2027-02-28 17:00〜24:00／東京ドームシティ全域／文京区／https://www.instagram.com/reel/DgyrVW1p-8a/／https://www.tokyo-dome.co.jp/illumination/／無料。申込は未確認',
    5: '5. ジョー マローン ロンドン「タータン テールズ」ポップアップイベント／2026-12-12〜2026-12-25 11:00〜21:00（12/25のみ20:00まで）／東急プラザ原宿「ハラカド」4F MAZE／渋谷区／https://www.instagram.com/reel/Dg2Msugzf9I/／https://www.jomalone.jp/christmas2026-popupevent／入場無料・事前予約優先（13歳以上は予約・チェックインが必要、1予約最大4名。入場時に公式LINE友だち登録が必要）',
    8: '8. 表参道 ディオール イルミネーション 2026／2026-12-01〜2026-12-27 日没〜22:00（低木は2027-01-05まで）／神宮橋交差点〜表参道交差点（ケヤキ並木）／渋谷区／https://www.instagram.com/reel/Dg4hgKATwzy/／https://omotesando.or.jp/illumi/／未確認',
    9: '9. !LLU-M!LK -2026-／2026-12-11〜2026-12-25 16:00〜22:00／代々木公園 BE STAGE／渋谷区／https://www.instagram.com/reel/Dg4hgKATwzy/／https://sd-milk.com/contents/1128384／イルミネーション観覧料金は未確認。ポップアップストアはPREMIUM MILK会員限定のオンライン整理券制',
    11: '11. ウィンターキャンドルナイト2026／2026-12-19・20 16:00〜19:00／多摩中央公園 大池前テラス・大池／多摩市／https://www.instagram.com/p/Dg4h7TWmGrQ/／https://tama-central-park.jp/event/entry-470.html／本体の入場料・申込は未確認。キャンドルホルダーぬりえワークショップ（両日10:00〜14:00）は参加費無料',
    12: '12. サンタが大学通りにやって来る！！／2026-12-19（サンタ撮影11:00〜・13:00〜、各回先着150名）／国立市大学通り（サンタ撮影：白十字前）／国立市／https://www.instagram.com/p/Dg4h7TWmGrQ/／https://kunimachi.jp/event/%e3%82%b5%e3%83%b3%e3%82%bf%e3%81%8c%e5%a4%a6%e5%ad%a6%e9%80%9a%e3%82%8a%e3%81%ab%e3%82%84%e3%81%a3%e3%81%a6%e6%9d%a5%e3%82%8b%ef%bc%81%ef%bc%81/／未確認（サンタ撮影した子どもにお菓子プレゼントあり）',
    13: '13. クリスマスパレード／2026-12-19 11:00〜・13:00〜・15:00〜／イオンモール多摩平の森 1F センターコート／日野市／https://www.instagram.com/p/Dg4h7TWmGrQ/／https://tamadairanomori.aeonmall.jp/event/6af5b3e5-95e9-4d09-87c6-a323c9f10984／未確認（各回先着30名、当日10:00より整理券配布）',
    14: '14. ハンドベル演奏＆体験会／未確認（投稿情報では2026-12-19）／未確認／八王子市（投稿情報）／https://www.instagram.com/p/Dg4h7TWmGrQ/／未確認／未確認',
    15: '15. ランタンデコ ワークショップ／2026-12-19・20（開催時刻は未確認）／モリパーク アウトドアヴィレッジ 屋内広場／昭島市／https://www.instagram.com/p/Dg4h7TWmGrQ/／https://outdoorvillage.tokyo/event/8163/／参加費300円（税込）、1日60名先着',
    18: '18. サンタクロース撮影会／2026-12-20 11:00〜・13:00〜・15:00〜（各回30分）／イオンモール多摩平の森 1F センターコート／日野市／https://www.instagram.com/p/Dg4h7TWmGrQ/／https://tamadairanomori.aeonmall.jp/event/8f2d39ee-cf40-4595-9d18-1f094e9f8e75／未確認（各回先着50名）',
    19: '19. 2026町田シバヒロマルシェ #3「クリスマスマルシェ」／2026-12-20 16:00〜20:00／町田シバヒロ／町田市／https://www.instagram.com/p/Dg4h7TWmGrQ/／https://www.odakyu.jp/romancecarmuseum/2026xmasmarche／入場無料・雨天決行',
    23: '23. 納めの観音ご縁日・羽子板市／2026-12-17〜19 9:00〜19:30（最終日は19:00まで）／浅草寺境内／台東区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.senso-ji.jp/annual_event/21.html／未確認',
    24: '24. 東急不動産 GReEN XMAS／2026-12-16〜25 点灯17:30〜22:30（12/19・20・24はクリスマス演出とシードペーパー配布）／東急プラザ表参道「オモカド」6階「おもはらの森」／渋谷区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://prtimes.jp/main/html/rd/p/000001207.000008210.html／入場無料',
    25: '25. MIDTOWN YAESU CHRISTMAS 2026／2026-11-19〜12-25 点灯16:00〜23:00（クリスマスワークショップは12/19・20）／東京ミッドタウン八重洲 1Fガレリアほか／中央区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.yaesu.tokyo-midtown.com/special/xmas/／12/19・20のワークショップは申込不要（数量限定）。クリスマスキャンドルづくり1,000円（館内で5,000円以上購入レシート提示で無料）、クリスマスカードづくりは無料',
    26: '26. しまじろう＆コラショ「ハイタッチ会」／2026-12-19 11:00／13:00／15:00登場／GiGO総本店／豊島区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://prtimes.jp/main/html/rd/p/000001240.000034930.html／未確認（参加料金・整理券等の条件は公式に記載なし）',
    28: '28. 人権プラザこどもDAY！／2026-12-19 10:00〜17:00／東京都人権プラザ セミナールームほか／港区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.my.metro.tokyo.lg.jp/w/003-20261110-277883420／参加費無料。一部プログラムは事前申込制（申込締切は2026-12-15正午で経過）。子供向け映画上映と動物皮革クラフト体験は予約不要',
    30: '30. Challenge!! Kids Disco／2026-12-19・20（LINK JAM WEEK2 11:00〜19:00の枠内。単体の実施時刻は未確認）／TAKANAWA GATEWAY CITY Gateway Park／港区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.takanawagateway-city.com/christmas2026／LINK JAMの入場料は無料。Kids Disco単体の参加方法は未確認',
    32: '32. 玉川学園 2026 Winter Illumination／全体2026-11-27〜2027-01-03。第3章2026-12-19〜23 17:00〜20:00／玉川大学・玉川学園キャンパス／町田市／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.tamagawa.jp/news/news_release/detail_26806.html／観覧無料・予約不要',
    33: '33. あったかお鍋と全国餃子まつりWinter／2026-12-15〜23 平日11:00〜21:00、土日10:00〜21:00／おかちまちパンダ広場／台東区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://gyozaya.org/events/uenopanda-winter-2026/／入場無料。飲食の価格・予約要否は未確認',
    34: '34. Dream Kawaii Winter Fair inヤマシロヤ／2026-12-19〜2027-01-03（2027-01-01は店舗休業）平日13:00〜20:00、土日祝10:00〜21:30／上野ヤマシロヤ 地階売場／台東区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.tv-tokyo.co.jp/plus/external-pr/entry/346313.html／未確認（入場料・予約の記載なし。購入特典あり）',
    35: '35. 品川プリンスホテル サンタクロースグリーティング／2026-12-19・25（19日はロビー12:00〜・18:15〜、HAPUNA 17:30〜・19:30〜。25日はロビー16:00〜、HAPUNA 19:30〜）／品川プリンスホテル メインタワー ロビーほか／港区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://prtimes.jp/main/html/rd/p/000000643.000021564.html／ロビーは宿泊・レストラン等施設利用者、HAPUNAはディナー利用者が対象。料金は未確認',
    40: '40. 有明ガーデン「サンタのレストランパーティー」／撮影会「サンタさんと写真を撮ろう！」／レストランパーティーは2026-12-19・20（グランドエール）、12/21・22（Chez コバラヘッタ）、12/23・24（TGIフライデーズ）。撮影会は2026-12-21〜25／有明ガーデン（モール2階中央吹抜広場、各レストラン）／江東区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.sankei.com/pressrelease/prtimes/O6SQNOQHGFPOJJFD3GVQIWEBKA/／撮影会は小学生以下を含むグループ対象、各日200組、事前WEB申込制、当日3,000円以上（合算可）のレシート提示が必要。レストランパーティーは対象レストランで食事をする客向け',
    42: '42. アトレ大井町 サンタクロースがやってくる／紙芝居読み聞かせ／未確認（投稿情報ではサンタは2026-12-19 11:00〜・13:00〜・15:00〜、整理券9:30配布）／アトレ大井町／品川区／https://www.instagram.com/p/Dg7PZI8JYbC/／未確認（公式特設ページで紙芝居読み聞かせの実施自体は確認できたが、大井町分の実施日は日程表が画像形式のため未確認）／未確認',
    43: '43. アトレヴィ大塚 サンタ関連イベント／未確認（投稿情報では2026-12-19・20）／アトレヴィ大塚／豊島区／https://www.instagram.com/p/Dg7PZI8JYbC/／未確認／未確認',
    44: '44. 名探偵プリキュア！ キャラクターショー／2026-12-19 ①11:00〜 ②14:00〜（各回30分程度）／南砂町ショッピングセンターSUNAMO 1F吹抜け広場／江東区／https://www.instagram.com/p/Dg7PZI8JYbC/／https://www.sunamo.jp/event/detail.html?CN=438459／観覧無料（ショー観覧の整理券配布なし。ハイタッチ会の整理券は会場入場時に配布）',
    52: '52. 世田谷のボロ市／2026-12-15・16、2027-01-15・16 9:00〜20:00／世田谷1丁目「ボロ市通り」とその周辺／世田谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://www.city.setagaya.lg.jp/02072/10108.html／未確認（駐車場なし、お子様は大人の同伴が必要と記載あり）',
    53: '53. 天王洲冬至祭「ん！」／2027-01-16・17（公式確認。投稿の2026-12-19・20開催は公式で確認できず。開催時間は未確認）／アイルしながわ（東品川2-3-2）／品川区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.tennozmarket.com/／未確認',
    54: '54. コミコミフェスタ／未確認（投稿情報では2026-12-19 11:00〜17:00）／未確認（投稿情報では品川インターシティC棟2F）／港区（投稿情報）／https://www.instagram.com/p/Dg9rfxkE0IF/／未確認／未確認（投稿情報では入場無料）',
    55: '55. 紀尾井町 冬灯り／2026-12-14〜27 18:00〜21:00／弁慶濠／港区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.tgt-kioicho.jp/event/winter-lights-at-kioicho/／観覧料無料。申込は未確認',
    56: '56. HIBIYA CHRISTMAS MARKET 2026／前期2026-12-19〜21、後期2026-12-23〜25 12:00〜19:00（12/22は開催なし）／東京ミッドタウン日比谷 B1 日比谷アーケード／千代田区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://event.lp.creema.jp/event/hibiyaxmas2026-visitors／予約不要・随時受付。入場料は未確認',
    57: '57. 下北沢クリスマス2026／EARLY CHRISTMAS MARKET／全体2026-12-09〜27 点灯16:00〜24:00。EARLY CHRISTMAS MARKETは2026-12-19・20 13:00〜22:00／下北沢駅前広場／世田谷区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.zaikei.co.jp/releases/3737652/／入場料無料。一般来場の事前申込は未確認',
    58: '58. FUDGE Christmas Market／2026-12-19・20 11:00〜18:00（20日は17:00まで）／ワールド北青山ビル／港区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://fudge.jp/fashion/feature/414445/／入場料1,500円（当日券のみ・現金のみ）、小学生以下無料',
    59: '59. りっくんランド クリスマスイベント（前日祭／クリスマスコンサート）／前日祭2026-12-19、クリスマスコンサート2026-12-20（いずれも09:30〜16:45）／陸上自衛隊広報センター りっくんランド／練馬区（郵便住所）／朝霞市栄町4-6付近（所在地）／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.mod.go.jp/gsdf/eae/prcenter/event/2026_12_19.html／入館料無料。コンサートは事前申込制（申込期間は2026-11-26〜12-09で終了）。自由席は各公演20席、当日朝9:30に整理券配布',
    60: '60. サンシャイン水族館の冬休み／2026-12-18〜2027-01-04（サンタダイバーは12/18〜25の各日11:00〜）／サンシャイン水族館／豊島区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://sunshinecity.jp/aquarium/event_performance/event/entry-39407.html／水族館入場料のみで参加可（大人2,600円〜、こども1,300円、幼児800円）。土日祝等は日時指定チケットまたは整理券の取得が推奨されている',
    62: '62. ポケモンセンター ホリデーグリーティング／メガトウキョー2026-12-19・20ほか 11:00／13:00／15:00（整理券9:30〜）、シブヤ2026-12-20 10:00（1回のみ）、トウキョーDX 2026-12-24・25ほか、スカイツリータウン2026-12-25・26ほか／各ポケモンセンター店舗内／豊島区（メガトウキョー）／渋谷区（シブヤ）／トウキョーDX・スカイツリータウンの区市は未確認／https://www.instagram.com/p/Dg9rfxkE0IF/／https://shop.pokemon.co.jp/ja/shop/pokemoncenter-megatokyo/events/202611/000684.html／当日整理券制（シブヤ店は整理券配布の記載なし、入場制限の場合あり）。参加費は未確認',
    64: '64. もみじ谷音楽祭／2026-12-19 16:30〜18:40（ライトアップ「もみじ谷の滝あかり」は2026-12-05〜25 16:30〜21:00）／芝公園（19号地）もみじ谷／港区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.tokyo-park.or.jp/park/siba/news/2026/momijidani.html／参加無料・自由参加',
    66: '66. 薪窯ピザ作り体験／2026-12-20 11:30〜15:30（公式では2026-12-06・13・20の3日間。12/06・13回は終了済み）／都立晴海ふ頭公園内 O.GARDEN横／中央区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.o-garden.tokyo/post/taiken-pizza-202612／1体験1,650円（税込）。当日受付（体験チケットは当日10:00〜15:15販売、売り切れ次第終了）',
    67: '67. ふるさと・クリスマスマーケット／2026-12-19 10:00〜16:30／葛飾にいじゅくみらい公園／葛飾区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.lc-kanamachi.com/／未確認（一部ワークショップは事前予約制）',
    70: '70. HOLIDAY POP UP「WISHES COME TRUE」（POP MART）／2026-12-16〜25 11:00〜21:00／六本木ヒルズ ヒルサイド2F ヒルズ カフェ/スペース／港区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://prtimes.jp/main/html/rd/p/000000045.000062707.html／未確認（入場料・事前予約の記載なし）',
    71: '71. スヌーピークリスマス POP UP STORE／2026-12-03〜21 11:00〜20:00（最終日は19:00まで）／有楽町マルイ1F カレンダリウム／千代田区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://town.snoopy.co.jp/item/original/yuraku2026.html／入場無料。事前予約整理券の対象日は12/03・04・05・12のみ（残り期間は通常入店、混雑時は整理券の可能性あり）',
    72: '72. 音楽と映像のファミリークラシック vol.17 クリスマスコンサート／2026-12-20 第1部12:00開演（0歳〜）／第2部14:00開演（5歳〜）／大手町KDDIホール／千代田区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://maoito.info/2025/12/10/2026-12-20%e3%8a%90%e9%9f%b3%e6%a5%bd%e3%81%a8%e6%98%a0%e5%83%8f%e3%81%ae%e3%83%95%e3%82%a1%e3%83%9f%e3%83%aa%e3%83%bc%e3%82%af%e3%83%a9%e3%82%b7%e3%83%83%e3%82%af%e3%82%af%e3%83%aa%e3%82%b9%e3%83%9e/／幼児（0〜4歳）無料、学生（5〜17歳）2,000円、大人（18歳〜）4,000円。チケット発売中',
    74: '74. TOKYO PARK MARCHE 2026 Christmas Edition／2026-12-19・20（開催時間は未確認）／日比谷公園 芝庭広場／千代田区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.sumidagawa.market/christmas2026／入場料は未確認（参加型企画の一部は参加無料）',
    75: '75. ベストフリマ＆ハンドメイドマルシェ／2026-12-19 10:00〜16:00／東京国際フォーラム／千代田区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://gladmarche.jp/tif.html／入場無料（雨天中止）',
    76: '76. 新宿中央公園フリーマーケット（ビッグフリマ）／2026-12-19 09:00〜15:00／新宿中央公園 水の広場／新宿区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.tmc-dx.org/area/shinjuku.html／入場料は未確認（雨天中止）',
    77: '77. おさかなマイスターによるにぼしの解剖講座／2026-12-19 11:00〜15:00／豊洲千客万来 食楽棟2階 いちばの広場／江東区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://central-wholesale-market-pr.com/tanoshimu/202612-eventlist/／未確認',
    79: '79. 新宿区立漱石山房記念館 竹あかり展示／2026-12-02〜25 16:30〜20:00（月曜および12/08〜11は休館）／新宿区立漱石山房記念館 前庭／新宿区／https://www.instagram.com/p/Dg9rfxkE0IF/／https://www.pref.kumamoto.jp/soshiki/1/190555.html／未確認',
    80: '80. 『虚無かわいいアデリーペンギン』POPUP SHOP ～限界ギリギリお仕事コレクション～／2026-12-15〜2027-01-03 10:00〜21:00／紀伊國屋書店新宿本店／新宿区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://prtimes.jp/main/html/rd/p/000000390.000048489.html／申込不要。入場料は未確認（購入制限あり）',
    81: '81. NERDOGキャラクターズ POP UP STORE／2026-12-15〜28 10:00〜21:00／キラリナ京王吉祥寺 2階 キラリナアートステージ／武蔵野市／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://prtimes.jp/main/html/rd/p/000000035.000037656.html／未確認（入場料・申込の記載なし）',
    84: '84. ULTRAMANキャラポップストア／2026-12-18〜2027-01-31 10:00〜21:00／バンダイナムコ Cross Store アトレ秋葉原店（アトレ秋葉原1 3F）／千代田区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://m-78.jp/news/post-8075／未確認（入場料・整理券等の記載なし）',
    85: '85. アニメ「リラックマ」POP-UP SHOP／2026-12-18〜27（12/20・27に撮影会あり）／渋谷モディ1Fカレンダリウム／渋谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://www.aniplex.co.jp/lineup/rilakkuma/news/detail/?id=71832／未確認（営業時間・入場方法・撮影会の参加条件は公式に記載なし）',
    86: '86. クリスマスワークワークラボ／2026-12-19・20 11:00〜17:00／BONUS TRACK GALLERY 1＆広場（下北沢）／世田谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://note.com/bonustrack_skz/n/n26986b7b2fde／未確認（公式に「ご家族で体験」「大人からお子様まで」と記載あり）',
    87: '87. 新聞紙で「ひみつ基地」を作ろう！（子ども建築士 全国キャラバン 2026）／2026-12-19（開始時刻は未確認）／未確認（投稿情報では産業振興センター（田町））／港区（投稿情報）／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://miraicraft.net/caravan2026-join／家族2名5,000円（追加1名+2,000円、年中未満無料）、親子参加必須・要申込、定員20家族程度。申込締切は未確認',
    88: '88. 魚豊十周年展 UO10.／2026-12-19〜2027-02-23 10:00〜20:00（金・土・日・祝は21:00まで、2027-01-01休館予定）／YURAKUCHO MUSEUM（東京国際フォーラム地下1階）／千代田区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://uo10.jp／すべて日時指定制。一般・大学生2,500円、高校生1,800円、小中学生1,300円',
    89: '89. 〈せたおん まちなかコンサート〉Wishing You a Merry Christmas！／2026-12-19 ①13:30開演 ②16:00開演／玉川せせらぎホール／世田谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://www.setagayamusic-pd.com/en/event/12377.html／無料・自由席、申込不要（車椅子席のみ要予約）。②16:00の回は未就学児入場不可',
    90: '90. SOCOLAクリスマスマルシェ／2026-12-19・20 11:00〜18:00（掲載情報・公式未確認）／SOCOLA武蔵小金井クロス クロスコート／小金井市／https://www.instagram.com/p/Dg9mVV-Gs4l/／未確認／未確認',
    91: '91. 三陸なう2026／2026-12-19・20（開催時間は未確認）／上野恩賜公園 竹の台広場（噴水前広場）／台東区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://camp-fire.jp/projects/999168/view／未確認',
    92: '92. SANTA SOS／2026-12-20〜24 11:00〜21:00（月曜のみ11:00〜18:00）／WAG GALLERY & PROJECT SPACE（神宮前4-26-28 JUNK YARD 3F）／渋谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://prtimes.jp/main/html/rd/p/000000206.000039931.html／1,500円（税込）／1名、未就学児無料。チケット予約サイトで購入（4人1組のチーム制）',
    94: '94. 目黒吹奏楽団 クリスマスコンサート2026／2026-12-20（非公式情報・公式未確認。開演時刻は未確認）／めぐろパーシモンホール 大ホール／目黒区／https://www.instagram.com/p/Dg9mVV-Gs4l/／未確認／未確認',
    95: '95. PHARMA21 POPUP「Find Your Key.」／2026-12-16〜25 11:00〜21:00／@cosme TOKYO ポップアップスペース1F／渋谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://prtimes.jp/main/html/rd/p/000000014.000187232.html／未確認（入場料の記載なし。サンプリング等の企画あり）',
    96: "96. Merry KAWAII X'mas／2026-12-18〜25（12/18 18:00〜21:00、12/19・20 11:00〜21:00、12/21〜25 11:00〜20:00）／MIYASHITA PARK内 渋谷区立宮下公園 芝生ひろば／渋谷区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://kawaiilab.asobisystem.com/news/detail/98812／入場料無料（小学生以下は保護者同伴。混雑時は入場規制の場合あり）",
    97: '97. TOMORROW X TOGETHER ＜STEAL THE WIND＞ THE MAGIC WORLD IN TOKYO よみうりランド／2026-12-18〜2027-02-03（期間中休園日あり）／よみうりランド／稲城市／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://www.yomiuriland.com/event/txt_steal_the_wind/／イベント参加には入園料が必要。コラボチケット（入園券＋乗車券＋ステッカー）おとな2,400円、中高生2,100円、小学生／シニア1,600円、未就学児1,600円（Web販売のみ）',
    98: '98. ミニチュアビストロの世界展 2026／2026-12-18〜2027-01-17 平日・日曜11:00〜17:00、土曜・祝日11:00〜18:00（月曜休館、2026-12-28〜2027-01-04休館）／TODAYS GALLERY STUDIO.／台東区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://tgs.jp.net/event/miniature-bistro/／入場料800円、3歳以下無料。週末ワークショップは事前予約制（2,200円〜2,800円）',
    100: '100. ちいかわぽけっと POP UP STORE／2026-12-19〜2027-01-17 10:00〜20:00／西武池袋本店 1階 特設会場（明治通り側）／豊島区／https://www.instagram.com/p/Dg9mVV-Gs4l/／https://prtimes.jp/main/html/rd/p/000000049.000156996.html／入場料は未確認。2026-12-19〜2027-01-11（1/01除く）はLINE入場整理券の対象期間とされている（整理券の条件は公式案内が画像中心のため未確認）',
}

WEEKENDS = {'19': ('2026-12-19', '2026-12-20'), '26': ('2026-12-26', '2026-12-27'), '102': ('2027-01-02', '2027-01-03'),
            '109': ('2027-01-09', '2027-01-10', '2027-01-11'), '116': ('2027-01-16', '2027-01-17'), '123': ('2027-01-23', '2027-01-24')}
EXTRA_CLOSED = {98: ('2027-01-11',)}   # 月曜休館


def _occs(n, spec):
    if isinstance(spec, list):
        return [D(*x) for x in spec]
    start, end = spec[0], spec[1]
    closed = spec[2] if len(spec) > 2 else None
    out = []
    for w, days in WEEKENDS.items():
        ok = [d for d in days if start <= d <= end and not (closed and closed[0] <= d <= closed[1]) and d not in EXTRA_CLOSED.get(n, ())]
        if ok:
            out.append(D(w, ok[0], ok[-1]))
    return out


for n, slug, ward, name, spec, time, venue, price, cats, io, req, note, desc in T:
    line = QUOTE[n]
    f = line.split('／')
    off = next((x for x in f if x.startswith('https://') and 'instagram.com' not in x), None)
    url = off or next(x for x in f if x.startswith('https://'))
    cats = [cats] if isinstance(cats, str) else list(cats)
    E(slug, ward, 'issue185.txt', name, url, _occs(n, spec), time, venue, price, '',
      desc + '（競合の掲載情報。公式ページでの確認はしていない）', cats, io, req, note, [line],
      'B', 'unspecified', f'競合チェック#185で子連れ向けとして挙がった{name}を、利用者の指定により公式未確認のまま掲載', ' '.join(['unknown'] * 8),
      ['競合の掲載情報のみで公式未確認'] * 8,
      f'競合が子連れ向けに紹介した催し（{venue}）', '公式ページでの確認はしていないため、日時・料金・申込は出かける前に公式で確認が必要')

SPECS = [dict(_r) for _r in SPECS_RAW]
NEW_IDS = [s['id'] for s in SPECS]
SHARDS = {w: f'{w}-events-lead84-20261216.json' for w in ('2026-12-19', '2026-12-26', '2027-01-02', '2027-01-09', '2027-01-16', '2027-01-23')}
HELD = {
    'ao-kitaaoyama-santa': 'Ao 北青山 サンタ（#185の37）。開催日が未確認で、どの週末にも置けないため保留。',
    'teddy-bear-museum-workshop': 'TEDDY BEAR MUSEUM WORKSHOP（#185の63）。開催日が「2026年12月」のみで具体日が未確認のため保留。',
    't-rog-dream-tennis-camp-1220': 'T-ROGドリームテニスキャンプ（#185の78）。事前申込制で申込締切（12/10正午）を過ぎているため載せない（申込終了は載せない運用ルール）。',
    'ohguno-illumination-2026': '大久野イルミネーション（#185の16、日の出町）。日の出町はサイトの対象地域（23区＋多摩の市）に入っていないため載せない。',
    'holiday-market-nanoblock-and-st': 'HOLIDAY MARKET powered by nanoblock（#185の61）。既存の「HOLIDAY MARKET 2026 @and ST TOKYO」と同じ催しのため追加しない。',
}
GENERATED = '2026-12-16T09:00:00+09:00'

def _src_desc(page):
    return '競合チェックIssue #185（Museが作成）の本文引用。2026-12-16にGitHub APIで取得しresearch/2026-11-20-thin-wards/pages/に不変保存。公式ページでの確認はしていない（2026-12-16 利用者指定：競合・前年チェックは無条件で載せる）。'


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
        ver = {'id': s['id'], 'status': 'verified', 'source': s['url'], 'source_kind': 'competitor_listing', 'verified_on': CHECKED,
               'fields': {'name': 'pass', 'date': 'pass', 'venue': 'pass', 'time': 'unknown', 'price': 'unknown',
                          'reservation': 'unknown', 'official_url': 'unknown'},
               'corrections': {}, 'note': NOTE_AUDIT, 'evidence': ev}
        dec = {'candidate_id': s['id'], 'name': s['name'], 'ward': s['ward'], 'decision': 'published', 'family_fit': fit,
               'positive_signals': s['positive'], 'negative_signals': ['global_source_audit_pending'],
               'hard_exclusion': None, 'exclusion_type': None, 'primary_reason_code': 'family_value_high',
               'reason_codes': ['family_value_high'], 'reasons': [s['reason']],
               'evidence': [{'url': s['url'], 'basis': 'competitor listing (Issue #185) only; no official confirmation (user instruction 2026-12-16); 23 ward completeness not asserted'}],
               'override_reason': s.get('override', ''),
               'discovery_sources': [s['discovery'] or {'channel': 'ai_cross', 'kind': 'ai_cross_search', 'url': s['url']}]}
        out.setdefault(s['week'], []).append((event, ver, dec))
    return out



def build(data_dir, pages_dir):
    d = pathlib.Path(data_dir)
    derived = derive(pages_dir)
    m = S.jload(d / 'manifest.json')
    prior = sum(x['count'] for x in m['weekends'])
    for week, items in derived.items():
        n = len(items)
        S.jdump(d / SHARDS[week], [i[0] for i in items])
        w = S.jload(d / f'{week}.json')
        w['event_files'] = list(w['event_files']) + [SHARDS[week]]
        cov = w['coverage']
        cov['candidate_count'] += n
        cov['published_count'] += n
        for ward in sorted({i[0]['ward'] for i in items}):
            k = sum(1 for i in items if i[0]['ward'] == ward)
            is_ward = ward.endswith('区')
            munis = cov.setdefault('municipalities', [])
            row = next((r for r in (cov['wards'] if is_ward else munis) if r['ward'] == ward), None)
            if row is None and is_ward:
                raise SystemExit(f'ward row missing: {ward}')
            if row is None:
                row = {'ward': ward, 'candidate_count': 0, 'published_count': 0, 'note': '多摩拡張（v1.41）の初回。'}
                munis.append(row)
            row['candidate_count'] += k
            row['published_count'] += k
            row['note'] += f' 2026-12-16 競合チェック#185の掲載どおり{k}件を非破壊追加（公式未確認・利用者指定）。'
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
        run['lead84_addition_20261216'] = {
            'kind': 'competitor_listed_events_without_official_confirmation', 'added_ids': [i[0]['id'] for i in items],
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
        'run_id': 'lead84-addition-20261216', 'run_type': 'manual_competitor_listing_lead84_addition',
        'status': 'competitor_listing_publication', 'as_of_jst': '2026-12-16', 'executed_at': m['generated'],
        'base_data_production_sha': BASE, 'target_weekends': sorted(derived),
        'prior_active_week_records': prior, 'candidate_active_week_records': prior + len(NEW_IDS), 'added_weekly_records': len(NEW_IDS),
        'new_event_ids': NEW_IDS, 'held_not_published': sorted(HELD), 'excluded_decisions_recorded': [],
        'existing_event_records_physically_deleted': 0, 'image_only_updates': 0,
        'source_failures_remain_unverified': True, 'global_source_audit_complete': False,
        'full_23_ward_25_source_audit_complete': False,
        'note': '競合チェック#185の残り（lead83で載せなかった分）を、利用者の指定（2026-12-16：競合・前年チェックは無条件で載せ、公式確認も省く）によりIssueの掲載内容のまま追加した。開催日不明2件・申込終了1件・既存と重複1件・対象地域外（日の出町）1件は除外。'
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
