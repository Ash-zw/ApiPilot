from pathlib import Path
from typing import Any

import yaml

from common.path_util import project_path


def read_yaml(file_path: str | Path) -> Any:
    path = Path(file_path)
    if not path.is_absolute():
        path = project_path(str(path))

    if not path.exists():
        raise FileNotFoundError(f"YAML file not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}

