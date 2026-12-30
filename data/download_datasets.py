# WHAT: download the open invoice / receipt datasets into data/raw/ (one place).
# WHY: real invoice images + labels for retraining and a real accuracy evaluation.
# FROM WHERE: public Hugging Face datasets (recorded as F62), plain HTTPS, no login.
# RUN: C:\Users\intel\anaconda3\python.exe D:\DataScience-Project\data\download_datasets.py
import json                    # write the download manifest
import sys                     # compact progress output
import time                    # elapsed time + progress throttling
from concurrent.futures import ThreadPoolExecutor, as_completed  # small-file downloads
from datetime import datetime  # manifest timestamp
from pathlib import Path       # folder / file paths

import requests                # HTTPS downloads with streaming + resume

RAW = Path(__file__).resolve().parent / "raw"          # single folder for all datasets
API = "https://huggingface.co/api/datasets"             # HF file listing API
BASE = "https://huggingface.co/datasets"                # HF file download base URL
CHUNK = 2 * 1024 * 1024                                 # 2 MB stream chunks

# name -> folder under data/raw/, plus which files to fetch
SOURCES = [
    {"name": "sparrow", "repo": "katanaml-org/invoices-donut-data-v1",
     "prefix": "data/", "exts": (".parquet",)},
    {"name": "mychen76_ocr_v1", "repo": "mychen76/invoices-and-receipts_ocr_v1",
     "prefix": "data/", "exts": (".parquet",)},
    {"name": "sroie", "repo": "jsdnrs/ICDAR2019-SROIE",
     "prefix": "data/", "exts": (".parquet",)},
    {"name": "indian_gst", "repo": "Divya52/indian-gst-invoices",
     "prefix": "", "exts": (".jsonl", ".jpg", ".png")},
]


def list_files(repo: str) -> list[tuple[str, int]]:
    """Return (path, size_bytes) for every file in the dataset repo.

    The HF tree API returns at most 1000 entries per page, so follow the
    'next' Link header until every page has been collected.
    """
    url = f"{API}/{repo}/tree/main"
    params = {"recursive": "true"}
    files: list[tuple[str, int]] = []
    while url:
        resp = requests.get(url, params=params, timeout=60)
        resp.raise_for_status()
        files.extend((item["path"], int(item.get("size") or 0))
                     for item in resp.json() if item.get("type") == "file")
        url = resp.links.get("next", {}).get("url")
        params = None   # next URL already carries the query string
    return files


def download_one(repo: str, rel_path: str, size: int, dest: Path) -> int:
    """Download one file with resume support; returns bytes written this run."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and size and dest.stat().st_size == size:
        return 0                                   # already complete
    pos = dest.stat().st_size if dest.exists() else 0
    headers = {"Range": f"bytes={pos}-"} if 0 < pos < size else {}
    url = f"{BASE}/{repo}/resolve/main/{rel_path}?download=true"
    with requests.get(url, headers=headers, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        mode = "ab" if (pos and resp.status_code == 206) else "wb"
        if mode == "wb":
            pos = 0
        written = 0
        with open(dest, mode) as fh:
            for chunk in resp.iter_content(chunk_size=CHUNK):
                if chunk:
                    fh.write(chunk)
                    written += len(chunk)
    return written


def fetch_source(source: dict) -> dict:
    """Download all matching files of one dataset; print progress."""
    name, repo = source["name"], source["repo"]
    folder = RAW / name
    files = [(p, s) for p, s in list_files(repo)
             if p.startswith(source["prefix"]) and p.lower().endswith(source["exts"])]
    total_mb = sum(s for _, s in files) / 1e6
    print(f"\n[{name}] {repo}: {len(files)} files, {total_mb:.1f} MB -> {folder}", flush=True)

    downloaded = 0
    if len(files) > 20:
        # Many small files (images): parallel download, progress every 100 files.
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = {pool.submit(download_one, repo, p, s, folder / p): p for p, s in files}
            for done, fut in enumerate(as_completed(futures), start=1):
                downloaded += fut.result()
                if done % 100 == 0 or done == len(files):
                    print(f"  {done}/{len(files)} files, "
                          f"{downloaded / 1e6:.1f} MB written", flush=True)
    else:
        # A few big files: sequential with progress per file.
        for idx, (path, size) in enumerate(files, start=1):
            t0 = time.time()
            written = download_one(repo, path, size, folder / path)
            downloaded += written
            mb = (size or written) / 1e6
            secs = max(time.time() - t0, 0.1)
            status = "cached" if written == 0 else f"{mb / secs:.1f} MB/s"
            print(f"  {idx}/{len(files)} {path.split('/')[-1]}  {mb:.1f} MB  {status}",
                  flush=True)
    return {"dataset": name, "repo": repo, "files": len(files),
            "bytes_written": downloaded, "folder": str(folder)}


def main() -> None:
    started = time.time()
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {"downloaded_at": datetime.now().isoformat(timespec="seconds"),
                "sources": []}
    for source in SOURCES:
        try:
            manifest["sources"].append(fetch_source(source))
        except Exception as exc:                   # keep going with the other datasets
            print(f"  FAILED {source['name']}: {exc}", flush=True)
            manifest["sources"].append({"dataset": source["name"], "error": str(exc)})
    (RAW / "download_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    total_written = sum(s.get("bytes_written", 0) for s in manifest["sources"]) / 1e6
    print(f"\nDONE in {time.time() - started:.1f}s | {total_written:.1f} MB downloaded")
    print("manifest:", RAW / "download_manifest.json", flush=True)


if __name__ == "__main__":
    main()
