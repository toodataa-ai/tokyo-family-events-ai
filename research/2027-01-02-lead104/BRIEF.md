# 2/6週（2027-02-06 土・02-07 日）の探索班への指示（窓送り lead104）

目的: 東京23区の子連れイベントサイト。掲載の窓を1週送り、新しい週 2027-02-06(土)〜02-07(日) を加える。担当区の
「2/6または2/7に開催される」子ども・親子・家族向けの行事を、公式ページの本文で確認できたものだけ仕様(spec)にする。

## 厳守
- 主催者・自治体への問い合わせ禁止。git操作は禁止（コミットはしない）。既存ファイルを変更しない。書いてよいのは次の2か所だけ:
  - 公式ページの保存先: /home/claude/tokyo-family-events-ai/research/2026-11-20-thin-wards/pages/l104_<班>_<連番2桁>_<英字名>.html
    （`curl -sL -m 30 -A "Mozilla/5.0" -o <path> <URL>` で取得。JavaScriptで本文を描画するページは本文が空になるので採用しない。PDFは pdftotext で .txt にして同じ場所へ）
  - 仕様の出力: /home/claude/tokyo-family-events-ai/research/2027-01-02-lead104/specs_<班>.json
- 掲載するのは週末（土日）開催の行事のみ。平日だけ・2/11(祝)だけの行事は載せない。期間型の展示は 2/6か2/7に実施日が含まれ、その日に行けるものは載せてよい。
- 載せない: 住民限定、申込・抽選の締切が過ぎたもの（2027-01-02時点。締切前の抽選は可）、受付終了・満員のもの、一般向け（子ども向けの明記がない）、買い物特典だけ、保護者向け講座、中止・延期、公式本文で日付を確認できないもの（例年表記だけ）。
- 根拠はまとめサイト・報道・SNS・他AIの要約ではなく、区・主催者の公式ページ（または主催者名義のプレスリリース）の本文だけ。
- 参加費など本文にない項目は「不明」と書き値を作らない（price_field は 'unknown' 等、既存specの例に合わせる。tools/lead101_addition_20261121.py の derive() が price_field を fields.price に入れる）。
- 事前申込制なら reservation.required=true、note に締切日を「締切◯月◯日」の形で書く。書かれていなければ「締切の記載なし（定員に達し次第終了）」など公式の書き方で。抽選なら「抽選」と締切日。
- child_target 'A' は basis が child_program（子ども・親子向けの行事と公式に明記）のときだけ。all_ages/unspecified/age_eligible は最大 B（tools/suginami_addition_20261118.py の family_fit を読んで確認）。

## 仕様の形
見本: research/2026-12-28-lead101/specs_week130.json の "specs" の1件（全キーを同じにする）。JSONは {"specs":[...], "held":{名前:理由}, "dropped":{}}。
- id: `verified-YYYYMMDD-l104-<班>-NN`（YYYYMMDD は開催開始日。全体で一意）、week は "2027-02-06"、date/end は ISO、period は "2/6" や "2/6〜7"。
- page は保存したファイル名（ディレクトリ抜き）、url は公式ページURL。quotes は本文からの逐語引用（空白を除いて一致、各12文字以上）で、日付・対象・料金（あれば）・申込を裏づけるもの。必ず自分で検証すること:
  `cd /home/claude/tokyo-family-events-ai && python3 -I -c "import sys; sys.path.insert(0,'tools'); import lead101_addition_20261121 as L"` は使わず、tools/lead101_addition_20261121.py の `_page_text` と同じ処理（<h1以降、script/style除去、タグ除去、空白除去）で各 quote が含まれることを確認する。
- image は、そのページのHTMLに実在する行事固有の画像URLだけ（共通ロゴ・共通バナー・他の行事と共有の画像は空 ""）。
- axes は [等級, 理由] の組。overall は各軸と basis に整合させる（見本のとおり。理由・comparison は日付入りでレコードごとに一意）。
- held には「載せなかった候補の名前: 理由（確認できなかった点）」を入れる。

## 進め方
1. 担当区ごとに WebSearch と公式サイトの一覧（イベントカレンダー・児童館/子育て施設・図書館・公園・博物館・区の観光協会など）で 2/6・2/7 の行事を探す。詳細ページを curl で保存して本文を読む。
2. 確認できたものだけ spec にする。1区あたり0件でもよい（該当なしなら held か、何も書かない）。
3. 完了したら、出力ファイルのパスと、区ごとの「見た範囲／見られなかった範囲（取得失敗の区・URL）」、登録件数、held件数を短く報告する。
