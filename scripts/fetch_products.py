#!/usr/bin/env python3
"""Fetch all product URLs from rakukaji.base.shop/sitemap.xml and save to data/products.json."""

import concurrent.futures
import html as html_lib
import json
import os
import re
import time
import urllib.request
from pathlib import Path

SITEMAP_URL = "https://rakukaji.base.shop/sitemap.xml"
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "products.json"

CATEGORIES = [
    {"slug": "storage", "name": "収納", "description": "クローゼット・玄関・引き出しなど暮らしの整理整頓に役立つ収納アイテム"},
    {"slug": "kitchen", "name": "キッチン", "description": "狭いキッチンでも使いやすい省スペース収納や調理・整理グッズ"},
    {"slug": "laundry-cleaning", "name": "洗濯・掃除", "description": "部屋干しや毎日の洗濯・お掃除を快適にする便利アイテム"},
    {"slug": "desk", "name": "デスク周り", "description": "在宅ワークや学習環境を整えるデスク整理・配線収納グッズ"},
    {"slug": "hobby", "name": "趣味・ホビー", "description": "トレカ・推し活・コレクションの保護や整理に便利なホビー用品"},
    {"slug": "interior", "name": "インテリア・置物", "description": "お部屋の雰囲気づくりや季節の飾りに使えるインテリア雑貨"},
    {"slug": "fortune-stone", "name": "開運・天然石", "description": "天然石や縁起モチーフを取り入れた置物・インテリア小物"},
    {"slug": "fashion", "name": "ファッション・アクセサリー", "description": "普段使いしやすいアクセサリーやファッション小物"},
    {"slug": "pet", "name": "ペット", "description": "犬・猫など大切なペットとの暮らしをサポートするアイテム"},
    {"slug": "disaster-life", "name": "防災・暮らし", "description": "もしもの備えや日常の安心・快適さを支える暮らしのグッズ"},
]

CATEGORY_KEYWORDS = [
    ("pet", ["ペット", "犬", "猫", "ドッグ", "キャット", "リード", "首輪", "給水"]),
    ("fortune-stone", ["天然石", "開運", "パワーストーン", "水晶", "風水", "招き猫", "龍", "縁起", "御守り", "お守り", "金運", "魔除け", "ヒキュウ", "貔貅", "仏", "干支"]),
    ("fashion", ["ネックレス", "ブレスレット", "ピアス", "イヤリング", "リング", "指輪", "バッグ", "ポーチ", "財布", "帽子", "靴下", "ベルト", "ファッション", "アクセサリー", "ヘア"]),
    ("hobby", ["トレカ", "トレーディングカード", "カード", "推し活", "アクスタ", "フィギュア", "コレクション", "ホビー", "ゲーム", "プラモデル"]),
    ("kitchen", ["キッチン", "シンク", "冷蔵庫", "食器", "鍋", "フライパン", "調味料", "水切り", "まな板", "包丁", "レンジ", "マグネット", "ラップ", "カトラリー", "食品"]),
    ("laundry-cleaning", ["洗濯", "物干し", "部屋干し", "ハンガー", "ピンチ", "掃除", "モップ", "ブラシ", "コロコロ", "ゴミ箱", "ランドリー", "洗剤", "雑巾", "ワイパー"]),
    ("desk", ["デスク", "パソコン", "PC", "モニター", "ケーブル", "配線", "キーボード", "ペン立て", "文房具", "ノート", "スマホスタンド", "タブレット", "在宅", "テレワーク"]),
    ("disaster-life", ["防災", "非常", "緊急", "懐中電灯", "ライト", "防寒", "冷え", "乾燥", "加湿", "湯たんぽ", "保温", "カイロ", "救急", "停電", "避難", "安全"]),
    ("interior", ["インテリア", "置物", "オブジェ", "花瓶", "フラワーベース", "時計", "ウォール", "ポスター", "キャンドル", "照明", "ランプ", "雑貨", "飾り"]),
    ("storage", ["収納", "ボックス", "ケース", "ラック", "棚", "クローゼット", "押入れ", "玄関", "シューズ", "隙間", "折りたたみ", "引き出し", "仕切り", "バスケット", "ハンガーラック"]),
]


def classify_product(name: str, description: str) -> str:
    text = f"{name} {description}".lower()
    for slug, keywords in CATEGORY_KEYWORDS:
        for kw in keywords:
            if kw.lower() in text:
                return slug
    return "storage"


def fetch_url(url: str, retries: int = 3) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        },
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            if attempt == retries - 1:
                raise e
            time.sleep(1.0 * (attempt + 1))
    return ""


def parse_product(url: str) -> dict:
    html = fetch_url(url)
    item_id = url.rstrip("/").split("/")[-1]

    ld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    product_ld = None
    for block in ld_blocks:
        try:
            data = json.loads(block.strip())
            if isinstance(data, dict) and data.get("@type") == "Product":
                product_ld = data
                break
        except json.JSONDecodeError:
            continue

    name = ""
    description = ""
    price = 0
    image = ""

    if product_ld:
        name = html_lib.unescape(str(product_ld.get("name", "")).strip())
        description = html_lib.unescape(str(product_ld.get("description", "")).strip())
        offers = product_ld.get("offers", {})
        if isinstance(offers, list) and offers:
            offers = offers[0]
        if isinstance(offers, dict):
            try:
                price = int(float(offers.get("price", 0)))
            except (ValueError, TypeError):
                price = 0
        imgs = product_ld.get("image", [])
        if isinstance(imgs, list) and imgs:
            image = str(imgs[0])
        elif isinstance(imgs, str):
            image = imgs

    if not name:
        m = re.search(r'<meta property="og:title" content="(.*?)"', html)
        if m:
            name = html_lib.unescape(m.group(1).split(" | ")[0].strip())

    og_img = re.search(r'<meta property="og:image" content="(.*?)"', html)
    if og_img:
        image = html_lib.unescape(og_img.group(1).strip())

    description = re.sub(r"\s+", " ", description).strip()
    category = classify_product(name, description)

    return {
        "id": item_id,
        "url": url,
        "name": name,
        "price": price,
        "description": description,
        "image": image,
        "category": category,
    }


def main():
    print(f"Fetching sitemap: {SITEMAP_URL}")
    sitemap_xml = fetch_url(SITEMAP_URL)
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap_xml)
    item_urls = [u.strip() for u in locs if "/items/" in u]
    print(f"Found {len(item_urls)} product URLs.")

    products = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        future_to_url = {executor.submit(parse_product, u): u for u in item_urls}
        for i, future in enumerate(concurrent.futures.as_completed(future_to_url), 1):
            u = future_to_url[future]
            try:
                prod = future.result()
                products.append(prod)
                if i % 20 == 0 or i == len(item_urls):
                    print(f"Fetched {i}/{len(item_urls)}")
            except Exception as e:
                print(f"Error fetching {u}: {e}")

    # Sort deterministically by id
    products.sort(key=lambda x: x["id"])

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(
            {"shop_url": "https://rakukaji.base.shop", "categories": CATEGORIES, "products": products},
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"Saved {len(products)} products to {DATA_PATH}")


if __name__ == "__main__":
    main()
