"""Store registry — discovers @store-decorated classes in stores/ directory."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

from mangoflow.core.stores.decorator import StoreMeta


class StoreRegistry:
    """Registry of all discovered stores."""

    def __init__(self):
        self._stores: dict[str, tuple[type, StoreMeta]] = {}
        self._scanned = False

    def scan(self, stores_dir: Path) -> None:
        """Scan the stores/ directory for @store-decorated classes."""
        if not stores_dir.is_dir():
            return

        for py_file in sorted(stores_dir.rglob("*.py")):
            if py_file.name.startswith("_"):
                continue
            self._load_module(py_file)

        self._scanned = True

    def register(self, cls: type) -> None:
        """Manually register a store class."""
        meta = getattr(cls, "_store_meta", None)
        if meta:
            self._stores[meta.name] = (cls, meta)

    def get(self, name: str) -> tuple[type, StoreMeta] | None:
        return self._stores.get(name)

    def get_meta(self, name: str) -> StoreMeta | None:
        entry = self._stores.get(name)
        return entry[1] if entry else None

    def all(self) -> dict[str, StoreMeta]:
        return {name: meta for name, (_, meta) in self._stores.items()}

    def clear(self) -> None:
        self._stores.clear()
        self._scanned = False

    def _load_module(self, file_path: Path) -> None:
        module_name = f"stores.{file_path.stem}"
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        if spec is None or spec.loader is None:
            return

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module

        try:
            spec.loader.exec_module(module)
        except Exception:
            return

        for attr_name in dir(module):
            obj = getattr(module, attr_name)
            if isinstance(obj, type) and getattr(obj, "_is_store", False):
                meta = obj._store_meta
                self._stores[meta.name] = (obj, meta)


_registry = StoreRegistry()


def get_store_registry() -> StoreRegistry:
    return _registry


def ensure_stores_scanned() -> None:
    if _registry._scanned:
        return
    from django.conf import settings

    project_dir = Path(getattr(settings, "MANGOFLOW_PROJECT_DIR", "."))
    _registry.scan(project_dir / "stores")
