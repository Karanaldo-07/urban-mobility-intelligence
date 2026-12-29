import hashlib
import logging
from pathlib import Path

import requests

CACHE = Path(__file__).resolve().parent / ".cache"
PINS = {
    "bmrcl.zip": [
        "https://raw.githubusercontent.com/Vonter/bmrcl-gtfs/b5c5a690bb2a3c9a7eb836119660cfee63e16e13/gtfs/bmrcl.zip",
        "e7479dd5d98d6496884a30622dc18ef5eb136b30c3d93f805b17dcd61208145e",
    ],
    "stationpair-hourly.parquet": [
        "https://raw.githubusercontent.com/Vonter/bmrcl-ridership-hourly/6c44579b5ff3428a88bddc44baf84e436a940612/data/stationpair-hourly.parquet",
        "85bc2c8efc1b030580937d58476bde35fea387583df39ff299ab2604fd754959",
    ],
}


def acquire(name):
    CACHE.mkdir(exist_ok=True)
    url, expected = PINS[name]
    target = CACHE / name
    if not target.exists():
        logging.info("Fetching %s", name)
        r = requests.get(url, timeout=90)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest() != expected:
            raise ValueError("download changed")
        target.write_bytes(r.content)
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
        raise ValueError("corrupt source file")
    return target
