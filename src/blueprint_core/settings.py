import os
import shutil
from dataclasses import dataclass
from pathlib import Path


def find_project_root() -> Path:
    override = os.getenv("PROJECT_ROOT")
    if override:
        return Path(override).expanduser().resolve()

    return Path(__file__).resolve().parents[2]


def find_tesseract_executable() -> str:
    env_override = os.getenv("TESSERACT_CMD")
    if env_override:
        return env_override

    candidate = shutil.which("tesseract")
    if candidate:
        return candidate

    return "C:/Program Files/Tesseract-OCR/tesseract.exe"


@dataclass(frozen=True)
class Settings:
    tesseract_cmd: str = ""
    project_root: Path | None = None

    def __post_init__(self) -> None:
        resolved_root = self.project_root or find_project_root()
        object.__setattr__(self, "project_root", resolved_root)
        object.__setattr__(self, "tesseract_cmd", self.tesseract_cmd or find_tesseract_executable())
