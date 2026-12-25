#!/usr/bin/env python3
"""
generate-icons.py - Genera iconos con fondo transparente via Kie AI + rembg

Uso:
  python3 scripts/generate-icons.py <output_dir> <icons_json>
  python3 scripts/generate-icons.py <output_dir> <icons_json> --no-rembg
  python3 scripts/generate-icons.py <output_dir> <icons_json> --keep-originals
  python3 scripts/generate-icons.py <output_dir> <icons_json> --concurrency 6

El JSON de entrada es un array de objetos con: id, filename, bg_color, prompt

Requiere: pip install rembg Pillow requests
"""

import os
import sys
import json
import time
import shutil
import requests
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# Kie AI Configuration
API_KEY = os.environ.get("KIE_AI_API_KEY", "")
BASE_URL = "https://api.kie.ai/api/v1/jobs"
MODEL = "nano-banana-pro"

# Polling
MAX_POLL = 80
POLL_INTERVAL = 3

# Parallelism
DEFAULT_CONCURRENCY = 4
MAX_CONCURRENCY = 10

# Google Drive sync
GDRIVE_ICONS = Path("/Users/santiagomunoz/Library/CloudStorage/GoogleDrive-contacto@innovandohorizontes.com/Mi unidad/ICONS")

_print_lock = threading.Lock()


def safe_print(msg):
    with _print_lock:
        print(msg, flush=True)


def create_task(prompt, aspect_ratio="1:1"):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": MODEL,
        "input": {
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "resolution": "2K",
            "output_format": "png"
        }
    }
    resp = requests.post(f"{BASE_URL}/createTask", headers=headers, json=payload, timeout=30)
    if resp.status_code != 200:
        raise Exception(f"Create task error: {resp.status_code} - {resp.text}")
    result = resp.json()
    if result.get("code") != 200:
        raise Exception(f"API error: {result.get('msg')}")
    task_id = result.get("data", {}).get("taskId")
    if not task_id:
        raise Exception(f"No taskId: {result}")
    return task_id


def poll_result(task_id):
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    for _ in range(MAX_POLL):
        resp = requests.get(f"{BASE_URL}/recordInfo?taskId={task_id}", headers=headers, timeout=30)
        if resp.status_code != 200:
            raise Exception(f"Poll error: {resp.status_code}")
        data = resp.json().get("data", {})
        state = data.get("state")
        if state == "success":
            result_json_str = data.get("resultJson", "{}")
            try:
                result_json = json.loads(result_json_str) if isinstance(result_json_str, str) else result_json_str
            except json.JSONDecodeError:
                result_json = {}
            urls = result_json.get("resultUrls", [])
            if urls:
                return urls[0]
            url = result_json.get("image_url") or result_json.get("url")
            if url:
                return url
            if "resultUrls" in data:
                return data["resultUrls"][0]
            raise Exception(f"Success but no URL: {data}")
        elif state == "fail":
            raise Exception(f"Task failed: {data.get('failMsg', 'unknown')}")
        time.sleep(POLL_INTERVAL)
    raise Exception(f"Timeout after {MAX_POLL * POLL_INTERVAL}s")


def download_image(url, filepath):
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    filepath.write_bytes(resp.content)
    return len(resp.content)


def remove_background(input_path, output_path):
    """Remueve fondo usando rembg y guarda como PNG transparente"""
    from rembg import remove
    from PIL import Image
    import io

    with open(input_path, "rb") as f:
        input_data = f.read()

    output_data = remove(input_data)

    img = Image.open(io.BytesIO(output_data)).convert("RGBA")
    img.save(output_path, "PNG")
    return os.path.getsize(output_path)


def generate_single(icon, output_dir, use_rembg=True, keep_originals=False):
    idx = icon["id"]
    filename = icon["filename"]
    prompt = icon["prompt"]
    total = icon.get("_total", "?")

    original_path = output_dir / f"{Path(filename).stem}-original.png"
    final_path = output_dir / filename

    safe_print(f"  [{idx}/{total}] Generating: {filename}...")

    try:
        # Step 1: Generate via Kie AI
        task_id = create_task(prompt, "1:1")
        safe_print(f"  [{idx}/{total}] Task: {task_id[:12]}... polling...")
        url = poll_result(task_id)

        # Step 2: Download
        if use_rembg:
            download_image(url, original_path)
            orig_size = os.path.getsize(original_path)

            # Step 3: Remove background
            safe_print(f"  [{idx}/{total}] Removing background...")
            final_size = remove_background(original_path, final_path)

            if not keep_originals:
                original_path.unlink(missing_ok=True)

            safe_print(f"  [{idx}/{total}] Done: {filename} ({orig_size // 1024}KB -> {final_size // 1024}KB transparent)")
        else:
            size = download_image(url, final_path)
            safe_print(f"  [{idx}/{total}] Done: {filename} ({size // 1024}KB, with background)")

        return {"id": idx, "filename": filename, "status": "success", "url": url}

    except Exception as e:
        safe_print(f"  [{idx}/{total}] FAILED: {filename}: {e}")
        return {"id": idx, "filename": filename, "status": "error", "error": str(e)}


def main():
    if not API_KEY:
        sys.exit("ERROR: falta la variable de entorno KIE_AI_API_KEY")

    if len(sys.argv) < 3:
        print("Uso: python3 scripts/generate-icons.py <output_dir> <icons_json>")
        print("  icons_json: path a archivo JSON con array de iconos")
        print("  --no-rembg: no quitar fondo")
        print("  --keep-originals: guardar version con fondo tambien")
        print("  --concurrency N: tareas simultaneas (default 4)")
        sys.exit(1)

    output_dir = Path(sys.argv[1])
    icons_json_path = Path(sys.argv[2])

    use_rembg = "--no-rembg" not in sys.argv
    keep_originals = "--keep-originals" in sys.argv

    concurrency = DEFAULT_CONCURRENCY
    if "--concurrency" in sys.argv:
        idx = sys.argv.index("--concurrency")
        if idx + 1 < len(sys.argv):
            concurrency = min(int(sys.argv[idx + 1]), MAX_CONCURRENCY)

    # Load icons config
    with open(icons_json_path, "r") as f:
        icons = json.loads(f.read())

    output_dir.mkdir(parents=True, exist_ok=True)

    total = len(icons)
    for icon in icons:
        icon["_total"] = total

    print(f"\n  Generating {total} icons...")
    print(f"  Output: {output_dir}")
    print(f"  Background removal: {'ON (rembg)' if use_rembg else 'OFF'}")
    print(f"  Keep originals: {'YES' if keep_originals else 'NO'}")
    print(f"  Concurrency: {concurrency}")
    print(f"  API Key: ...{API_KEY[-8:]}\n")

    # Pre-download rembg model if needed
    if use_rembg:
        print("  Loading rembg model (first time may take a minute)...")
        from rembg import new_session
        session = new_session("u2net")
        print("  rembg model ready.\n")

    results = []
    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = {
            executor.submit(generate_single, icon, output_dir, use_rembg, keep_originals): icon
            for icon in icons
        }
        for future in as_completed(futures):
            results.append(future.result())

    results.sort(key=lambda x: x["id"])

    success_count = sum(1 for r in results if r["status"] == "success")
    fail_count = total - success_count

    print(f"\n  Results: {success_count}/{total} success")

    # Sync to Google Drive
    subfolder_name = output_dir.name if output_dir.name != "icons" else output_dir.parent.name
    gdrive_dir = GDRIVE_ICONS / subfolder_name
    if success_count > 0 and GDRIVE_ICONS.parent.exists():
        gdrive_dir.mkdir(parents=True, exist_ok=True)
        synced = 0
        for r in results:
            if r["status"] == "success":
                src = output_dir / r["filename"]
                if src.exists():
                    shutil.copy2(src, gdrive_dir / r["filename"])
                    synced += 1
        print(f"  Synced {synced} files to Google Drive: {gdrive_dir}")

    # Save manifest
    manifest = {
        "type": "icons-transparent",
        "generated_at": time.strftime("%Y-%m-%d %H:%M"),
        "background_removed": use_rembg,
        "total": total,
        "success": success_count,
        "failed": fail_count,
        "images": results
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))

    if fail_count > 0:
        print(f"\n  Failed:")
        for r in results:
            if r["status"] != "success":
                print(f"    - {r['filename']}: {r.get('error')}")

    print(f"\n  Done!")


if __name__ == "__main__":
    main()
