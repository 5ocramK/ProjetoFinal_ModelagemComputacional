"""
Script reprodutível para coleta automática de imagens de plumas (chaminés industriais,
vapor e torres de resfriamento) via API oficial do Wikimedia Commons.

Salva:
- Imagens em: data/raw/plumas/
- Metadados completos (fonte, licença, data/hora, câmera e GPS) em: data/metadata_plumas_wikimedia.csv
"""

import csv
import os
import re
import time
import urllib.parse
import urllib.request
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_IMG_DIR = BASE_DIR / "data" / "raw" / "plumas"
OUT_CSV_PATH = BASE_DIR / "data" / "metadata_plumas_wikimedia.csv"

TARGET_COUNT = 40
CATEGORIES = [
    "Category:Smoking factory chimneys",
    "Category:Steam clouds from smokestacks",
    "Category:Steam clouds from cooling towers",
    "Category:Air pollution from factories",
]

SEARCH_QUERIES = [
    "smoke plume power plant chimney",
    "cooling tower steam plume",
]

HEADERS = {
    "User-Agent": "UnifespModelagemCompPlumeProject/1.0 (https://github.com/5ocramK/ProjetoFinal_ModelagemComputacional; educational research)"
}


def strip_html(text: str) -> str:
    if not text:
        return ""
    clean = re.sub(r"<[^>]+>", "", str(text))
    return " ".join(clean.split()).strip()


def api_get(params: dict) -> dict:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_category_files(category: str, limit: int = 40) -> list[dict]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "categorymembers",
        "gcmtitle": category,
        "gcmtype": "file",
        "gcmlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata|commonmetadata",
        "iiurlwidth": "1280",
    }
    data = api_get(params)
    pages = data.get("query", {}).get("pages", {})
    items = []
    for _, page in pages.items():
        if "imageinfo" not in page or not page["imageinfo"]:
            continue
        info = page["imageinfo"][0]
        if info.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if info.get("width", 0) < 600 or info.get("height", 0) < 400:
            continue
        items.append((page.get("title", ""), info))
    return items


def fetch_search_files(query: str, limit: int = 30) -> list[dict]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata|commonmetadata",
        "iiurlwidth": "1280",
    }
    data = api_get(params)
    pages = data.get("query", {}).get("pages", {})
    items = []
    for _, page in pages.items():
        if "imageinfo" not in page or not page["imageinfo"]:
            continue
        info = page["imageinfo"][0]
        if info.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if info.get("width", 0) < 600 or info.get("height", 0) < 400:
            continue
        items.append((page.get("title", ""), info))
    return items


def extract_exif_camera(commonmeta: list) -> str:
    if not commonmeta:
        return ""
    meta_map = {m.get("name"): m.get("value") for m in commonmeta if isinstance(m, dict)}
    make = str(meta_map.get("Make", "")).strip()
    model = str(meta_map.get("Model", "")).strip()
    if make and model and make.lower() not in model.lower():
        return f"{make} {model}"
    return model or make


def download_file(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size >= 15_000:
        return True
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            content = resp.read()
        if len(content) < 15_000:  # ignora arquivos corrompidos ou pequenos demais
            return False
        dest.write_bytes(content)
        return True
    except Exception as e:
        print(f"  [Aviso] Falha ao baixar {url}: {e}")
        return False


def main():
    OUT_IMG_DIR.mkdir(parents=True, exist_ok=True)
    seen_titles = set()
    records = []
    counter = 1

    print(f"Iniciando coleta de até {TARGET_COUNT} imagens de plumas via Wikimedia Commons API...")

    sources = [("cat", c) for c in CATEGORIES] + [("search", q) for q in SEARCH_QUERIES]

    for kind, source_name in sources:
        if len(records) >= TARGET_COUNT:
            break
        print(f"\nConsultando ({kind}) {source_name}...")
        try:
            items = fetch_category_files(source_name, limit=50) if kind == "cat" else fetch_search_files(source_name, limit=30)
        except Exception as e:
            print(f"  [Erro] Não foi possível consultar {source_name}: {e}")
            continue
        cat = source_name

        print(f"  Encontrados {len(items)} candidatos JPEG/PNG válidos.")
        for title, info in items:
            if len(records) >= TARGET_COUNT:
                break
            if title in seen_titles:
                continue
            seen_titles.add(title)

            ext = info.get("extmetadata", {})
            date_orig = strip_html(ext.get("DateTimeOriginal", {}).get("value", ""))
            # Evitar fotos históricas muito antigas (ex: século XIX / início XX em P&B)
            year_match = re.search(r"\b(18\d\d|19[0-8]\d)\b", date_orig)
            if year_match:
                continue

            download_url = info.get("thumburl") or info.get("url")
            if not download_url:
                continue

            suffix = ".png" if info.get("mime") == "image/png" else ".jpg"
            filename = f"pluma_{counter:03d}{suffix}"
            dest_path = OUT_IMG_DIR / filename

            if download_file(download_url, dest_path):
                lat = strip_html(ext.get("GPSLatitude", {}).get("value", ""))
                lon = strip_html(ext.get("GPSLongitude", {}).get("value", ""))
                license_name = strip_html(ext.get("LicenseShortName", {}).get("value", ""))
                artist = strip_html(ext.get("Artist", {}).get("value", ""))
                camera = extract_exif_camera(info.get("commonmetadata", []))
                page_url = info.get("descriptionurl", "")

                records.append({
                    "image_id": f"pluma_{counter:03d}",
                    "filename": filename,
                    "relative_path": f"data/raw/plumas/{filename}",
                    "source": "Wikimedia Commons",
                    "category": cat,
                    "wikimedia_title": title,
                    "page_url": page_url,
                    "license": license_name,
                    "author": artist,
                    "capture_datetime": date_orig,
                    "latitude": lat,
                    "longitude": lon,
                    "camera_model": camera,
                    "original_resolution": f"{info.get('width', '')}x{info.get('height', '')}",
                    "downloaded_resolution": f"{info.get('thumbwidth', info.get('width', ''))}x{info.get('thumbheight', info.get('height', ''))}",
                    "file_size_kb": round(dest_path.stat().st_size / 1024, 1),
                })
                print(f"  [{counter:02d}/{TARGET_COUNT}] Baixado: {filename} ({title})")
                counter += 1
                time.sleep(0.25)

    fieldnames = [
        "image_id", "filename", "relative_path", "source", "category",
        "wikimedia_title", "page_url", "license", "author",
        "capture_datetime", "latitude", "longitude", "camera_model",
        "original_resolution", "downloaded_resolution", "file_size_kb"
    ]
    with open(OUT_CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"\nConcluído! {len(records)} imagens salvas em {OUT_IMG_DIR}")
    print(f"Metadados documentados em {OUT_CSV_PATH}")


if __name__ == "__main__":
    main()
