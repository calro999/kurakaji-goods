#!/usr/bin/env python3
"""Static site generator for クラカジ便利グッズ店.

Reads data/products.json and generates a complete SEO-optimized static site in dist/.
"""

import html
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

# ==============================================================================
# Configuration (Change SITE_DOMAIN here to update canonical, OGP, sitemap.xml)
# ==============================================================================
SITE_DOMAIN = "https://kurakaji-goods.pages.dev"
SITE_NAME = "クラカジ便利グッズ店"
BASE_SHOP_URL = "https://rakukaji.base.shop"
PRIMARY_COLOR = "#0E7C6B"
TODAY_ISO = datetime.now().strftime("%Y-%m-%d")

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "products.json"
DIST_DIR = ROOT_DIR / "dist"

MATOME_ARTICLES = [
    {
        "slug": "hitorigurashi-storage",
        "title": "一人暮らしの収納アイデア｜限られた空間をすっきり整える便利グッズ",
        "description": "ワンルームや1Kなど限られたスペースでも無理なく片付く、一人暮らし向けの収納グッズと選び方のポイントをまとめました。",
        "category": "storage",
        "keywords": ["収納", "折りたたみ", "隙間", "ボックス", "ラック"],
        "intro": "一人暮らしのお部屋は収納スペースが限られがちです。床に物を置かない工夫や、デッドスペースを活かせる収納グッズを取り入れることで、毎日の片付けがぐっと楽になります。",
        "tips": [
            "使わない時は畳める折りたたみ式ボックスを選ぶと模様替えも簡単です。",
            "ベッド下や家具の隙間など、縦・横のデッドスペースを計測してから導入しましょう。",
            "よく使う日用品は取り出しやすい高さにまとめると散らかりにくくなります。",
        ],
    },
    {
        "slug": "heyaboshi-odor",
        "title": "部屋干し臭対策の工夫｜室内干しを快適にする洗濯便利グッズ",
        "description": "雨の日や夜間の部屋干しで気になりやすいニオイ対策に。風通しを良くするハンガーや物干しグッズの活用法を紹介します。",
        "category": "laundry-cleaning",
        "keywords": ["部屋干し", "洗濯", "ハンガー", "物干し", "ピンチ"],
        "intro": "室内干しで大切なのは、洗濯物同士の間隔を空けて空気の通り道を作ることです。干すスペースを工夫できる便利グッズを活用して、毎日の洗濯を快適にしましょう。",
        "tips": [
            "洗濯物同士が重ならないよう、間隔を保てるハンガーやラックを活用しましょう。",
            "ドア枠やカーテンレール周辺など、空気の流れがある場所を干すスペースに。",
            "小物はピンチハンガーでまとめて干すと、取り込みの手間も減らせます。",
        ],
    },
    {
        "slug": "small-kitchen-storage",
        "title": "狭いキッチン収納のコツ｜省スペースで使いやすく整える便利アイテム",
        "description": "作業スペースが狭いキッチンでも調理しやすくなる、省スペース収納や水切り・整理グッズの選び方を解説します。",
        "category": "kitchen",
        "keywords": ["キッチン", "シンク", "調味料", "水切り", "隙間"],
        "intro": "狭いキッチンでは、シンク周りやコンロ周りの限られたスペースをどう活かすかがポイントです。縦の空間や壁面・引き出し内を整理できるアイテムを取り入れてみましょう。",
        "tips": [
            "シンク上やコンロ横の空きスペースに合うサイズを事前に測っておきましょう。",
            "調味料やよく使う調理器具はワンアクションで取れる位置にまとめます。",
            "水回りのアイテムはお手入れしやすい素材を選ぶと清潔に保ちやすいです。",
        ],
    },
    {
        "slug": "desk-organization",
        "title": "デスク周り整理術｜在宅ワーク・学習が捗る収納＆便利グッズ",
        "description": "散らかりがちなケーブルや文房具、小物をすっきり片付けるデスク周り整理グッズとレイアウトの工夫を紹介します。",
        "category": "desk",
        "keywords": ["デスク", "ケーブル", "配線", "スタンド", "文房具"],
        "intro": "デスクの上が整っていると、作業への集中力も保ちやすくなります。配線や文房具、よく使う小物の定位置を決めて、すっきりとした作業環境を作りましょう。",
        "tips": [
            "スマホやタブレットはスタンドに立てて省スペース化するのがおすすめです。",
            "ケーブル類はまとめて固定すると、見た目が整い掃除もしやすくなります。",
            "ペンやメモなどの小物は仕切り付きトレイで分類すると探す時間が減ります。",
        ],
    },
    {
        "slug": "closet-storage",
        "title": "クローゼット収納の見直し｜衣類や小物をすっきり収める工夫",
        "description": "季節ごとの衣類やバッグ、小物がごちゃつきやすいクローゼットを、仕切りボックスやハンガーで整えるコツを紹介します。",
        "category": "storage",
        "keywords": ["クローゼット", "仕切り", "引き出し", "ハンガー", "衣類"],
        "intro": "クローゼットの中は奥行きや高さがあるため、仕切りがないと物が積み重なりがちです。中身が見やすく取り出しやすい収納ボックスを活用して、衣替えも楽にしましょう。",
        "tips": [
            "引き出しや棚には仕切り付きボックスを使い、アイテム別に分けて収納します。",
            "オフシーズンの衣類は蓋付きや折りたたみケースにまとめるとほこりを防げます。",
            "ハンガーの種類や向きを揃えるだけでも、見た目がすっきり整います。",
        ],
    },
    {
        "slug": "laundry-timesaving",
        "title": "洗濯物干しを時短する工夫｜毎日の家事を少し楽にする便利グッズ",
        "description": "干す・取り込む・畳むの工程をスムーズにする洗濯便利グッズと、日々の家事負担を軽くするちょっとした工夫をまとめました。",
        "category": "laundry-cleaning",
        "keywords": ["洗濯", "物干し", "ハンガー", "時短", "ランドリー"],
        "intro": "毎日の洗濯は「洗う・干す・取り込む・しまう」と工程が多い家事です。ワンタッチで扱えるハンガーやランドリーバスケットを取り入れて、無理なく時短を目指しましょう。",
        "tips": [
            "洗濯機から干す場所への移動が楽になる軽量バスケットがあると便利です。",
            "Tシャツなどはハンガーのまま収納できるタイプを選ぶと畳む手間が減ります。",
            "洗濯ネットや小物入れを洗濯機近くにまとめておくと準備がスムーズです。",
        ],
    },
    {
        "slug": "disaster-goods",
        "title": "もしものための防災グッズ｜日常にも馴染む備えのチェックポイント",
        "description": "停電や災害時に役立つライトや防寒アイテムなど、普段の暮らしにも取り入れやすい防災グッズの選び方をまとめました。",
        "category": "disaster-life",
        "keywords": ["防災", "ライト", "非常", "防寒", "緊急"],
        "intro": "防災グッズはしまい込んでしまうと、いざという時にすぐ取り出せないことがあります。日常使いもしやすいライトや防寒・生活用品を備えておくと安心です。",
        "tips": [
            "懐中電灯やランタンは、普段から手の届く場所に置いておきましょう。",
            "季節を問わず使える保温・防寒アイテムを備えておくと安心感が高まります。",
            "定期的に電池や保管状態を確認する習慣をつけるとより確実です。",
        ],
    },
    {
        "slug": "trading-card-storage",
        "title": "トレカ収納のおすすめ｜大切なカードをきれいに保管する便利ケース",
        "description": "トレーディングカードや推し活グッズを折れ・汚れから守りながら整理できる収納ケースやファイルの選び方を紹介します。",
        "category": "hobby",
        "keywords": ["トレカ", "カード", "ケース", "収納", "コレクション"],
        "intro": "増えがちなトレーディングカードは、シリーズやレアリティごとに整理しておくと管理しやすくなります。サイズに合ったケースやボックスで大切に保管しましょう。",
        "tips": [
            "スリーブに入れた状態でも収まる内寸かどうかを確認して選びましょう。",
            "持ち運び用と自宅保管用でケースを分けると整理しやすくなります。",
            "透明ケースや仕切り付きボックスなら、お目当てのカードがすぐ見つかります。",
        ],
    },
    {
        "slug": "winter-dry-cold",
        "title": "冬の乾燥・冷え対策｜おうち時間を快適に過ごす暮らしのアイテム",
        "description": "寒い季節のおうち時間を心地よく過ごすための、加湿・保温・冷え対策に役立つ暮らしの便利グッズを紹介します。",
        "category": "disaster-life",
        "keywords": ["乾燥", "加湿", "冷え", "防寒", "冬", "保温"],
        "intro": "冬場はお部屋の乾燥や足元の冷えが気になりやすい季節です。デスク周りや寝室で手軽に使えるアイテムを取り入れて、快適な室内環境を整えましょう。",
        "tips": [
            "デスクやベッドサイドにはコンパクトな加湿アイテムが取り入れやすいです。",
            "足元や首元など冷えやすい部分を温められる小物があると便利です。",
            "使う場所の広さや電源の有無に合わせて選ぶと失敗しにくくなります。",
        ],
    },
    {
        "slug": "entrance-storage",
        "title": "玄関収納のアイデア｜靴や小物をすっきりまとめる便利グッズ",
        "description": "家の顔である玄関をすっきり保つための、靴収納や鍵・マスクなどお出かけ小物の整理グッズを紹介します。",
        "category": "storage",
        "keywords": ["玄関", "シューズ", "靴", "フック", "傘"],
        "intro": "玄関は靴だけでなく、鍵や折りたたみ傘、宅配用の印鑑など細かな物が集まりやすい場所です。省スペースで使えるラックや小物入れを活用して、出入りしやすい玄関を作りましょう。",
        "tips": [
            "よく履く靴の定位置を決めると、たたきが散らかりにくくなります。",
            "鍵やマスクなどの外出小物は、玄関ドアや棚の近くにまとめると忘れ物防止に。",
            "縦の空間を活かせるスリムなラックなら狭い玄関でも圧迫感が出にくいです。",
        ],
    },
]


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def format_price(price: int) -> str:
    if price and price > 0:
        return f"¥{price:,}"
    return "ショップで価格を確認"


def load_data() -> dict:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_css() -> str:
    return f"""/* クラカジ便利グッズ店 Stylesheet */
:root {{
  --primary: {PRIMARY_COLOR};
  --primary-dark: #095c4f;
  --primary-light: #e6f4f1;
  --text: #1f2937;
  --text-muted: #4b5563;
  --bg: #f8fafc;
  --surface: #ffffff;
  --border: #e5e7eb;
  --accent: #d97706;
  --radius: 16px;
  --shadow-sm: 0 2px 8px rgba(14, 124, 107, 0.08);
  --shadow-md: 0 10px 24px rgba(14, 124, 107, 0.14);
}}
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic", Meiryo, sans-serif;
  font-size: 16px;
  color: var(--text);
  background: #f4f9f8;
  line-height: 1.85;
}}
a {{ color: var(--primary); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}
img {{ max-width: 100%; height: auto; display: block; }}

.container {{ max-width: 1120px; margin: 0 auto; padding: 0 16px; }}

/* Header */
.site-header {{
  background: var(--surface);
  border-bottom: 2px solid var(--primary);
  position: sticky;
  top: 0;
  z-index: 50;
}}
.header-inner {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  gap: 12px;
  flex-wrap: wrap;
}}
.site-logo {{
  font-size: 1.25rem;
  font-weight: 800;
  color: var(--primary);
  letter-spacing: 0.02em;
}}
.site-logo:hover {{ text-decoration: none; }}
.header-cta {{
  background: var(--primary);
  color: #fff !important;
  padding: 8px 16px;
  border-radius: 999px;
  font-size: 0.875rem;
  font-weight: 700;
}}
.header-cta:hover {{ background: var(--primary-dark); text-decoration: none; }}

.nav-bar {{
  background: var(--primary-light);
  border-bottom: 1px solid var(--border);
  overflow-x: auto;
}}
.nav-list {{
  display: flex;
  gap: 16px;
  list-style: none;
  margin: 0;
  padding: 8px 0;
  white-space: nowrap;
  font-size: 0.875rem;
}}
.nav-list a {{ color: var(--primary-dark); font-weight: 600; }}

/* Hero */
.hero {{
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  color: #fff;
  padding: 40px 16px;
  text-align: center;
}}
.hero h1 {{ margin: 0 0 12px; font-size: clamp(1.5rem, 3vw, 2.2rem); }}
.hero p {{ margin: 0 auto 20px; max-width: 680px; opacity: 0.95; }}

/* Buttons */
.btn {{
  display: inline-block;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 700;
  text-align: center;
  transition: background 0.2s, transform 0.1s;
}}
.btn-primary {{ background: var(--primary); color: #fff !important; }}
.btn-primary:hover {{ background: var(--primary-dark); text-decoration: none; }}
.btn-white {{ background: #fff; color: var(--primary-dark) !important; }}
.btn-white:hover {{ background: var(--primary-light); text-decoration: none; }}
.btn-block {{ display: block; width: 100%; max-width: 420px; margin: 16px auto; }}

/* Breadcrumb */
.breadcrumb {{
  font-size: 0.85rem;
  color: var(--text-muted);
  margin: 16px 0;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}}

/* Grids & Cards */
.section {{ padding: 36px 0; }}
.section-title {{
  font-size: 1.45rem;
  border-left: 5px solid var(--primary);
  padding: 4px 0 4px 14px;
  margin: 0 0 22px;
  background: linear-gradient(90deg, rgba(14, 124, 107, 0.08) 0%, transparent 100%);
  border-radius: 0 8px 8px 0;
}}
.grid {{
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
  gap: 20px;
}}
@media (max-width: 640px) {{
  .grid {{
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }}
}}
.card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  height: 100%;
  box-shadow: var(--shadow-sm);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}}
.card:hover {{
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}}
.card-img-wrap {{
  aspect-ratio: 1 / 1;
  background: #ffffff;
  padding: 10px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid #f1f5f9;
}}
.card-img-wrap img {{
  width: 100%;
  height: 100%;
  object-fit: contain;
}}
.card-body {{
  padding: 16px;
  display: flex;
  flex-direction: column;
  flex: 1;
}}
.card-title {{
  font-size: 0.98rem;
  font-weight: 700;
  margin: 0 0 10px;
  line-height: 1.5;
}}
.card-price {{
  color: var(--primary-dark);
  font-size: 1.15rem;
  font-weight: 800;
  margin-top: auto;
  padding-top: 8px;
}}
.read-more {{
  display: inline-block;
  margin-top: auto;
  padding-top: 10px;
  font-size: 0.88rem;
  font-weight: 700;
  color: var(--primary);
}}
.badge {{
  display: inline-block;
  align-self: flex-start;
  background: var(--primary-light);
  color: var(--primary-dark);
  font-size: 0.78rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 999px;
  margin-bottom: 8px;
}}
.badge-accent {{
  background: #fef3c7;
  color: #b45309;
}}

/* Article Layout */
.article-wrap {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  margin: 16px 0 32px;
}}
.article-header h1 {{
  font-size: clamp(1.35rem, 2.5vw, 1.85rem);
  margin: 8px 0 14px;
  line-height: 1.35;
}}
.product-hero {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  align-items: start;
  margin-bottom: 24px;
}}
@media (max-width: 720px) {{
  .product-hero {{ grid-template-columns: 1fr; }}
}}
.product-hero img {{
  border-radius: var(--radius);
  border: 1px solid var(--border);
  width: 100%;
}}
.cta-box {{
  background: var(--primary-light);
  border: 1px solid var(--primary);
  border-radius: var(--radius);
  padding: 18px;
  margin: 20px 0;
  text-align: center;
}}
.spec-table {{
  width: 100%;
  border-collapse: collapse;
  margin: 16px 0;
}}
.spec-table th, .spec-table td {{
  border: 1px solid var(--border);
  padding: 10px 12px;
  text-align: left;
  font-size: 0.92rem;
}}
.spec-table th {{
  background: #f8fafc;
  width: 30%;
  color: var(--text-muted);
}}

/* Affiliate Placeholder */
.affiliate-placeholder {{
  border: 1px dashed #cbd5e1;
  background: #f8fafc;
  border-radius: var(--radius);
  padding: 14px;
  text-align: center;
  color: var(--text-muted);
  font-size: 0.85rem;
  margin: 24px 0;
}}

/* Footer */
.site-footer {{
  background: #111827;
  color: #d1d5db;
  padding: 32px 16px;
  margin-top: 40px;
  font-size: 0.875rem;
}}
.site-footer a {{ color: #99f6e4; }}
.footer-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 24px;
}}
.footer-bottom {{
  border-top: 1px solid #374151;
  margin-top: 24px;
  padding-top: 16px;
  text-align: center;
  font-size: 0.8rem;
}}
"""


def render_layout(
    title: str,
    description: str,
    canonical_path: str,
    body_html: str,
    categories: list,
    og_image: str = "",
    og_type: str = "website",
    json_ld_list: list = None,
) -> str:
    canonical_url = f"{SITE_DOMAIN}{canonical_path}"
    nav_links = "".join(
        f'<li><a href="/categories/{c["slug"]}/">{esc(c["name"])}</a></li>'
        for c in categories
    )
    ld_scripts = ""
    if json_ld_list:
        for ld in json_ld_list:
            ld_scripts += f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'

    og_img_tag = f'<meta property="og:image" content="{esc(og_image)}" />' if og_image else ""

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="canonical" href="{esc(canonical_url)}" />
  <meta property="og:site_name" content="{esc(SITE_NAME)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:type" content="{esc(og_type)}" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  {og_img_tag}
  <link rel="stylesheet" href="/assets/style.css" />
  {ld_scripts}
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="site-logo" href="/">{esc(SITE_NAME)}</a>
      <a class="header-cta" href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">BASE公式ショップを見る</a>
    </div>
    <nav class="nav-bar" aria-label="カテゴリナビゲーション">
      <div class="container">
        <ul class="nav-list">
          {nav_links}
        </ul>
      </div>
    </nav>
  </header>

  <main>
    {body_html}
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <strong>{esc(SITE_NAME)}</strong>
          <p>毎日の暮らしを少し快適にする便利グッズ・収納雑貨をご紹介しています。商品のご購入は公式BASEショップにて承っております。</p>
        </div>
        <div>
          <strong>ショップ・コンテンツ</strong>
          <ul>
            <li><a href="/">トップページ</a></li>
            <li><a href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">クラカジ BASE公式ショップ</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        &copy; {datetime.now().year} {esc(SITE_NAME)}
      </div>
    </div>
  </footer>
</body>
</html>
"""


def breadcrumb_ld(items: list) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "name": name,
                "item": f"{SITE_DOMAIN}{path}",
            }
            for idx, (name, path) in enumerate(items, 1)
        ],
    }


def render_breadcrumb_html(items: list) -> str:
    parts = []
    for idx, (name, path) in enumerate(items):
        if idx < len(items) - 1:
            parts.append(f'<a href="{esc(path)}">{esc(name)}</a> &gt;')
        else:
            parts.append(f'<span>{esc(name)}</span>')
    return f'<nav class="breadcrumb" aria-label="パンくずリスト">{" ".join(parts)}</nav>'


def generate_top_page(categories: list, products: list) -> str:
    cat_cards = ""
    for c in categories:
        count = sum(1 for p in products if p["category"] == c["slug"])
        cat_cards += f"""
        <article class="card">
          <div class="card-body">
            <span class="badge">{count}商品</span>
            <h3 class="card-title"><a href="/categories/{c['slug']}/">{esc(c['name'])}</a></h3>
            <p style="font-size:0.875rem;color:var(--text-muted);margin:0;">{esc(c['description'])}</p>
          </div>
        </article>"""

    matome_cards = ""
    for m in MATOME_ARTICLES:
        matome_cards += f"""
        <article class="card">
          <div class="card-body">
            <span class="badge badge-accent">特集まとめ</span>
            <h3 class="card-title"><a href="/articles/{m['slug']}/">{esc(m['title'])}</a></h3>
            <p style="font-size:0.9rem;color:var(--text-muted);margin:0 0 8px;line-height:1.7;">{esc(m['description'])}</p>
            <a class="read-more" href="/articles/{m['slug']}/">記事を読む →</a>
          </div>
        </article>"""

    featured_products = products[:12]
    prod_cards = ""
    for p in featured_products:
        prod_cards += f"""
        <article class="card">
          <a href="/products/{p['id']}/" class="card-img-wrap">
            <img src="{esc(p['image'])}" alt="{esc(p['name'])}" loading="lazy" />
          </a>
          <div class="card-body">
            <h3 class="card-title"><a href="/products/{p['id']}/">{esc(p['name'])}</a></h3>
            <div class="card-price">{esc(format_price(p['price']))}</div>
          </div>
        </article>"""

    body = f"""
    <section class="hero">
      <div class="container">
        <h1>{esc(SITE_NAME)}</h1>
        <p>収納・キッチン・洗濯・デスク周りから防災・趣味まで、毎日の暮らしを整える便利グッズをわかりやすくご紹介します。</p>
        <a class="btn btn-white" href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">BASE公式ショップで全商品を見る</a>
      </div>
    </section>

    <div class="container">
      <section class="section">
        <h2 class="section-title">お悩み別・暮らしの特集記事</h2>
        <div class="grid">{matome_cards}</div>
      </section>

      <section class="section">
        <h2 class="section-title">カテゴリから探す</h2>
        <div class="grid">{cat_cards}</div>
      </section>

      <section class="section">
        <h2 class="section-title">ピックアップ商品</h2>
        <div class="grid">{prod_cards}</div>
      </section>

      <!-- A8・もしもアフィリエイト プレースホルダ -->
      <div class="affiliate-placeholder" id="affiliate-slot">
        【広告・アフィリエイト枠プレースホルダ（A8.net / もしもアフィリエイト用）】
      </div>
    </div>
    """

    return render_layout(
        title=f"{SITE_NAME}｜暮らしを整える収納・生活便利グッズ",
        description="クラカジ便利グッズ店では、収納・キッチン・洗濯・デスク周り・防災など毎日の暮らしを快適にする便利アイテムを厳選して紹介しています。",
        canonical_path="/",
        body_html=body,
        categories=categories,
        og_image=products[0]["image"] if products else "",
    )


def generate_category_page(cat: dict, cat_products: list, categories: list) -> str:
    crumbs = [("ホーム", "/"), (cat["name"], f"/categories/{cat['slug']}/")]
    cards = ""
    for p in cat_products:
        cards += f"""
        <article class="card">
          <a href="/products/{p['id']}/" class="card-img-wrap">
            <img src="{esc(p['image'])}" alt="{esc(p['name'])}" loading="lazy" />
          </a>
          <div class="card-body">
            <h2 class="card-title"><a href="/products/{p['id']}/">{esc(p['name'])}</a></h2>
            <div class="card-price">{esc(format_price(p['price']))}</div>
          </div>
        </article>"""

    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <section class="section">
        <h1 class="section-title">{esc(cat['name'])}の便利グッズ一覧（{len(cat_products)}件）</h1>
        <p>{esc(cat['description'])}</p>
        <div class="grid">{cards}</div>
      </section>
    </div>
    """

    return render_layout(
        title=f"{cat['name']}の便利グッズ一覧｜{SITE_NAME}",
        description=f"{cat['name']}カテゴリの商品一覧です。{cat['description']}",
        canonical_path=f"/categories/{cat['slug']}/",
        body_html=body,
        categories=categories,
        og_image=cat_products[0]["image"] if cat_products else "",
        json_ld_list=[breadcrumb_ld(crumbs)],
    )


def generate_product_page(product: dict, cat: dict, related: list, categories: list) -> str:
    crumbs = [
        ("ホーム", "/"),
        (cat["name"], f"/categories/{cat['slug']}/"),
        (product["name"], f"/products/{product['id']}/"),
    ]
    desc_text = product["description"] or f"{product['name']}は、{cat['name']}の整理や日々の暮らしに取り入れやすいアイテムです。"
    short_desc = desc_text[:140] + ("..." if len(desc_text) > 140 else "")

    related_html = ""
    for r in related:
        related_html += f"""
        <article class="card">
          <a href="/products/{r['id']}/" class="card-img-wrap">
            <img src="{esc(r['image'])}" alt="{esc(r['name'])}" loading="lazy" />
          </a>
          <div class="card-body">
            <h3 class="card-title"><a href="/products/{r['id']}/">{esc(r['name'])}</a></h3>
            <div class="card-price">{esc(format_price(r['price']))}</div>
          </div>
        </article>"""

    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <article class="article-wrap">
        <header class="article-header">
          <span class="badge">{esc(cat['name'])}</span>
          <h1>{esc(product['name'])}</h1>
        </header>

        <div class="product-hero">
          <div>
            <img src="{esc(product['image'])}" alt="{esc(product['name'])}" />
          </div>
          <div>
            <p style="font-size:1.35rem;font-weight:800;color:var(--primary-dark);margin:0 0 12px;">
              {esc(format_price(product['price']))}
            </p>
            <p style="font-size:0.9rem;color:var(--text-muted);margin:0 0 16px;">
              ※価格・在庫・送料条件の最新情報はBASE公式ショップの商品ページにてご確認ください。
            </p>
            <a class="btn btn-primary btn-block" href="{esc(product['url'])}" target="_blank" rel="noopener">
              BASE公式ショップで詳細・購入を見る
            </a>
          </div>
        </div>

        <section>
          <h2 class="section-title">こんなお悩みにおすすめ</h2>
          <p>{esc(cat['name'])}周りが散らかりやすい、限られたスペースを有効活用したい、といった日常のお悩みをお持ちの方に取り入れやすいアイテムです。</p>
        </section>

        <section>
          <h2 class="section-title">商品の特徴・魅力</h2>
          <p>{esc(desc_text)}</p>
        </section>

        <div class="cta-box">
          <p style="margin:0 0 10px;font-weight:700;">サイズやカラー展開、最新の在庫状況は公式ショップで確認できます</p>
          <a class="btn btn-primary" href="{esc(product['url'])}" target="_blank" rel="noopener">
            {esc(product['name'])}をBASEで見る
          </a>
        </div>

        <section>
          <h2 class="section-title">商品スペック・概要</h2>
          <table class="spec-table">
            <tr><th>商品名</th><td>{esc(product['name'])}</td></tr>
            <tr><th>カテゴリ</th><td><a href="/categories/{cat['slug']}/">{esc(cat['name'])}</a></td></tr>
            <tr><th>価格（参考）</th><td>{esc(format_price(product['price']))}</td></tr>
            <tr><th>販売ショップ</th><td><a href="{esc(product['url'])}" target="_blank" rel="noopener">クラカジ BASE公式ショップ</a></td></tr>
          </table>
        </section>

        <div class="cta-box">
          <a class="btn btn-primary btn-block" href="{esc(product['url'])}" target="_blank" rel="noopener">
            BASE公式ショップで購入手続きへ進む
          </a>
        </div>
      </article>

      <section class="section">
        <h2 class="section-title">関連するおすすめ商品</h2>
        <div class="grid">{related_html}</div>
      </section>
    </div>
    """

    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": product["name"],
        "image": [product["image"]] if product["image"] else [],
        "description": short_desc,
        "offers": {
            "@type": "Offer",
            "url": product["url"],
            "priceCurrency": "JPY",
            "price": product["price"],
            "availability": "https://schema.org/InStock",
        },
    }
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": product["name"],
        "datePublished": TODAY_ISO,
        "dateModified": TODAY_ISO,
        "image": [product["image"]] if product["image"] else [],
    }

    return render_layout(
        title=f"{product['name']}｜{SITE_NAME}",
        description=short_desc,
        canonical_path=f"/products/{product['id']}/",
        body_html=body,
        categories=categories,
        og_image=product["image"],
        og_type="article",
        json_ld_list=[product_ld, article_ld, breadcrumb_ld(crumbs)],
    )


def generate_matome_page(article: dict, products: list, categories: list) -> str:
    crumbs = [("ホーム", "/"), (article["title"], f"/articles/{article['slug']}/")]

    # Pick matching products by keywords or category
    matched = []
    for p in products:
        text = f"{p['name']} {p['description']}".lower()
        if any(kw.lower() in text for kw in article["keywords"]):
            matched.append(p)
    if len(matched) < 4:
        for p in products:
            if p["category"] == article["category"] and p not in matched:
                matched.append(p)
    matched = matched[:6]

    prod_cards = ""
    for p in matched:
        prod_cards += f"""
        <article class="card">
          <a href="/products/{p['id']}/" class="card-img-wrap">
            <img src="{esc(p['image'])}" alt="{esc(p['name'])}" loading="lazy" />
          </a>
          <div class="card-body">
            <h3 class="card-title"><a href="/products/{p['id']}/">{esc(p['name'])}</a></h3>
            <div class="card-price">{esc(format_price(p['price']))}</div>
            <a class="btn btn-primary" style="margin-top:10px;padding:8px 12px;font-size:0.85rem;" href="{esc(p['url'])}" target="_blank" rel="noopener">BASEで見る</a>
          </div>
        </article>"""

    tips_html = "".join(f"<li>{esc(t)}</li>" for t in article["tips"])

    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <article class="article-wrap">
        <header class="article-header">
          <span class="badge">暮らしの特集記事</span>
          <h1>{esc(article['title'])}</h1>
          <p style="color:var(--text-muted);font-size:0.9rem;">公開日: {TODAY_ISO}</p>
        </header>

        <p>{esc(article['intro'])}</p>

        <section>
          <h2 class="section-title">選び方・活用のポイント</h2>
          <ul>{tips_html}</ul>
        </section>

        <section class="section">
          <h2 class="section-title">おすすめの便利グッズ</h2>
          <div class="grid">{prod_cards}</div>
        </section>

        <div class="cta-box">
          <p style="margin:0 0 10px;font-weight:700;">その他のアイテムもBASE公式ショップでチェックできます</p>
          <a class="btn btn-primary" href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">
            クラカジ BASE公式ショップへ
          </a>
        </div>
      </article>
    </div>
    """

    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article["title"],
        "description": article["description"],
        "datePublished": TODAY_ISO,
        "dateModified": TODAY_ISO,
    }

    return render_layout(
        title=f"{article['title']}｜{SITE_NAME}",
        description=article["description"],
        canonical_path=f"/articles/{article['slug']}/",
        body_html=body,
        categories=categories,
        og_image=matched[0]["image"] if matched else "",
        og_type="article",
        json_ld_list=[article_ld, breadcrumb_ld(crumbs)],
    )


def write_page(rel_path: str, content: str, urls: list):
    out_path = DIST_DIR / rel_path.lstrip("/")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")
    url_path = "/" + rel_path.lstrip("/").replace("index.html", "")
    urls.append(f"{SITE_DOMAIN}{url_path}")


def main():
    data = load_data()
    categories = data["categories"]
    products = data["products"]
    cat_map = {c["slug"]: c for c in categories}

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    (DIST_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (DIST_DIR / "assets" / "style.css").write_text(build_css(), encoding="utf-8")

    sitemap_urls = []

    # 1. Top page
    write_page("index.html", generate_top_page(categories, products), sitemap_urls)

    # 2. Category pages (10)
    for cat in categories:
        cat_prods = [p for p in products if p["category"] == cat["slug"]]
        write_page(
            f"categories/{cat['slug']}/index.html",
            generate_category_page(cat, cat_prods, categories),
            sitemap_urls,
        )

    # 3. Product pages (101)
    for p in products:
        cat = cat_map[p["category"]]
        related = [r for r in products if r["category"] == p["category"] and r["id"] != p["id"]][:4]
        write_page(
            f"products/{p['id']}/index.html",
            generate_product_page(p, cat, related, categories),
            sitemap_urls,
        )

    # 4. Matome articles (10)
    for m in MATOME_ARTICLES:
        write_page(
            f"articles/{m['slug']}/index.html",
            generate_matome_page(m, products, categories),
            sitemap_urls,
        )

    # 5. sitemap.xml
    urlset = "\n".join(
        f"  <url><loc>{esc(u)}</loc><lastmod>{TODAY_ISO}</lastmod></url>"
        for u in sitemap_urls
    )
    sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urlset}
</urlset>
"""
    (DIST_DIR / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

    # 6. robots.txt
    robots_txt = f"""User-agent: *
Allow: /

Sitemap: {SITE_DOMAIN}/sitemap.xml
"""
    (DIST_DIR / "robots.txt").write_text(robots_txt, encoding="utf-8")

    print(f"Generated {len(sitemap_urls)} HTML pages in {DIST_DIR}")


if __name__ == "__main__":
    main()
