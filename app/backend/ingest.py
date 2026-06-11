#!/usr/bin/env python
"""Ingestion CLI (PRD §6): `python ingest.py batch` | `python ingest.py watch`."""
import argparse
import signal
import sys
import time
from pathlib import Path

from core import paths
from core.logging import get_logger, log_event
from services.ingestion import SUPPORTED_EXTENSIONS
from services.pipeline import process_file, run_batch

log = get_logger("ingest-cli")

DEBOUNCE_SECONDS = 2.0


def cmd_batch() -> None:
    counts = run_batch()
    print(f"batch done: {counts}")


def cmd_watch() -> None:
    from watchdog.events import FileSystemEventHandler
    from watchdog.observers import Observer

    paths.ensure_dirs()
    log_event(log, "watcher_catchup_pass")
    run_batch()  # catch up with files dropped while we were down

    pending: dict[Path, float] = {}

    class Handler(FileSystemEventHandler):
        def on_created(self, event):
            self._note(event)

        def on_modified(self, event):
            self._note(event)

        def _note(self, event):
            if event.is_directory:
                return
            p = Path(event.src_path)
            if p.name.startswith(".") or p.name == "registry.json":
                return
            if p.suffix.lower() not in SUPPORTED_EXTENSIONS:
                log_event(log, "unsupported_file_dropped", file=p.name, level=30)
                return
            pending[p] = time.time()

    observer = Observer()
    observer.schedule(Handler(), str(paths.RAW_DATA_DIR), recursive=True)
    observer.start()
    log_event(log, "watcher_started", dir=str(paths.RAW_DATA_DIR))

    stop = {"flag": False}

    def _sig(*_):
        stop["flag"] = True

    signal.signal(signal.SIGINT, _sig)
    signal.signal(signal.SIGTERM, _sig)

    try:
        while not stop["flag"]:
            now = time.time()
            ready = [p for p, t in pending.items() if now - t >= DEBOUNCE_SECONDS]
            for p in ready:
                del pending[p]
                if not p.exists():
                    continue
                try:
                    slug = p.relative_to(paths.RAW_DATA_DIR).parts[0]
                except (ValueError, IndexError):
                    continue
                from services.folder_registry import ensure_folder
                ensure_folder(slug)
                process_file(p, slug)
            time.sleep(0.5)
    finally:
        observer.stop()
        observer.join()
        log_event(log, "watcher_stopped")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MeetingMind ingestion")
    parser.add_argument("command", choices=["batch", "watch"])
    args = parser.parse_args()
    {"batch": cmd_batch, "watch": cmd_watch}[args.command]()
