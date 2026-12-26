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

from articles_data import MATOME_ARTICLES
from product_guides import PILLAR_PRODUCT_GUIDES, build_dynamic_product_guide
from category_guides import CATEGORY_GUIDES
from top_summaries import TOP_SUMMARIES

# ==============================================================================
# Configuration (Change SITE_DOMAIN here to update canonical, OGP, sitemap.xml)
# ==============================================================================
SITE_DOMAIN = "https://kurakaji-goods.pages.dev"
SITE_NAME = "クラカジ便利グッズ店"
BASE_SHOP_URL = "https://rakukaji.base.shop"
PRIMARY_COLOR = "#0E7C6B"
TODAY_ISO = datetime.now().strftime("%Y-%m-%d")

AFFILIATE_LINKS = {
    "shirai": '<a href="https://px.a8.net/svt/ejp?a8mat=4B89KS+9H3DEA+4D8Q+5YZ77" rel="nofollow">SHIRAI STORE</a><img border="0" width="1" height="1" src="https://www18.a8.net/0.gif?a8mat=4B89KS+9H3DEA+4D8Q+5YZ77" alt="" />',
    "rakuten": '<a href="//af.moshimo.com/af/c/click?a_id=5978901&p_id=54&pc_id=54&pl_id=27088" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">楽天市場</a><img src="//i.moshimo.com/af/i/impression?a_id=5978901&p_id=54&pc_id=54&pl_id=27088" width="1" height="1" style="border:none;" alt="" />',
    "tobest": '<a href="//af.moshimo.com/af/c/click?a_id=5978904&p_id=7934&pc_id=22863&pl_id=100354" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">TOBEST COOKER｜ゼロフライパン</a><img src="//i.moshimo.com/af/i/impression?a_id=5978904&p_id=7934&pc_id=22863&pl_id=100354" width="1" height="1" style="border:none;" alt="" />',
    "wavewave": '<a href="//af.moshimo.com/af/c/click?a_id=5978905&p_id=7743&pc_id=22271&pl_id=99008" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">WAVEWAVE｜Radiant Graceハイブリッド光美容器特別セット</a><img src="//i.moshimo.com/af/i/impression?a_id=5978905&p_id=7743&pc_id=22271&pl_id=99008" width="1" height="1" style="border:none;" alt="" />',
    "kasite": '<a href="https://px.a8.net/svt/ejp?a8mat=4BGR8W+9C8NE+3F2U+5YJRM" rel="nofollow">かして！どっとこむ（家電・家具レンタル）</a><img border="0" width="1" height="1" src="https://www18.a8.net/0.gif?a8mat=4BGR8W+9C8NE+3F2U+5YJRM" alt="" />',
    "xross_oneroom": '<a href="https://px.a8.net/svt/ejp?a8mat=4B5RS3+CZDNRU+4EZ2+BZO4I" rel="nofollow">クロスワンルーム</a><img border="0" width="1" height="1" src="https://www18.a8.net/0.gif?a8mat=4B5RS3+CZDNRU+4EZ2+BZO4I" alt="" />',
    "xross_house": '<a href="//af.moshimo.com/af/c/click?a_id=5978904&p_id=4741&pc_id=11243" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">クロスハウス（家具家電付き物件）</a><img src="//i.moshimo.com/af/i/impression?a_id=5978904&p_id=4741&pc_id=11243" width="1" height="1" style="border:none;" alt="" />',
    "cucan": '<a href="https://px.a8.net/svt/ejp?a8mat=45F7P5+7RBYDE+4B7Y+5YJRM" rel="nofollow">cucan（クーカン）｜ラグ・カーテン・インテリア</a><img border="0" width="1" height="1" src="https://www18.a8.net/0.gif?a8mat=45F7P5+7RBYDE+4B7Y+5YJRM" alt="" />',
    "indoorplus": '<a href="//af.moshimo.com/af/c/click?a_id=5978904&p_id=4765&pc_id=11371&pl_id=61071" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">INDOORPLUS（インドアプラス）</a><img src="//i.moshimo.com/af/i/impression?a_id=5978904&p_id=4765&pc_id=11371&pl_id=61071" width="1" height="1" style="border:none;" alt="" />',
    "acex": '<a href="//af.moshimo.com/af/c/click?a_id=5978904&p_id=6470&pc_id=18391" rel="nofollow" referrerpolicy="no-referrer-when-downgrade">ACEX</a><img src="//i.moshimo.com/af/i/impression?a_id=5978904&p_id=6470&pc_id=18391" width="1" height="1" style="border:none;" alt="" />',
}

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "products.json"
DIST_DIR = ROOT_DIR / "dist"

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
.dishwasher-card-grid {{
  display: grid;
  grid-template-columns: 220px 1fr;
  gap: 18px;
  align-items: start;
}}
.dishwasher-img-box {{
  background: #fff;
  border: 1px solid #f1f5f9;
  border-radius: 12px;
  padding: 10px;
  aspect-ratio: 1 / 1;
  display: flex;
  align-items: center;
  justify-content: center;
}}
@media (max-width: 640px) {{
  .dishwasher-card-grid {{ grid-template-columns: 1fr; }}
  .dishwasher-img-box {{ max-width: 220px; margin: 0 auto; }}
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

/* Coupon Box */
.coupon-box {{
  background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%);
  border: 2px solid #f97316;
  border-radius: var(--radius);
  padding: 20px 22px;
  margin: 24px 0;
  box-shadow: 0 4px 14px rgba(249, 115, 22, 0.12);
}}
.coupon-badge {{
  display: inline-block;
  background: #ea580c;
  color: #fff;
  font-size: 0.75rem;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 999px;
  margin-bottom: 8px;
}}
.coupon-title {{
  font-size: 1.15rem;
  font-weight: 800;
  color: #9a3412;
  margin: 0 0 8px;
}}
.coupon-code-row {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  margin: 10px 0 14px;
}}
.coupon-code {{
  display: inline-block;
  background: #fff;
  border: 2px dashed #ea580c;
  color: #c2410c;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 1.15rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  padding: 6px 14px;
  border-radius: 8px;
}}
.coupon-meta {{
  font-size: 0.88rem;
  color: #7c2d12;
  font-weight: 600;
}}
.btn-coupon {{
  background: #ea580c;
  color: #fff !important;
  box-shadow: 0 2px 8px rgba(234, 88, 12, 0.25);
}}
.btn-coupon:hover {{
  background: #c2410c;
  text-decoration: none;
}}

/* SEO Conclusion & Comparison Table */
.conclusion-box {{
  background: #f0fdfa;
  border-left: 4px solid var(--primary);
  border-radius: 0 var(--radius) var(--radius) 0;
  padding: 16px 20px;
  margin: 20px 0;
}}
.conclusion-box strong {{
  display: block;
  color: var(--primary-dark);
  font-size: 1rem;
  margin-bottom: 6px;
}}
.compare-table-wrap {{
  overflow-x: auto;
  margin: 16px 0 28px;
}}
.compare-table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
  background: #fff;
}}
.compare-table th, .compare-table td {{
  border: 1px solid var(--border);
  padding: 10px 12px;
  text-align: left;
  vertical-align: top;
}}
.compare-table th {{
  background: #f8fafc;
  font-weight: 700;
  white-space: nowrap;
}}
.checklist-box {{
  background: #f8fafc;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 20px;
  margin: 16px 0;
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
    footer_label: str = "",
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
  <meta name="google-site-verification" content="d20QMfnfdcoZPyZG8hEgx-5f5ttYr8XADEwgpewCeQQ" />
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-QQ2NKC7KVZ"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-QQ2NKC7KVZ');
  </script>
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="canonical" href="{esc(canonical_url)}" />
  <meta property="og:site_name" content="{esc(SITE_NAME)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:type" content="{esc(og_type)}" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  {og_img_tag}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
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
          <p>「{esc(footer_label or title.split('｜')[0])}」をご覧いただきありがとうございます。{esc(footer_label or title.split('｜')[0])}をはじめ、毎日の暮らしを少し快適にする便利グッズ・収納雑貨のご購入は公式BASEショップにて承っております。</p>
        </div>
        <div>
          <strong>ショップ・コンテンツ</strong>
          <ul>
            <li><a href="/">トップページ（{esc(footer_label or title.split('｜')[0])}から戻る）</a></li>
            <li><a href="/about/">運営者情報</a></li>
            <li><a href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">クラカジ BASE公式ショップ</a></li>
            <li><a href="https://kurakaji.vercel.app/" target="_blank" rel="noopener">姉妹サイト『クラカジ』</a></li>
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


SOLDOUT_NOTICES = {
    "169185270": "【販売終了のお知らせ】イラン産ファーラハルモチーフネックレスはBASE公式ショップでの取り扱いを終了いたしました。商品仕様の参考情報として記事のみ公開を継続しています。",
    "169185247": "【販売終了のお知らせ】真鍮製コホル入れスルメダンは現在BASEショップでの販売を終了しております。デザインや飾り方の参考資料として本ページを残しています。",
    "169185226": "【販売終了のお知らせ】イラン産真鍮製アラジンランプ置物は取り扱いを終了いたしました。サイズ感やインテリア活用の記録として記事を公開しています。",
    "169185119": "【販売終了のお知らせ】ハータムカーリー八角木製ミニボックスはBASEでの販売を終了しております。伝統工芸小箱の仕様確認用として本文のみ残しています。",
    "169184552": "【販売終了のお知らせ】イラン産木製LEDティーライトキャンドルホルダーは販売終了となりました。間接照明としての使い方の参考として記事を継続公開しています。",
    "168945443": "【販売終了のお知らせ】手作りドリームキャッチャー7cmはBASE公式ショップでの掲載を終了いたしました。飾り方やお手入れの記録としてご覧いただけます。",
    "168945299": "【販売終了のお知らせ】洋白ミニ金属ボックス直径3cmは取り扱いを終了しております。極小パーツ収納の参考情報として本記事を公開しています。",
}
SOLDOUT_IDS = set(SOLDOUT_NOTICES.keys())

def render_coupon_box(cta_url: str, context_label: str = "TOP") -> str:
    if context_label == "TOP":
        heading = "全品5%OFFクーポン配布中（2027/1/31まで・全品送料無料）"
        body_p = "公式BASEショップでの全商品のお買い物に、購入画面でクーポンコード「<strong>7PWC9EJ3</strong>」をご入力いただけます。"
    else:
        heading = f"{esc(context_label)}も5%OFF対象！期間限定クーポン＆送料無料"
        body_p = f"「{esc(context_label)}」をお求めの際は、BASE公式ショップの購入手続き画面でコード「<strong>7PWC9EJ3</strong>」をご入力ください。"
    return f"""
    <aside class="coupon-box" aria-label="クーポン・送料無料キャンペーン">
      <span class="coupon-badge">期間限定キャンペーン</span>
      <h2 class="coupon-title">{heading}</h2>
      <div class="coupon-code-row">
        <span class="coupon-code">7PWC9EJ3</span>
        <span class="coupon-meta">有効期限：2027/1/31まで ／ 全品送料無料</span>
      </div>
      <p style="margin:0 0 14px;font-size:0.9rem;color:#7c2d12;">{body_p}</p>
      <a class="btn btn-coupon" href="{esc(cta_url)}" target="_blank" rel="noopener">BASE公式ショップでクーポンを使う →</a>
    </aside>
    """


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
        m_short = m["title"].split("｜")[0]
        top_summary = TOP_SUMMARIES.get(m["slug"], m["description"])
        matome_cards += f"""
        <article class="card">
          <div class="card-body">
            <span class="badge badge-accent">特集まとめ</span>
            <h3 class="card-title"><a href="/articles/{m['slug']}/">{esc(m['title'])}</a></h3>
            <p style="font-size:0.9rem;color:var(--text-muted);margin:0 0 8px;line-height:1.7;">{esc(top_summary)}</p>
            <a class="read-more" href="/articles/{m['slug']}/">{esc(m_short)}の詳細を見る →</a>
          </div>
        </article>"""

    featured_products = [p for p in products if p["id"] not in SOLDOUT_IDS][:12]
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
      {render_coupon_box(BASE_SHOP_URL, "TOP")}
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

      <section class="section">
        <div class="card">
          <div class="card-body">
            <h2 class="section-title" style="margin-top:0;">姉妹サイト『クラカジ』のご案内</h2>
            <p style="margin:0 0 12px;color:var(--text-muted);line-height:1.7;">暮らし・家事の時短アイデアや生活お役立ち情報を発信している姉妹サイト『クラカジ』もあわせてご覧ください。</p>
            <a class="read-more" href="https://kurakaji.vercel.app/" target="_blank" rel="noopener">姉妹サイト『クラカジ』を見る →</a>
          </div>
        </div>
      </section>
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
    cat_products = [p for p in cat_products if p["id"] not in SOLDOUT_IDS]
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

    pr_section = ""
    if cat["slug"] == "storage":
        pr_section = f"""
        <div class="cta-box" style="text-align:left;">
          <span class="badge">PR</span>
          <p style="margin:4px 0 0;font-size:0.95rem;">家具・収納棚をまとめて探すなら：{AFFILIATE_LINKS["shirai"]}</p>
        </div>"""

    cat_articles = [a for a in MATOME_ARTICLES if a["category"] == cat["slug"]][:12]
    cat_art_html = "".join(
        f'<li><a href="/articles/{a["slug"]}/">{esc(a["title"])}</a></li>'
        for a in cat_articles
    )
    cg = CATEGORY_GUIDES[cat["slug"]]
    points_html = "".join(f"<li>{esc(pt)}</li>" for pt in cg["points"])
    cat_faq_html = "".join(
        f'<div style="margin-bottom:14px;"><h3>Q. {esc(q)}</h3><p style="margin:4px 0 0;">A. {esc(a)}</p></div>'
        for q, a in cg["faqs"]
    )
    cat_faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in cg["faqs"]
        ],
    }

    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <section class="section">
        <h1 class="section-title">{esc(cg['h1'])}（{len(cat_products)}件）</h1>
        <p>{esc(cg['intro'])}</p>
        <div class="conclusion-box">
          <strong>{esc(cat['name'])}で押さえておきたい3つの視点</strong>
          <ul style="margin:6px 0 0;padding-left:20px;">{points_html}</ul>
        </div>
        {f'<section style="margin:16px 0;"><h2 class="section-title">{esc(cat["name"])}の関連特集記事</h2><ul style="padding-left:20px;">{cat_art_html}</ul></section>' if cat_art_html else ''}
        {pr_section}
        <div class="grid">{cards}</div>
        <section style="margin-top:28px;">
          <h2 class="section-title">{esc(cat['name'])}のよくある質問（FAQ）</h2>
          {cat_faq_html}
        </section>
      </section>
    </div>
    """

    item_list_ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"{cat['name']}の便利グッズ一覧",
        "numberOfItems": len(cat_products),
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": idx,
                "url": f"{SITE_DOMAIN}/products/{p['id']}/",
                "name": p["name"],
            }
            for idx, p in enumerate(cat_products, 1)
        ],
    }

    return render_layout(
        title=f"{cg['title']}｜{SITE_NAME}",
        description=cg["intro"],
        canonical_path=f"/categories/{cat['slug']}/",
        body_html=body,
        categories=categories,
        og_image=cat_products[0]["image"] if cat_products else "",
        json_ld_list=[breadcrumb_ld(crumbs), item_list_ld, cat_faq_ld],
    )


def extract_product_specs(product: dict) -> dict:
    text = f"{product.get('name', '')} {product.get('description', '')}"
    size_matches = re.findall(r"約?\d+(?:[.\-〜～×xX]\d+)*\s*(?:cm|mm|m|g|kg|L|ml|インチ)", text, re.I)
    color_match = re.search(r"全\d+(?:色|カラー|種)", text)
    clean_for_set = re.sub(r"平皿\d+[〜～\-]?\d*枚", "", text)
    set_matches = re.findall(r"\d+\s*(?:個セット|本セット|枚セット|ピンチ|組)", clean_for_set)
    mat_keywords = ["アクリル", "真鍮", "陶器", "ステンレス", "スチール", "シリコン", "低反発", "メモリーフォーム", "不織布", "PP", "ABS", "PVC", "ガラス", "木製", "綿", "コットン", "ポリエステル", "アルミ"]
    found_mats = [m for m in mat_keywords if m.lower() in text.lower()]
    return {
        "size": " / ".join(dict.fromkeys(size_matches)) if size_matches else "",
        "color": color_match.group(0) if color_match else "",
        "set_count": " / ".join(dict.fromkeys(set_matches)) if set_matches else "",
        "material": "・".join(found_mats) if found_mats else "",
    }


def get_product_seo_title(product: dict, cat: dict) -> str:
    specs = extract_product_specs(product)
    guide = PILLAR_PRODUCT_GUIDES.get(product["id"]) or build_dynamic_product_guide(product, cat, specs)
    return guide["title"]


def generate_product_page(product: dict, cat: dict, related: list, categories: list) -> str:
    crumbs = [
        ("ホーム", "/"),
        (cat["name"], f"/categories/{cat['slug']}/"),
        (product["name"], f"/products/{product['id']}/"),
    ]
    base_name = product["name"].split("｜")[0].strip()
    desc_text = product["description"] or f"{product['name']}は、{cat['name']}の整理や日々の暮らしに取り入れやすいアイテムです。"
    desc_text = re.sub(r"【配送・返品について】.*", "", desc_text, flags=re.S)
    desc_text = re.sub(r"ご注文確認後、通常3〜7日程度で発送します.*", "", desc_text, flags=re.S)
    desc_text = re.sub(r"[※・\s]*モニター環境により[^。]*。?", "", desc_text, flags=re.S).strip()
    desc_text = f"{desc_text}（{base_name}はご注文確認後3〜7日程度で全国送料無料にて発送予定。初期不良等は到着後3日以内にご連絡ください）"
    short_desc = desc_text[:140] + ("..." if len(desc_text) > 140 else "")
    specs = extract_product_specs(product)
    guide = PILLAR_PRODUCT_GUIDES.get(product["id"]) or build_dynamic_product_guide(product, cat, specs)
    page_h1 = guide["title"]
    good_for = guide["good_for"]
    bad_for = guide["bad_for"]
    checked_nums = " / ".join([v for v in (specs["size"], specs["set_count"], specs["color"]) if v != "表記なし"]) or "商品ページ内表記なし（価格のみ確認済み）"

    is_soldout = product["id"] in SOLDOUT_IDS
    faqs = guide.get("faqs") or [
        (f"{base_name}の価格はいくらですか？", f"{base_name}の参考価格は{format_price(product['price'])}で、全品5%OFFクーポン「7PWC9EJ3」（2027/1/31まで）および全品送料無料の対象です。"),
        (f"{base_name}のサイズやセット内容は？", f"{base_name}の確認できた表記は、サイズ・容量：{specs['size']}／セット内容・入数：{specs['set_count']}／カラー：{specs['color']}です。"),
        (f"{base_name}はどんな人に向いていますか？", good_for),
        (f"{base_name}が向かないケースはありますか？", bad_for),
        (f"{base_name}を購入する前に確認すべきポイントは？", f"{base_name}の設置・収納予定場所の実寸（幅・奥行き・高さ）と、BASE公式ショップ上の最新在庫・注意事項をご確認ください。"),
    ]
    if is_soldout:
        faqs = [
            (
                q,
                f"{base_name}は現在BASE公式ショップでの販売を終了しており、価格案内やクーポン・在庫確認の対象外です。"
                if any(k in a for k in ["円", "クーポン", "7PWC9EJ3", "BASE", "在庫"])
                else a,
            )
            for q, a in faqs
        ]
    faq_html = "".join(
        f'<div style="margin-bottom:14px;"><h3>Q. {esc(q)}</h3><p style="margin:4px 0 0;">A. {esc(a)}</p></div>'
        for q, a in faqs
    )
    related_articles = [
        a for a in MATOME_ARTICLES if a["category"] == product["category"]
    ][:3]
    if len(related_articles) < 3:
        related_articles += [
            a for a in MATOME_ARTICLES if a not in related_articles
        ][: 3 - len(related_articles)]
    related_articles_html = "".join(
        f'<li><a href="/articles/{a["slug"]}/">{esc(base_name)}とあわせて読みたい：{esc(a["title"].split("｜")[0])}</a></li>'
        for a in related_articles
    )

    guide_html = guide.get("guide_html", "")

    use_case_groups = [
        ["トレカ", "スリーブ", "ローダー", "リフィル"],
        ["ハンガー", "ピンチ", "脱湿", "ウールボール"],
        ["水切り", "シンク", "ゴミ袋", "排水口"],
        ["日傘", "折りたたみ日傘"],
        ["手袋", "ミトン", "スノーグローブ"],
        ["レッグウォーマー", "フットカバー"],
        ["ネックレス", "リング", "ペンダント"],
        ["アラジンランプ", "スルメダン", "ストームグラス", "お香", "キャンドルホルダー"],
        ["枕", "ピロー", "クッション", "耳栓", "アイマスク"],
        ["ケーブル収納", "電源"],
    ]
    p_text = f"{product['name']} {product.get('description', '')}"
    p_groups = [g for g in use_case_groups if any(k in p_text for k in g)]
    filtered_related = []
    if p_groups:
        kws = [k for g in p_groups for k in g]
        for r in related:
            r_text = f"{r['name']} {r.get('description', '')}"
            if any(k in r_text for k in kws):
                filtered_related.append(r)

    related_sorted = sorted([r for r in filtered_related if r["id"] not in SOLDOUT_IDS], key=lambda r: (int(product["id"]) + int(r["id"])) % 997)[:4]
    related_html = ""
    for r in related_sorted:
        r_base = r["name"].split("｜")[0].strip()
        related_html += f"""
        <article class="card">
          <a href="/products/{r['id']}/" class="card-img-wrap">
            <img src="{esc(r['image'])}" alt="{esc(r['name'])}" loading="lazy" />
          </a>
          <div class="card-body">
            <h3 class="card-title"><a href="/products/{r['id']}/">{esc(base_name)}の比較候補：{esc(r_base)}</a></h3>
            <div class="card-price">{esc(format_price(r['price']))}</div>
          </div>
        </article>"""

    hero_right_html = (
        f'<p style="font-size:1.15rem;font-weight:800;color:#991b1b;margin:0 0 12px;">販売終了（取り扱い終了）</p>'
        f'<p style="font-size:0.9rem;color:var(--text-muted);margin:0;">{esc(SOLDOUT_NOTICES[product["id"]])}</p>'
        if is_soldout
        else f'''<p style="font-size:1.35rem;font-weight:800;color:var(--primary-dark);margin:0 0 12px;">
              {esc(format_price(product['price']))}
            </p>
            <p style="font-size:0.9rem;color:var(--text-muted);margin:0 0 16px;">
              ※{esc(base_name)}の価格・在庫・送料条件の最新情報はBASE公式ショップでご確認ください。
            </p>
            <a class="btn btn-primary btn-block" href="{esc(product['url'])}" target="_blank" rel="noopener">
              BASE公式ショップで詳細・購入を見る
            </a>'''
    )
    soldout_banner_html = (
        f'<div class="conclusion-box" style="border-left-color:#dc2626;background:#fef2f2;margin-bottom:16px;"><strong style="color:#991b1b;">販売終了のお知らせ</strong><p style="margin:0;">{esc(SOLDOUT_NOTICES[product["id"]])}</p></div>'
        if is_soldout else ""
    )

    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <article class="article-wrap">
        <header class="article-header">
          <span class="badge">{esc(cat['name'])}</span>
          <h1>{esc(page_h1)}</h1>
          <p style="color:var(--text-muted);font-size:0.88rem;margin:6px 0 0;">対象商品：{esc(product['name'])} ／ 最終更新日：{TODAY_ISO}</p>
        </header>
        {soldout_banner_html}

        <div class="product-hero">
          <div>
            <img src="{esc(product['image'])}" alt="{esc(product['name'])}" />
          </div>
          <div>
            {hero_right_html}
          </div>
        </div>

        {"" if is_soldout else render_coupon_box(product['url'], base_name)}

        <div class="conclusion-box">
          <strong>【結論】{esc(base_name)}が向く人・向かない人・確認数値</strong>
          <ul style="margin:6px 0 0;padding-left:20px;">
            <li><strong>向く人：</strong>{esc(good_for)}</li>
            <li><strong>向かない人：</strong>{esc(bad_for)}</li>
            <li><strong>確認数値：</strong>{esc(checked_nums)}{"" if is_soldout else f"（参考価格：{esc(format_price(product['price']))}）"}</li>
          </ul>
        </div>

        <section>
          <h2 class="section-title">{esc(cat['name'])}の悩みを解決するポイント（{esc(base_name)}）</h2>
          <p>「{esc(product['name'])}」は、{esc(cat['name'])}周りの使い勝手を見直したい方や、日々の片付け・暮らしの作業を少しでもスムーズにしたい方に向いているアイテムです。</p>
        </section>

        <section>
          <h2 class="section-title">商品の特徴・魅力</h2>
          <p>{esc(desc_text)}</p>
        </section>

        {"" if is_soldout else f'''<div class="cta-box">
          <p style="margin:0 0 10px;font-weight:700;">{esc(base_name)}のサイズやカラー展開、最新の在庫状況は公式ショップで確認できます</p>
          <a class="btn btn-primary" href="{esc(product['url'])}" target="_blank" rel="noopener">
            {esc(product['name'])}をBASEで見る
          </a>
        </div>'''}

        <section>
          <h2 class="section-title">商品スペック・概要（確認済み仕様）</h2>
          <table class="spec-table">
            <tr><th>商品名</th><td>{esc(product['name'])}</td></tr>
            <tr><th>カテゴリ</th><td><a href="/categories/{cat['slug']}/">{esc(cat['name'])}</a></td></tr>
            {f"<tr><th>サイズ・容量</th><td>{esc(specs['size'])}</td></tr>" if specs['size'] else ""}
            {f"<tr><th>カラー・種類</th><td>{esc(specs['color'])}</td></tr>" if specs['color'] else ""}
            {f"<tr><th>セット内容・入数</th><td>{esc(specs['set_count'])}</td></tr>" if specs['set_count'] else ""}
            {f"<tr><th>素材</th><td>{esc(specs['material'])}</td></tr>" if specs['material'] else ""}
            {"" if any(specs.values()) else "<tr><th>メーカー仕様詳細</th><td>詳細仕様は未記載</td></tr>"}
            {"" if is_soldout else f"<tr><th>価格（参考）</th><td>{esc(format_price(product['price']))}</td></tr>"}
            {"" if is_soldout else f'<tr><th>販売ショップ</th><td><a href="{esc(product["url"])}" target="_blank" rel="noopener">クラカジ BASE公式ショップ</a></td></tr>'}
          </table>
        </section>

        {guide_html}

        <section>
          <h2 class="section-title">この悩みに関連する特集記事</h2>
          <ul style="padding-left:20px;">{related_articles_html}</ul>
          <p style="margin-top:8px;"><a class="read-more" href="/categories/{cat['slug']}/">{esc(cat['name'])}の全商品を比較する →</a></p>
        </section>

        <section>
          <h2 class="section-title">よくある質問（FAQ）</h2>
          {faq_html}
        </section>

        {"" if is_soldout else f'''<div class="cta-box">
          <a class="btn btn-primary btn-block" href="{esc(product['url'])}" target="_blank" rel="noopener">
            BASE公式ショップで購入手続きへ進む
          </a>
        </div>'''}
      </article>

      {f'<section class="section"><h2 class="section-title">関連するおすすめ商品</h2><div class="grid">{related_html}</div></section>' if related_html else ''}

      <section class="section">
        <h2 class="section-title">あわせて読みたい特集記事</h2>
        <ul style="padding-left:20px;">
          {"".join(f'<li><a href="/articles/{m["slug"]}/">{esc(m["title"])}</a></li>' for m in [a for a in MATOME_ARTICLES if a["category"] == cat["slug"]][:3] or MATOME_ARTICLES[:3])}
        </ul>
      </section>
    </div>
    """

    product_ld = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": product["name"],
        "image": [product["image"]] if product["image"] else [],
        "description": short_desc,
        "offers": (
            {"@type": "Offer", "availability": "https://schema.org/OutOfStock"}
            if is_soldout
            else {
                "@type": "Offer",
                "url": product["url"],
                "priceCurrency": "JPY",
                "price": product["price"],
                "availability": "https://schema.org/InStock",
            }
        ),
    }
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": product["name"],
        "datePublished": TODAY_ISO,
        "dateModified": TODAY_ISO,
        "image": [product["image"]] if product["image"] else [],
    }
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }

    return render_layout(
        title=f"{page_h1}｜{SITE_NAME}",
        description=f"{page_h1}。{base_name}の効果・効く条件・向かないケース・確認済みスペックを解説。{short_desc}",
        canonical_path=f"/products/{product['id']}/",
        body_html=body,
        categories=categories,
        og_image=product["image"],
        og_type="article",
        json_ld_list=[product_ld, article_ld, breadcrumb_ld(crumbs), faq_ld],
        footer_label=f"{base_name}の商品詳細",
    )


def generate_matome_page(article: dict, products: list, categories: list) -> str:
    crumbs = [("ホーム", "/"), (article["title"], f"/articles/{article['slug']}/")]

    if "product_ids" in article:
        id_map = {p["id"]: p for p in products if p["id"] not in SOLDOUT_IDS}
        matched = [id_map[pid] for pid in article["product_ids"] if pid in id_map]
    else:
        matched = []
        for p in products:
            if p["id"] in SOLDOUT_IDS or p["category"] != article["category"]:
                continue
            text = f"{p['name']} {p['description']}".lower()
            if any(kw.lower() in text for kw in article["keywords"]):
                matched.append(p)
        if len(matched) < 3:
            for p in products:
                if p["id"] not in SOLDOUT_IDS and p["category"] == article["category"] and p not in matched:
                    matched.append(p)
        matched = matched[:5]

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

    sections_html = ""
    for h2_title, sub_items in article["sections"]:
        sub_html = "".join(
            f"<h3>{esc(h3_title)}</h3><p>{esc(para)}</p>"
            for h3_title, para in sub_items
        )
        sections_html += f'<section><h2 class="section-title">{esc(h2_title)}</h2>{sub_html}</section>'

    faq_html = "".join(
        f'<div style="margin-bottom:14px;"><h3>Q. {esc(q)}</h3><p style="margin:4px 0 0;">A. {esc(a)}</p></div>'
        for q, a in article["faqs"]
    )

    related_articles = [
        a for a in MATOME_ARTICLES if a["slug"] != article["slug"] and a["category"] == article["category"]
    ][:3]
    if len(related_articles) < 3:
        related_articles += [
            a for a in MATOME_ARTICLES if a["slug"] != article["slug"] and a not in related_articles
        ][: 3 - len(related_articles)]
    short_art_rel = article["title"].split("｜")[0]
    related_articles_html = "".join(
        f'<li><a href="/articles/{a["slug"]}/">{esc(short_art_rel)}とあわせて読みたい：{esc(a["title"].split("｜")[0])}</a></li>'
        for a in related_articles
    )

    pr_items = list(article["custom_pr_items"]) if "custom_pr_items" in article else []
    if "custom_pr_items" not in article:
        if article["category"] == "storage":
            pr_items.append(f"<li><strong>収納家具・ラックを探す：</strong>{AFFILIATE_LINKS['shirai']}</li>")
        if article["category"] == "kitchen":
            pr_items.append(f"<li><strong>調理器具の注目アイテム：</strong>{AFFILIATE_LINKS['tobest']}</li>")
        if article["slug"] in ("sleep-environment", "winter-dry-cold", "petit-gift"):
            pr_items.append(f"<li><strong>おうち美容・ケアアイテム：</strong>{AFFILIATE_LINKS['wavewave']}</li>")
        if article["slug"] in ("hitorigurashi-storage", "hitorigurashi-kitchen", "moving-essentials"):
            pr_items.append(f"<li><strong>家電・家具をレンタルで揃える：</strong>{AFFILIATE_LINKS['kasite']}</li>")
            pr_items.append(f"<li><strong>初期費用を抑えた一人暮らし物件：</strong>{AFFILIATE_LINKS['xross_oneroom']} / {AFFILIATE_LINKS['xross_house']}</li>")
        if article["category"] == "interior" or article["slug"] in ("living-table-organization", "sleep-environment", "hobby-room"):
            pr_items.append(f"<li><strong>ラグ・カーテン・おしゃれインテリア：</strong>{AFFILIATE_LINKS['cucan']} / {AFFILIATE_LINKS['indoorplus']} / {AFFILIATE_LINKS['acex']}</li>")
        pr_items.append(f"<li><strong>幅広い日用品・雑貨を比較する：</strong>{AFFILIATE_LINKS['rakuten']}</li>")
    pr_links_html = f"""
        <section>
          <h2 class="section-title">関連ショップ・参考リンク（PR）</h2>
          <ul style="padding-left:20px;">{"".join(pr_items)}</ul>
        </section>"""

    compare_reasons = article.get("compare_reasons", {})
    top3_rows = ""
    for idx, p in enumerate(matched[:3], 1):
        p_base = p["name"].split("｜")[0].strip()
        short_point = compare_reasons.get(
            p["id"],
            f"{p_base}は{article['keywords'][0]}の用途に合い、{format_price(p['price'])}で導入しやすいアイテムです",
        )
        top3_rows += f"""
        <tr>
          <td><strong>{idx}位</strong></td>
          <td><a href="/products/{p['id']}/">{esc(p['name'])}</a></td>
          <td style="white-space:nowrap;font-weight:700;color:var(--primary-dark);">{esc(format_price(p['price']))}</td>
          <td>{esc(short_point)}</td>
          <td><a class="btn btn-primary" style="padding:6px 10px;font-size:0.8rem;white-space:nowrap;" href="{esc(p['url'])}" target="_blank" rel="noopener">BASEで見る</a></td>
        </tr>"""

    kw_main = article["keywords"][0] if article.get("keywords") else article["category"]
    short_art = article["title"].split("｜")[0]
    compare_table_section = ""
    if top3_rows:
        compare_table_section = f"""
        <section>
          <h2 class="section-title">商品比較表（{len(matched[:3])}件）</h2>
          <div class="compare-table-wrap">
            <table class="compare-table">
              <thead>
                <tr><th>順位</th><th>商品名</th><th>価格</th><th>特徴・おすすめポイント</th><th>公式ショップ</th></tr>
              </thead>
              <tbody>{top3_rows}</tbody>
            </table>
          </div>
        </section>"""

    if "custom_conclusion_html" in article:
        conclusion_and_compare_html = article["custom_conclusion_html"]
    else:
        conclusion_and_compare_html = f"""
        <div class="conclusion-box">
          <strong>【結論】{esc(short_art)}のポイント</strong>
          <p style="margin:0;">{esc(article['description'])} 「{esc(kw_main)}」を軸に、自宅のスペースと用途に合うアイテムから選ぶのが{esc(short_art)}で失敗しない近道です。</p>
        </div>
        {compare_table_section}"""

    lead_extra_html = "".join(f"<p>{esc(lp)}</p>" for lp in article.get("lead_paragraphs", []))
    extra_html = article.get("extra_html", "")
    after_sections_html = ""
    for h2_title, sub_items in article.get("sections_after_extra", []):
        sub_html = "".join(
            f"<h3>{esc(h3_title)}</h3><p>{esc(para)}</p>"
            for h3_title, para in sub_items
        )
        after_sections_html += f'<section><h2 class="section-title">{esc(h2_title)}</h2>{sub_html}</section>'
    prod_grid_heading = article.get("prod_grid_heading") or f"{short_art}に合うアイテム一覧"

    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <article class="article-wrap">
        <header class="article-header">
          <span class="badge badge-accent">暮らしの特集記事</span>
          <h1>{esc(article['title'])}</h1>
          <p style="color:var(--text-muted);font-size:0.9rem;">公開日: {TODAY_ISO}</p>
        </header>

        <p>{esc(article['description'])}</p>
        {lead_extra_html}

        {conclusion_and_compare_html}

        {sections_html}
        {extra_html}
        {after_sections_html}

        {f'<section class="section"><h2 class="section-title">{esc(prod_grid_heading)}</h2><div class="grid">{prod_cards}</div></section>' if prod_cards else ''}

        <section>
          <h2 class="section-title">よくある質問（FAQ）</h2>
          {faq_html}
        </section>

        <section>
          <h2 class="section-title">あわせて読みたい関連記事</h2>
          <ul style="padding-left:20px;">{related_articles_html}</ul>
        </section>

        {pr_links_html}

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
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in article["faqs"]
        ],
    }

    return render_layout(
        title=f"{article['title']}｜{SITE_NAME}",
        description=article["description"],
        canonical_path=f"/articles/{article['slug']}/",
        body_html=body,
        categories=categories,
        og_image=article.get("og_image") or (matched[0]["image"] if matched else ""),
        og_type="article",
        json_ld_list=[article_ld, faq_ld, breadcrumb_ld(crumbs)],
    )


def write_page(rel_path: str, content: str, urls: list):
    out_path = DIST_DIR / rel_path.lstrip("/")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(content, encoding="utf-8")
    url_path = "/" + rel_path.lstrip("/").replace("index.html", "")
    urls.append(f"{SITE_DOMAIN}{url_path}")


def generate_about_page(categories: list) -> str:
    crumbs = [("ホーム", "/"), ("運営者情報", "/about/")]
    body = f"""
    <div class="container">
      {render_breadcrumb_html(crumbs)}
      <article class="article-wrap">
        <header class="article-header">
          <span class="badge">運営情報</span>
          <h1>運営者情報・サイトについて</h1>
          <p style="color:var(--text-muted);font-size:0.88rem;margin:6px 0 0;">最終更新日：{TODAY_ISO}</p>
        </header>
        <section>
          <h2 class="section-title">当サイトについて</h2>
          <p>「{esc(SITE_NAME)}」は、毎日の暮らし・家事・収納・防災・デスクワークの悩みを解決する便利グッズを、実際の用途や選び方の基準とあわせてわかりやすく紹介する情報サイトです。</p>
          <p>商品の販売は公式BASEショップ（<a href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">{esc(BASE_SHOP_URL)}</a>）にて行っております。</p>
        </section>
        <section>
          <h2 class="section-title">運営情報・姉妹サイト</h2>
          <table class="spec-table">
            <tr><th>サイト名</th><td>{esc(SITE_NAME)}</td></tr>
            <tr><th>運営</th><td>クラカジ編集部</td></tr>
            <tr><th>公式ショップ</th><td><a href="{esc(BASE_SHOP_URL)}" target="_blank" rel="noopener">クラカジ BASE公式ショップ</a></td></tr>
            <tr><th>姉妹サイト</th><td><a href="https://kurakaji.vercel.app/" target="_blank" rel="noopener">クラカジ（暮らし・家事の時短メディア）</a></td></tr>
            <tr><th>お問い合わせ</th><td>公式BASEショップのお問い合わせフォームよりご連絡ください。</td></tr>
          </table>
        </section>
        <section>
          <h2 class="section-title">免責事項・アフィリエイトについて</h2>
          <p>当サイトでは、商品の価格・在庫・仕様について公式ショップの情報をもとに記載しておりますが、最新の正確な情報は必ず販売ページにてご確認ください。また、一部の記事内ではアフィリエイトプログラム（PR表記あり）を利用して商品・サービスを紹介しています。</p>
        </section>
      </article>
    </div>
    """
    return render_layout(
        title=f"運営者情報｜{SITE_NAME}",
        description=f"{SITE_NAME}の運営者情報、公式BASEショップ、姉妹サイト、免責事項についてご案内します。",
        canonical_path="/about/",
        body_html=body,
        categories=categories,
        json_ld_list=[breadcrumb_ld(crumbs)],
    )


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
    write_page("about/index.html", generate_about_page(categories), sitemap_urls)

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

    # 7. favicon.svg
    favicon_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="{PRIMARY_COLOR}"/>
  <text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" fill="#ffffff" font-family="sans-serif" font-size="34" font-weight="bold">ク</text>
</svg>
"""
    (DIST_DIR / "favicon.svg").write_text(favicon_svg, encoding="utf-8")

    # 8. 404.html
    not_found_body = """
    <div class="container">
      <div class="article-wrap" style="text-align:center;padding:48px 24px;">
        <h1>404 - ページが見つかりません</h1>
        <p>お探しのページは移動または削除された可能性があります。</p>
        <a class="btn btn-primary" href="/">トップページへ戻る</a>
      </div>
    </div>
    """
    (DIST_DIR / "404.html").write_text(
        render_layout(
            title=f"ページが見つかりません｜{SITE_NAME}",
            description="お探しのページは見つかりませんでした。",
            canonical_path="/404.html",
            body_html=not_found_body,
            categories=categories,
        ),
        encoding="utf-8",
    )

    print(f"Generated {len(sitemap_urls)} HTML pages (+ 404.html) in {DIST_DIR}")


if __name__ == "__main__":
    main()
