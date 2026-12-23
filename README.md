# keepy-site

事業者 Keepy のサイト（App Store での販売元名は Keepy (Japan)）。アプリごとのページは下のフォルダに置く。**GitHub Pages が `main` を直配信**しているため、`main` への push ＝即公開。

- 公開URL: **https://keepy.jp**（カスタムドメイン・`CNAME` 参照。2026-07-18 に github.io から移行・HTTPS 有効）
- リポジトリ: https://github.com/moratnek/keepy-site

## ファイル構成（2026-12-23・事業者のサイトに作り替え）

```
index.html      — 事業者のトップ（アプリのカード・運営者情報・お問い合わせ）
about.html      — 運営者情報（日英）
press.html      — プレスの入口（アプリごとの資料へ）
404.html        — 存在しないアドレスの受け皿（どの深さでも出るので、参照は全部 / から書く）
site.css        — 上の 4 枚の骨組み
<名前>.html     — 2026-12 までの Keepy のページの場所。/keepy/ へ送るだけのページ（25 枚・期限なしで残す）
                  manual.html は、#backup のような印が付いて来た人を /keepy/manual-backup.html へ送る
sitemap.xml     — ページを足したら直す

keepy/          — Keepy（アプリ）のページ
  index.html      アプリ紹介／features.html 機能を見る／start.html 使い始める
  manual.html     マニュアルの目次／manual-<節の名>.html 各節（13 ページ）
  guide.html      引き継ぎガイド（#handover＝アプリの案内の着地先。変えない）
  family.html・family-phone・family-file・family-lost  ご家族の方へ
                  （family.html は、アプリが作る引き継ぎガイドに印刷するアドレス。変えない）
  support.html・security.html・privacy.html・tokushoho.html・press.html
  keepy.css・keepy.js   Keepy のページの共通スタイルとメニュー
  images/・img/         画面の画像

fonts/          — 本文書体 BIZ UDPGothic（全ページで / から読む。中身は触らない）
img/            — favicon・公式の App Store バッジ・共有用の画像
                  ogp.png＝Keepy のページ用（SNS に共有済み。動かさない）／ogp-top.png＝事業者のページ用
                  logo-keepy.svg＝事業者のロゴ／logo-keepy-small.svg＝小さい所用（かすれ無し・ページの左上）／logo-keepy.png＝構造化データ用
press/          — Keepy の報道向けの素材（動かさない）
docs/           — 内部の設計メモ（.gitignore 対象・公開されない）
tools/          — 点検の道具（下）
```

ほかのアプリのページも、アプリごとのフォルダに置く。まだ公開していないアプリの名前は、このリポジトリのどこにも書かない（リポジトリも README も公開されている）。

## 公開の前に必ず動かす

```bash
python3 tools/check_site.py            # リンク切れ・転送・計測の札・バッジ・宛先・著作権表示など
python3 tools/make_sizes.py --check    # 画像の宣言と実寸（keepy/）
python3 tools/check_labels.py          # 「」の中の名前がアプリにあるか（keepy/）。2026-12-23 の時点で、前からの 11 件が出る＝増えていないかを見る
```

手元で見るときは `python3 -m http.server`（参照が / から始まるので、ファイルを直接開くと崩れる）。

## App Store のボタン

- Apple 公式のバッジ（英語版・`/img/badge-app-store-en-black.svg`）を全ページで使う（2026-12-23）。文字のボタンに戻さない
- Apple の決まり＝高さ 40px 以上・まわりに高さの 1/4 以上の余白・変形／動き／影／色替えをしない（.rise の中に入れない）
- Apple のクレジットの行は、トップのフッターに 1 回だけ
- 例外は keepy/press.html の「アプリの基本情報」のアドレスだけ（記事を書く人が写し取るため）
- 次のアプリが App Store に出た日に直す所：トップ（2 枚目のカード・題名の下の説明・バッジの扱い・クレジット）／404 の道／運営者情報（アプリの行・サポート）／プレスの入口／sitemap.xml

## デザイン（2026-08-12 刷新）

- クリーム地（`#FBF7EF`）＋**インディゴ1色**のアクセント。テラコッタはアプリアイコンの中だけ
- ヘッダーは**画面の上に浮くピル型ナビ**（全ページ共通）。800px 以下はハンバーガー→全画面メニュー
  - **中身は全ページ同じ6項目**（アプリ紹介・使い始める・設定する・ご家族の方へ・安全のしくみ・サポート）。
    ページごとに項目を変えない。いま見ているページはインディゴ＋淡い下地で示す
  - ダウンロード導線は**ヘッダーに置かない**（2026-08-12 に撤去）。フッターに1つ置く（index・features・guide は本文にあるので、フッターには置かない）
  - **ナビは `position: fixed` ＝場所を取らない**ので、下位ページは `<body class="has-nav">` で
    上の余白を確保する。これを外すと本文がナビの下に潜る
- 試作と比較検討の記録は `docs/redesign/`
  （proto_soft / proto_taste / proto_hybrid / nav_options / nav_options2）

## App Store 申請で使用している URL

- プライバシーポリシー: `https://keepy.jp/keepy/privacy.html`（App Store Connect を直すまでは、古い `https://keepy.jp/privacy.html` から転送される）
- サポート: `https://keepy.jp/keepy/support.html`（同じく `https://keepy.jp/support.html` から転送）

## 編集時のルール

- **共通の見た目（ヘッダー・フッター・基本色）は `keepy.css` を1回直す**。各ページの `<style>` に複製しない
  （2026-08-05 に単一ソース化。それ以前は7ページに手で複製されていた）
- **本文書体は BIZ UDPGothic（2026-08-14 導入）。ウェイトは 400 と 700 の2本しか無い**
  - `font-weight: 500` は 400 に、`600` / `800` は 700 にブラウザが丸める。
    **新しく書くときは 400 か 700 で考える**（既存ページに残る 500/600/800 の記述は、
    別書体に戻したとき階調を復元できるよう、あえてそのままにしてある）
  - **`fonts/` は Google Fonts が配信する unicode-range 分割ファイルを丸ごと持ってきたもの**。
    ブラウザはページに出てくる文字を含むファイルだけを読む（全 3.92MB が落ちるわけではない）。
    **全文字ぶん揃えてあるので、文言を増やしても字が欠けることはない**
  - 外部への通信は、計測の札（Cloudflare Web Analytics・Cookie なし）だけ。書体も CDN から読まない
- **`keepy/keepy.css` を直したら、keepy/ の全27ページの `?v=` を1つ上げる**（キャッシュ破棄。2026-12-23 に v=7）。
  `site.css` を直したら、いちばん上の4枚の `?v=` を上げる
- **画像は 750px にリサイズして置く**（最大表示幅 220px × Retina 3x に十分。原寸を置くと1枚 2MB 超になる）。
  `<img>` には `width`/`height` 属性と `loading="lazy"` を付ける。
  **生成＝`python3 tools/make_sizes.py <原本 1320×2868> keepy/images/<name>.png`**（750/422/211・`keepy/images/` は高さ 1630・`keepy/img/` は 1629・シャープ処理なし）／**照合＝`python3 tools/make_sizes.py --check`**（全ページの宣言と実寸）。撮り方・罠・差し替えの手順＝Claude スキル `capture-marketing-screenshots`（2026-09-02 新設。それまでこの手順は daily 2026-08-22 にしか無かった）
- 料金・機能の記述は**アプリの実態と一致させる**（無料枠=サブスク3件/カード1枚/資産1件・**¥3,480 買い切り**）。📜 2026-09-11 に ¥2,480 → ¥3,480 へ値上げ済み（この行は 2026-09-20 まで ¥2,480 のままだった＝**従うと公開中のページを古い価格に戻してしまう**）
- 外部リンクの `target="_blank"` には `rel="noopener"` を付ける
- フッターの **Logo.dev 帰属表示は必須**（無料プランの商用利用条件・2026-08-04 追加）
- ⚠️ **アプリの最低 iOS を上げたら、FAQ「古いiPhoneでも使えますか？」を直す**（2026-08-12 追加）。
  いまは「対応していない端末ではインストールできません」と言い切れるが、これは **Keepy が 1.0 で過去バージョンが無いから**。
  一度でも配信したあとに最低 iOS を上げると、**入手済みの人は「最後に互換性のあるバージョン」を入れられる**ようになり、この一文が不正確になる。
  なお **機種名は書かない方針**（2026-08-12 Kentaro 判断）

## ✅ 完了（2026-09-11）— この節は履歴です

> ダウンロード導線の公開（1.0＝2026-08-23）と ¥2,480 → ¥3,480 の値上げ（2026-09-11）は**どちらも完了**。
> 実測（2026-09-20）＝公開中の index.html に実 URL が 2 本・「準備中」0 件・`¥3,480` が 2 か所・`¥2,480` は 0 件。
