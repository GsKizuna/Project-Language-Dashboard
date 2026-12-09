from __future__ import annotations

# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import os
import threading
from pathlib import Path
from typing import Callable

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer
from watchdog.observers.polling import PollingObserver

from scanner import ignored_dir_names, is_root_ignored


class ProjectEventHandler(FileSystemEventHandler):
    def __init__(
        self,
        root: Path,
        on_project_changed: Callable[[Path], None],
        debounce_seconds: float = 1.5,
    ) -> None:
        self.root = root
        self.on_project_changed = on_project_changed
        self.debounce_seconds = debounce_seconds
        self._timers: dict[str, threading.Timer] = {}
        self._lock = threading.Lock()

    def on_any_event(self, event: FileSystemEvent) -> None:
        if event.event_type in {"opened", "closed_no_write"}:
            return

        raw_path = getattr(event, "dest_path", None) or event.src_path

        try:
            path = Path(raw_path)
            rel = path.relative_to(self.root)
        except (ValueError, OSError):
            return

        if not rel.parts:
            return

        project_name = rel.parts[0]

        if is_root_ignored(project_name):
            return

        excluded_dirs = ignored_dir_names()
        parts = rel.parts[1:] if event.is_directory else rel.parts[1:-1]
        if any(part.casefold() in excluded_dirs for part in parts):
            return

        project_path = self.root / project_name
        self._debounce(str(project_path), project_path)

    def _debounce(self, key: str, project_path: Path) -> None:
        with self._lock:
            previous = self._timers.pop(key, None)
            if previous:
                previous.cancel()

            timer = threading.Timer(
                self.debounce_seconds,
                self._fire,
                args=(key, project_path),
            )
            timer.daemon = True
            self._timers[key] = timer
            timer.start()

    def _fire(self, key: str, project_path: Path) -> None:
        with self._lock:
            self._timers.pop(key, None)
        self.on_project_changed(project_path)


class RootWatcher:
    def __init__(self) -> None:
        self._observer = None

    @property
    def active(self) -> bool:
        return bool(self._observer and self._observer.is_alive())

    def start(self, root: Path, on_project_changed: Callable[[Path], None]) -> None:
        self.stop()

        mode = os.environ.get("WATCHER_MODE", "native").strip().lower()
        observer = PollingObserver(timeout=2.0) if mode == "polling" else Observer()

        handler = ProjectEventHandler(root, on_project_changed)
        observer.schedule(handler, str(root), recursive=True)
        observer.daemon = True
        observer.start()

        self._observer = observer

    def stop(self) -> None:
        if not self._observer:
            return

        self._observer.stop()
        self._observer.join(timeout=3)
        self._observer = None
