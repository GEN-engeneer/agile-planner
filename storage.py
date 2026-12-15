"""Хранение данных планировщика в JSON-файле."""

import json
from pathlib import Path

from models import Planner

DEFAULT_FILE = Path("planner_data.json")


def load(path=DEFAULT_FILE):
    path = Path(path)
    if not path.exists():
        return Planner()
    with path.open(encoding="utf-8") as f:
        return Planner.from_dict(json.load(f))


def save(planner, path=DEFAULT_FILE):
    with Path(path).open("w", encoding="utf-8") as f:
        json.dump(planner.to_dict(), f, ensure_ascii=False, indent=2)
