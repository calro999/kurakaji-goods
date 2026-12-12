# クラカジ便利グッズ店（SEO特化・静的サイト）

BASEショップ [クラカジ](https://rakukaji.base.shop) の全商品（101件）を紹介・誘導するためのSEO特化型静的サイトです。Python標準ライブラリのみで動作し、外部パッケージのインストールなしで再生成できます。

## ディレクトリ構成

```text
kura/
├── data/
│   └── products.json          # BASEから取得した全101商品のデータ
├── scripts/
│   ├── fetch_products.py      # sitemap.xml と各商品ページから商品情報を取得
│   └── generate_site.py       # data/products.json から dist/ へ静的サイトを生成
├── dist/                      # 生成された静的サイト一式（公開対象）
│   ├── index.html             # トップページ（1ページ）
│   ├── categories/<slug>/     # カテゴリページ（10ページ）
│   ├── products/<id>/         # 商品記事ページ（101ページ）
│   ├── articles/<slug>/       # まとめ・お悩み別記事（10ページ）
│   ├── assets/style.css       # スタイルシート（ティールグリーン #0E7C6B 基調）
│   ├── sitemap.xml            # 全122 URL収録
│   └── robots.txt             # クローラ向け設定
└── README.md
```

## ドメインの一括変更

公開前に [scripts/generate_site.py](file:///Users/mac/Downloads/kura/scripts/generate_site.py) 冒頭の定数 `SITE_DOMAIN` を実際の公開ドメインに変更してください。`canonical`、OGP、`BreadcrumbList`、`sitemap.xml`、`robots.txt` に一括反映されます。

```python
SITE_DOMAIN = "https://your-domain.example.com"
```

## 再生成手順

### 1. 商品データを最新化する（BASEショップ更新時）

```bash
python3 scripts/fetch_products.py
```

### 2. 静的サイトを生成する

```bash
python3 scripts/generate_site.py
```

### 3. ローカルでプレビューする

```bash
python3 -m http.server 8000 --directory dist
```

ブラウザで `http://localhost:8000` を開いて確認できます。

## 公開手順

生成された `dist/` フォルダをそのまま静的ホスティングへデプロイできます。

### Vercel の場合

1. Vercel CLI をインストール済みの場合、`dist` を指定してデプロイします。
   ```bash
   npx vercel dist --prod
   ```
2. Git連携でデプロイする場合は、プロジェクト設定の **Output Directory** に `dist` を指定してください（Build Command は空欄、または `python3 scripts/generate_site.py` を指定）。

### Cloudflare Pages の場合

1. Cloudflare ダッシュボードの **Workers & Pages** → **Create** → **Pages** を選択します。
2. Gitリポジトリを接続する場合：
   - **Build command**: `python3 scripts/generate_site.py`
   - **Build output directory**: `dist`
3. 直接アップロードする場合は、`dist/` フォルダをドラッグ＆ドロップするか Wrangler CLI を使用します。
   ```bash
   npx wrangler pages deploy dist
   ```
