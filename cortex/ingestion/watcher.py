# cortex/ingestion/watcher.py

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
from typing import Callable, Optional
import logging

class KnowledgeWatcher(FileSystemEventHandler):
    """
    SRP: Only watches filesystem and triggers callbacks.
    Does NOT do ingestion or proactive analysis itself.
    Those are injected callbacks.
    
    DIP: Depends on callables (abstractions), not concrete
    pipeline or agent classes.
    """

    def __init__(self, supported_extensions: set,
                 on_file_created: Callable,
                 on_file_modified: Optional[Callable] = None):
        self.supported = supported_extensions
        self.on_created_callback = on_file_created
        self.on_modified_callback = on_file_modified or on_file_created
        self.logger = logging.getLogger("cortex.watcher")

    def on_created(self, event):
        if not event.is_directory:
            path = Path(event.src_path)
            if path.suffix.lower() in self.supported:
                self.logger.info(f"New file: {path.name}")
                self.on_created_callback(path)

    def on_modified(self, event):
        if not event.is_directory:
            path = Path(event.src_path)
            if path.suffix.lower() in self.supported:
                self.logger.info(f"Modified file: {path.name}")
                self.on_modified_callback(path)

    def start(self, watch_directory: str) -> Observer:
        observer = Observer()
        observer.schedule(self, watch_directory, recursive=True)
        observer.start()
        self.logger.info(f"Watching: {watch_directory}")
        return observer