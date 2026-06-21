#!/usr/bin/env python3
"""
cq-term-drill scraper

CQ出版「エレクトロニクス用語辞典」Web版から用語と解説を取得し、
解説中の用語名・英語・表記ゆれを伏字にした data/terms.json を生成する。

仕様は docs/data-spec.md を正とする。実行前に CLAUDE.md のチェックポイントを参照。

使い方:
    pip install -r requirements.txt
    python scrape.py --limit 3      # G1: まず3語だけ試走して目視確認
    python scrape.py                # G2: 全件取得（キャッシュを使うので再実行は速い）

サーバに優しく: 取得済みHTMLは cache/ に保存し再取得しない。新規取得時のみ sleep。
"""
import argparse, json, os, re, sys, time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://www.cqpub.co.jp/term/"
INDEX_KANA  = BASE + "term3.htm"   # カナ索引（ア〜ン）
INDEX_ALPHA = BASE + "term2.htm"   # アルファベット索引（A〜Z）
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
OUT = os.path.join(HERE, "..", "data", "terms.json")
PLACEHOLDER = "［　？　］"
SECTION_CHARS = (
    set("アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワン")
    | set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
)
HREF_BLOCK = {"default.htm", "term2.htm", "term3.htm"}
UA = {"User-Agent": "cq-term-drill/1.0 (personal study tool; contact: local)"}
SLEEP = 0.6  # 新規取得の間隔（秒）


def fetch(url, sleep=True):
    """cp932でデコードして本文を返す。cache/ に保存し再取得しない。"""
    os.makedirs(CACHE, exist_ok=True)
    name = url.rsplit("/", 1)[-1] or "index.htm"
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        with open(path, "rb") as f:
            return f.read().decode("cp932", errors="replace")
    if sleep:
        time.sleep(SLEEP)
    r = requests.get(url, headers=UA, timeout=20)
    r.raise_for_status()
    with open(path, "wb") as f:
        f.write(r.content)
    return r.content.decode("cp932", errors="replace")


def split_term_en(text):
    """'用語名（english）' -> (用語名, english)。英語が無ければ ('用語名', '')。
    全角カッコ優先、無ければ半角カッコも試みる（term2.htm の一部エントリが半角）。"""
    text = text.strip()
    m = re.match(r"^(.*?)（(.*)）\s*$", text)
    if not m:
        m = re.match(r"^(.*?)\(([^)]*)\)\s*$", text)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return text, ""


def parse_index(html):
    """インデックスから [{section, term, english, slug, url}] を返す（重複除去）。"""
    soup = BeautifulSoup(html, "html.parser")
    section = None
    out, seen = [], set()
    for node in soup.descendants:
        # セクション見出し（1文字カタカナ or 大文字アルファベット）
        if isinstance(node, str):
            s = node.strip()
            if len(s) == 1 and s in SECTION_CHARS:
                section = s
            continue
        if getattr(node, "name", None) != "a":
            continue
        href = (node.get("href") or "").strip()
        text = node.get_text().strip()
        if not href or href.startswith("#"):
            continue
        if not href.endswith(".htm") or href in HREF_BLOCK or href.startswith("index"):
            continue
        if len(text) <= 1:
            continue
        term, en = split_term_en(text)
        if not term:
            continue
        key = (term, en, href)
        if key in seen:
            continue
        seen.add(key)
        out.append({"section": section, "term": term, "english": en,
                    "slug": href, "url": urljoin(BASE, href)})
    return out


FOOTER_HINTS = ("用語検索インデックスへ戻る", "Copyright", "トランジスタ技術編集部")


def parse_detail(html, term, english):
    """解説ページ -> (explanation, related, has_explanation)。"""
    soup = BeautifulSoup(html, "html.parser")
    lines = [ln.strip() for ln in soup.get_text("\n").split("\n")]
    lines = [ln for ln in lines if ln]

    body, related = [], []
    heading_dropped = False
    title_forms = {term, f"{term} （{english}）".strip(), f"{term}（{english}）".strip()}
    for ln in lines:
        if ln.startswith("用語検索"):
            continue
        if any(h in ln for h in FOOTER_HINTS):
            break  # フッタ以降は無視
        if not heading_dropped and (ln in title_forms or ln.startswith(term)):
            heading_dropped = True
            continue
        if ln.startswith("[") or ln.startswith("［") or ln.startswith("→"):
            m = re.match(r"^[\[\［]\s*(.*?)\s*[\]\］]\s*→?\s*(.*)$", ln)
            if m:
                related.append({"type": m.group(1).strip(), "term": m.group(2).strip()})
            else:
                related.append({"type": "", "term": ln.lstrip("→ ").strip()})
            continue
        body.append(ln)

    explanation = "\n".join(body).strip()
    # stub判定: 本文が空、または非常に短く参照だけ
    has = bool(explanation) and len(re.sub(r"\s", "", explanation)) >= 6
    return explanation, related, has


def surface_forms(term, english):
    """伏字対象の表層形（日本語は通常、英語はIGNORECASEで別扱い）。"""
    jp = set()
    for s in (term,):
        if not s:
            continue
        jp.add(s)
        jp.add(s.replace("・", ""))
        jp.add(s.replace("・", " "))
        jp.add(s.replace(" ", "").replace("　", ""))
    jp = {x for x in jp if len(x) >= 2}
    en = set()
    if english:
        en.add(english)
        en.add(english.replace(" ", ""))
        en = {x for x in en if len(x) >= 3}  # 短すぎる英語は誤伏字防止で除外
    return jp, en


def mask(explanation, term, english):
    if not explanation:
        return explanation
    jp, en = surface_forms(term, english)
    masked = explanation
    for s in sorted(jp, key=len, reverse=True):
        masked = masked.replace(s, PLACEHOLDER)
    for s in sorted(en, key=len, reverse=True):
        masked = re.sub(re.escape(s), PLACEHOLDER, masked, flags=re.IGNORECASE)
    # 連続するプレースホルダはまとめる
    masked = re.sub(r"(?:" + re.escape(PLACEHOLDER) + r"){2,}", PLACEHOLDER, masked)
    return masked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="先頭N語だけ取得（G1試走用）")
    ap.add_argument("--no-sleep", action="store_true", help="sleepしない（キャッシュ済み前提）")
    args = ap.parse_args()

    print(f"[index/kana]  fetching {INDEX_KANA}")
    index_kana = parse_index(fetch(INDEX_KANA, sleep=not args.no_sleep))
    print(f"[index/kana]  {len(index_kana)} terms")

    print(f"[index/alpha] fetching {INDEX_ALPHA}")
    index_alpha = parse_index(fetch(INDEX_ALPHA, sleep=not args.no_sleep))
    print(f"[index/alpha] {len(index_alpha)} terms")

    index = index_kana + index_alpha
    print(f"[index] total {len(index)} terms")
    if args.limit:
        index = index[: args.limit]
        print(f"[index] limited to {len(index)} terms")

    terms, stub, no_en = [], 0, 0
    for i, e in enumerate(index):
        try:
            html = fetch(e["url"], sleep=not args.no_sleep)
            explanation, related, has = parse_detail(html, e["term"], e["english"])
        except Exception as ex:
            print(f"  ! {e['slug']}: {ex}", file=sys.stderr)
            explanation, related, has = "", [], False
        masked = mask(explanation, e["term"], e["english"])
        if not has:
            stub += 1
        if not e["english"]:
            no_en += 1
        terms.append({
            "id": i, "section": e["section"], "term": e["term"],
            "english": e["english"], "slug": e["slug"], "url": e["url"],
            "explanation": explanation, "masked": masked,
            "related": related, "has_explanation": has,
        })
        if (i + 1) % 50 == 0:
            print(f"  …{i+1}/{len(index)}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(terms, f, ensure_ascii=False, separators=(",", ":"))

    print("\n=== summary ===")
    print(f"total           : {len(terms)}")
    print(f"with english    : {len(terms) - no_en}")
    print(f"stub (no expl.) : {stub}  -> テスト除外対象")
    print(f"quizzable       : {sum(1 for t in terms if t['has_explanation'])}")
    print(f"output          : {os.path.relpath(OUT, HERE)}")
    # G1向け: 先頭数件のサンプルを表示
    print("\n=== sample (first up to 3) ===")
    for t in terms[:3]:
        print(f"- {t['term']} ({t['english']}) [{t['section']}] stub={not t['has_explanation']}")
        print(f"    raw   : {t['explanation'][:80]}")
        print(f"    masked: {t['masked'][:80]}")
        if t["related"]:
            print(f"    related: {t['related']}")


if __name__ == "__main__":
    main()
