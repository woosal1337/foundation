import pytest
from pydantic import ValidationError

from {package}.core.settings import Settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("DEV_SHORTCUTS", raising=False)


def test_missing_environment_means_production() -> None:
    settings = Settings()
    assert settings.app_env == "production"
    assert not settings.shortcuts


def test_development_turns_shortcuts_on(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "development")
    assert Settings().shortcuts


def test_development_can_turn_shortcuts_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DEV_SHORTCUTS", "false")
    assert not Settings().shortcuts


@pytest.mark.parametrize("value", ["true", "false"])
def test_production_refuses_a_shortcut_setting(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DEV_SHORTCUTS", value)
    with pytest.raises(ValidationError, match="DEV_SHORTCUTS"):
        Settings()


@pytest.mark.parametrize("value", ["", "0", "1", "yes", "True"])
def test_only_true_or_false_is_a_shortcut_setting(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DEV_SHORTCUTS", value)
    with pytest.raises(ValidationError):
        Settings()


def test_lowercase_names_are_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("app_env", "development")
    monkeypatch.setenv("dev_shortcuts", "true")
    settings = Settings()
    assert settings.app_env == "production"
    assert not settings.shortcuts


@pytest.mark.parametrize("value", ["prod", "staging", "Development"])
def test_unknown_environment_is_refused(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("APP_ENV", value)
    with pytest.raises(ValidationError):
        Settings()
