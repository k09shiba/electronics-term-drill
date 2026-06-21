# cq-term-drill

エレクトロニクス用語（CQ出版「エレクトロニクス用語辞典」Web版）を暗記するための学習アプリ。
**解説文を問題にして用語名を答える**ことが目的。

## これは何

- `scraper/` … サイトから用語と解説を取得し、解説中の用語名を伏字にして `data/terms.json` を作る。
- `data/` … スクレイパ出力。
- `app/` … 単一HTMLの学習・テストアプリ（データ確定後に実装）。
- `docs/` … 要件・データ仕様・アプリ仕様・決定ログ。
- `CLAUDE.md` … Claude Code 用の作業憲法（毎セッション読まれる）。

## はじめかた（Claude Code）

1. このフォルダを Claude Code で開く（CLAUDE.md が自動で文脈に入る）。
2. まず試走：
   ```
   cd scraper
   pip install -r requirements.txt
   python scrape.py --limit 3
   ```
   出力されるサンプルの解析・伏字を確認（チェックポイント G1）。
3. 問題なければ全件：
   ```
   python scrape.py
   ```
   `data/terms.json` が生成される（G2：件数・stub数を確認）。
4. アプリ仕様（docs/app-spec.md）を確認・サインオフ（G3）。
5. `app/index.html` を実装（G4）。

## 重要

- サイトは Shift-JIS。スクレイパは cp932 でデコードする。
- 取得HTMLは `scraper/cache/` にキャッシュされ、再実行で再取得しない（サーバに優しく）。
