from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

rows = [
    ["iphone", "Apple iPhone 16 128GB", "$799", "$899", "4.8", "12,450", "Apple", 1, "Free Delivery", "https://example.com/iphone-16", ""],
    ["iphone", "Samsung Galaxy S25 Ultra", "$1,199", "$1299", "4.7", "8.9k", "amazon", 2, "Prime", "https://example.com/s25", ""],
    ["iphone", "Apple iPhone 15 !!!", "$699", "$799", "4.6", "23,100", "AMAZON", 3, "", "https://example.com/iphone-15", ""],
    ["iphone", "Google Pixel 10 Pro", "$999", "Not Available", "4.5", "5,450", "BestBuy", 4, "Free pickup", "https://example.com/pixel", ""],
    ["iphone", "OnePlus 14 5G", "$649", "$699", "4.3", "many", "Walmart", 6, "Paid Delivery", "https://example.com/oneplus", ""],
    ["laptop", "Dell XPS 15 Laptop", "$1,499", "$1699", "4.6", "3,240", "Amazon", 1, "Prime", "https://example.com/xps15", ""],
    ["laptop", "HP Spectre x360", "$1,249", "$1399", "4.5", "2.2k", "Best Buy", 2, "Free Delivery", "https://example.com/spectre", ""],
    ["laptop", "Lenovo ThinkPad X1 Carbon", "$1,399", "$1599", "4.7", "1,740", "WAL MART", 3, "Free Delivery", "https://example.com/thinkpad", ""],
    ["laptop", "Apple MacBook Air M4", "$999", "$1099", "4.8", "7,560", "Apple", 4, "Free Delivery", "https://example.com/macbook-air", ""],
    ["laptop", "Dell Inspiron 15", "$549", "$649", "4.2", "5,100", "amazn", 8, "Prime", "https://example.com/inspiron", ""],
    ["headphones", "Sony WH-1000XM6 Headphones", "$399", "$449", "4.8", "18,900", "Amazon", 1, "Prime", "https://example.com/sony-xm6", ""],
    ["headphones", "Bose QuietComfort Ultra", "$429", "$499", "4.7", "11,300", "BestBuy", 2, "Free pickup", "https://example.com/bose-qc", ""],
    ["headphones", "Apple AirPods Pro 3", "$249", "$279", "4.6", "32,000", "Target", 3, "Free Delivery", "https://example.com/airpods", ""],
    ["headphones", "JBL Tune 770NC", "$129", "$179", "4.2", "6,200", "walmart", 5, "Paid Delivery", "https://example.com/jbl", ""],
    ["running shoes", "Nike Pegasus 42 Running Shoes", "$139", "$160", "4.5", "9,850", "Nike", 1, "Free Delivery", "https://example.com/pegasus", ""],
    ["running shoes", "Adidas Ultraboost 6", "$189", "$210", "4.4", "7,120", "Amazon", 2, "Prime", "https://example.com/ultraboost", ""],
    ["running shoes", "Puma Velocity Nitro", "$99", "$130", "4.1", "2,450", "Target", 5, "Free Delivery", "https://example.com/puma", ""],
    ["running shoes", "Nike Revolution 8", "$72", "$90", "4.0", "14,340", "Walmart", 8, "Paid Delivery", "https://example.com/revolution", ""],
    ["camera", "Canon EOS R8 Camera", "$1,299", "$1499", "4.7", "1,820", "Best Buy", 1, "Free pickup", "https://example.com/canon-r8", ""],
    ["camera", "Sony Alpha A7 IV", "$2,399", "$2499", "4.8", "2,060", "Amazon", 2, "Prime", "https://example.com/a7iv", ""],
    ["camera", "Canon EOS R50", "$679", "$799", "4.5", "3,120", "Walmart", 4, "Free Delivery", "https://example.com/r50", ""],
    ["camera", "Sony ZV-E10", "$698", "$749", "4.4", "4,100", "eBay", 7, "Unknown", "https://example.com/zve10", ""],
    ["tv", "LG OLED C5 55 Inch", "$1,599", "$1899", "4.8", "4,550", "Best Buy", 1, "Free Delivery", "https://example.com/lg-oled", ""],
    ["tv", "Samsung Neo QLED 65 Inch", "$1,899", "$2199", "4.7", "3,875", "Amazon", 2, "Prime", "https://example.com/samsung-tv", ""],
    ["tv", "Sony Bravia XR 55 Inch", "$1,499", "$1699", "4.6", "2,760", "Walmart", 4, "Free Delivery", "https://example.com/bravia", ""],
    ["tv", "LG UHD 50 Inch", "$399", "$499", "4.2", "6,810", "Target", 9, "Paid Delivery", "https://example.com/lg-uhd", ""],
    ["iphone", "Apple iPhone 16 128GB", "$799", "$899", "4.8", "12,450", "Apple", 1, "Free Delivery", "https://example.com/iphone-16", ""],
    ["laptop", "Unknown Budget Notebook", "$0", "$499", "6.1", "-10", "unknown", 200, None, "https://example.com/bad", ""],
]

df = pd.DataFrame(
    rows,
    columns=[
        "Keyword",
        "title",
        "price",
        "raw_price",
        "rating",
        "Reviews",
        "platform",
        "position",
        "Delivery",
        "Link",
        "thumbnail",
    ],
)

df.to_csv(RAW_DIR / "brand_dirty_dataset.csv", index=False)
print(f"Wrote {len(df)} rows to {RAW_DIR / 'brand_dirty_dataset.csv'}")
