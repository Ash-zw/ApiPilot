from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]


def project_path(*parts: str) -> Path:
    return BASE_DIR.joinpath(*parts)

