"""Smoke-тесты: проверяют, что каркас проекта импортируется."""


def test_settings_importable() -> None:
    from config.settings import settings

    assert settings is not None
    assert settings.app_envgit