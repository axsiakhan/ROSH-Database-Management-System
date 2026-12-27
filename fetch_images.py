import difflib
import json
import os
import re
import urllib.parse
import urllib.request

import db

SHOP = "https://rosh.com.pk"
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "products")

KNOWN = {
    "Rimal | Black Formal Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/9267184bdb574cd9bbeb87f4e73395ab.thumbnail.0000000000_small.jpg?v=1787746094",
    "Zenia | Black Formal Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/13f541c49cf843958c84a4102557b9de.thumbnail.0000000000_small.jpg?v=1786256860",
    "Zahra | Black Sparkle Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/31a472ef714c48ad865ca1a8455200c3.thumbnail.0000000000_small.jpg?v=1787670762",
    "Rose Bloom | Black Formal Kimono": "https://rosh.com.pk/cdn/shop/files/preview_images/d2207b6fb3724957a3d533deb532a155.thumbnail.0000000000_small.jpg?v=1784574582",
    "Zymal Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/7d5c5bf180b14061873cd0b704325a28.thumbnail.0000000000_small.jpg?v=1787848734",
    "Zaira Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/f408e2ec5abb41f48ad3994eecc76b55.thumbnail.0000000000_small.jpg?v=1787847666",
    "Black Gleam Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/1cf999adf9d84a669c8a2af7d759811a.thumbnail.0000000000_small.jpg?v=1787745898",
    "Turquoise Gleam Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/78796b4e114f4791b6e11b754db02109.thumbnail.0000000000_small.jpg?v=1787745898",
    "Ameera Blush Abaya": "https://rosh.com.pk/cdn/shop/files/preview_images/a8e289ef25ce49e2bb422c0f78f1ea68.thumbnail.0000000000_small.jpg?v=1787746094",
    "Amani Shine Abaya Pink": "https://rosh.com.pk/cdn/shop/files/preview_images/ee80c18bf1d143999cae2d8441b15fcb.thumbnail.0000000000_small.jpg?v=1784413904",
    "Amani Shine Abaya Green": "https://rosh.com.pk/cdn/shop/files/preview_images/f389a85bfb9f4c80a9723e2018875fac.thumbnail.0000000000_small.jpg?v=1784413910",
}


def simple(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def load_shop_photos():
    photos = {}
    page = 1
    while True:
        data = get_json(f"{SHOP}/products.json?limit=250&page={page}")
        products = data.get("products", [])
        if not products:
            break
        for p in products:
            if p.get("images"):
                photos[simple(p["title"])] = p["images"][0]["src"]
        page += 1
    return photos


def match(db_products, photos):
    found = []
    for p in db_products:
        key = simple(p["ProductName"])
        if key not in photos:
            close = difflib.get_close_matches(key, list(photos), n=1, cutoff=0.88)
            key = close[0] if close else None
        if key:
            found.append((p["ProductID"], p["ProductName"], photos[key]))
    return found


def search_shop(name):
    query = urllib.parse.quote(name)
    data = get_json(f"{SHOP}/search/suggest.json?q={query}&resources[type]=product&resources[limit]=3")
    for p in data["resource_results"]["results"]["products"]:
        ratio = difflib.SequenceMatcher(None, simple(name), simple(p["title"])).ratio()
        if ratio >= 0.8 and p.get("image"):
            return p["image"]
    return None


def download(url, target):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response, open(target, "wb") as out:
        out.write(response.read())


if __name__ == "__main__":
    os.makedirs(FOLDER, exist_ok=True)
    products = db.fetchAll("SELECT ProductID, ProductName FROM PRODUCT ORDER BY ProductID")

    try:
        photos = load_shop_photos()
        print(f"Shop list read: {len(photos)} products with photos.")
    except Exception as error:
        print("Could not read the shop's product list:", error)
        print("Using the few photo links saved inside this script instead.")
        photos = {simple(name): url for name, url in KNOWN.items()}

    found = match(products, photos)
    got = {pid for pid, _, _ in found}
    for p in products:
        if p["ProductID"] not in got:
            try:
                url = search_shop(p["ProductName"])
                if url:
                    found.append((p["ProductID"], p["ProductName"], url))
            except Exception:
                pass
    saved = 0
    for product_id, name, url in found:
        try:
            download(url, os.path.join(FOLDER, f"{product_id}.jpg"))
            print("saved", product_id, name)
            saved += 1
        except Exception as error:
            print("could not download", product_id, name, "-", error)
    missing = [p["ProductName"] for p in products if not os.path.exists(os.path.join(FOLDER, f"{p['ProductID']}.jpg"))]
    if missing:
        print("Still no photo for:", ", ".join(missing))
        print("Save a picture as assets/products/<ProductID>.jpg to fix these by hand.")
    print(f"Done: {saved} of {len(products)} products have a photo now.")
