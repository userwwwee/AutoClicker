import json

import pytest

from autoclicker.models import Profile, Settings
from autoclicker.storage import load_settings, save_settings


def test_defaults_and_round_trip(tmp_path):
    settings = Settings()
    settings.validate()
    assert settings.profiles[0].interval == 100
    assert settings.profiles[0].count == 0
    path = tmp_path / "nested" / "settings.json"
    save_settings(path, settings)
    assert load_settings(path) == settings
    assert "默认方案" in path.read_text(encoding="utf-8")


def test_export_import_and_invalid_json(tmp_path):
    settings = Settings(profiles=[Profile(name="方案二", mode="fixed", x=-1200, y=42)])
    path = tmp_path / "export.json"
    save_settings(path, settings)
    assert load_settings(path) == settings
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(ValueError, match="JSON"):
        load_settings(path)
    path.write_text(json.dumps({"profiles": []}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_settings(path)


@pytest.mark.parametrize("field,value", [
    ("interval", 0), ("interval", True), ("count", -1), ("x", 100001),
    ("y", "3"), ("button", "invalid"), ("mode", "invalid"), ("name", " "),
])
def test_profile_validation(field, value):
    profile = Profile()
    setattr(profile, field, value)
    with pytest.raises(ValueError):
        profile.validate()


def test_remove_keeps_one_and_updates_active():
    settings = Settings()
    with pytest.raises(ValueError, match="至少"):
        settings.remove(settings.active_id)
    second = Profile(name="第二组")
    settings.profiles.append(second)
    settings.remove(settings.active_id)
    assert settings.active_id == second.id
    settings.validate()


def test_duplicate_keys_rejected():
    settings = Settings(start_key="F6", stop_key="F6")
    with pytest.raises(ValueError):
        settings.validate()
