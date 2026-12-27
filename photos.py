import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import db

FOLDER=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "products")
_HEADERS={"User-Agent": "Mozilla/5.0 (Rosh student project)"}


def _get(url, timeout=10):
    request=urllib.request.Request(url, headers=_HEADERS)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def _smaller(url):
    if "cdn/shop" in url and "width=" not in url:
        url+=("&" if "?" in url else "?")+"width=600"
    return url


def _findUrl(product):
    if product.get("ImageURL"):
        return product["ImageURL"]
    page=(product.get("ProductURL") or "").split("?")[0].rstrip("/")
    if not page:
        return None
    try:                                                  
        data=json.loads(_get(page+".json").decode("utf-8"))
        images=data.get("product", {}).get("images", [])
        if images:
            return images[0]["src"]
    except Exception:
        pass
    try:                                                 
        html=_get(page).decode("utf-8", "ignore")
        found=re.search(r'property=["\']og:image["\']\s+content=["\']([^"\']+)', html)
        if found:
            url=found.group(1)
            return "https:"+url if url.startswith("//") else url
    except Exception:
        pass
    return None


def _fetchOne(product, force):
    target=os.path.join(FOLDER, f"{product['ProductID']}.jpg")
    if os.path.exists(target) and not force:
        return product["ProductID"], "have"
    url=_findUrl(product)
    if not url:
        return product["ProductID"], "no url"
    try:
        data=_get(_smaller(url), timeout=15)
        if len(data) < 500:
            return product["ProductID"], "empty"
        with open(target, "wb") as out:
            out.write(data)
        return product["ProductID"], "saved"
    except Exception as error:
        return product["ProductID"], f"failed ({error})"


def ensurePhotos(force=False, verbose=False):
    try:
        products=db.fetchAll("SELECT ProductID, ProductName, ImageURL, ProductURL FROM PRODUCT")
    except Exception:
        return 0                                           
    os.makedirs(FOLDER, exist_ok=True)
    todo=[p for p in products if force or not os.path.exists(os.path.join(FOLDER, f"{p['ProductID']}.jpg"))]
    if not todo:
        return 0
    saved=0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for productId, result in pool.map(lambda p: _fetchOne(p, force), todo):
            if verbose:
                print(f"  product {productId}: {result}")
            saved+=(result == "saved")
    return saved
