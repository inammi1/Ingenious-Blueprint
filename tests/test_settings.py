from pathlib import Path

from blueprint_core.settings import Settings, find_project_root, find_tesseract_executable


def test_find_tesseract_executable_prefers_explicit_environment_override(monkeypatch):
    monkeypatch.setenv("TESSERACT_CMD", "C:/custom/tesseract.exe")
    monkeypatch.delenv("PATH", raising=False)

    assert find_tesseract_executable() == "C:/custom/tesseract.exe"


def test_settings_uses_windows_default_when_present(monkeypatch):
    monkeypatch.delenv("TESSERACT_CMD", raising=False)
    monkeypatch.setattr("blueprint_core.settings.shutil.which", lambda _: None)

    settings = Settings()

    assert settings.tesseract_cmd == "C:/Program Files/Tesseract-OCR/tesseract.exe"


def test_settings_resolves_project_root_without_hardcoded_absolute_paths(monkeypatch):
    fake_root = Path("C:/repo")
    monkeypatch.setenv("PROJECT_ROOT", str(fake_root))

    assert find_project_root() == fake_root
    assert Settings().project_root == fake_root
