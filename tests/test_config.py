import pytest
from deskos.config.settings import load_settings

def test_default_config_generated(tmp_path):
    p = tmp_path / "config.toml"; s = load_settings(p)
    assert p.exists() and s.default_mode == "LAUNCHER" and s.sensitivity == .12

def test_custom_settings(tmp_path):
    p = tmp_path / "config.toml"; p.write_text('[general]\ndefault_mode="MEDIA"\n[gestures]\nquick_double_gap=0.2\n[mode_actions.LAUNCHER]\n"1"="app:notes"\n')
    s = load_settings(p)
    assert s.default_mode == "MEDIA" and s.mode_actions["LAUNCHER"]["1"] == "app:notes"

def test_invalid_mode_rejected(tmp_path):
    p = tmp_path / "config.toml"; p.write_text('[general]\ndefault_mode="OTHER"')
    with pytest.raises(ValueError): load_settings(p)
