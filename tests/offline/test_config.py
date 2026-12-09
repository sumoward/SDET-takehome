import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from config.config import Config
from tests.conftest import browser_type_launch_args, pytest_configure


@pytest.fixture
def config_root(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "config.config.__file__", str(tmp_path / "config" / "config.py")
    )
    (tmp_path / "config").mkdir()
    source = Path(__file__).resolve().parents[2] / "config" / "environments.yml"
    (tmp_path / "config" / source.name).write_text(
        source.read_text(encoding="utf-8"), encoding="utf-8"
    )
    monkeypatch.delenv("FIDES_USERNAME", raising=False)
    monkeypatch.delenv("FIDES_PASSWORD", raising=False)
    return tmp_path


@pytest.mark.parametrize("name", ["local", "dev", "prod"])
def test_profiles_do_not_supply_credentials(config_root, name):
    config = Config(name)

    assert config.fides_username == config.fides_password == ""
    assert config.base_url.startswith(("http://", "https://"))
    assert config.navigation_timeout > 0


def test_credentials_are_local_and_environment_takes_precedence(
    config_root, monkeypatch
):
    (config_root / ".env").write_text(
        "FIDES_USERNAME=local-placeholder\nFIDES_PASSWORD=local-placeholder\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("FIDES_USERNAME", "environment-placeholder")

    config = Config("local")

    assert config.fides_username == "environment-placeholder"
    assert config.fides_password == "local-placeholder"
    assert "local-placeholder" not in repr(config)
    monkeypatch.setenv("FIDES_PASSWORD", "")
    assert Config("local").fides_password == ""


@pytest.mark.parametrize("name", ["global", "unknown"])
def test_non_profiles_are_rejected(config_root, name):
    with pytest.raises(ValueError, match="Available environments:"):
        Config(name)


def test_prod_live_run_is_rejected(monkeypatch, pytestconfig):
    monkeypatch.setenv("PYTEST_ENV", "prod")
    monkeypatch.setattr(pytestconfig.option, "run_live", True)
    monkeypatch.setattr(pytestconfig.option, "env", None)

    with pytest.raises(pytest.UsageError, match="prod is not supported"):
        pytest_configure(pytestconfig)


def test_missing_credentials_are_reported_even_without_browser_binaries(tmp_path):
    root = Path(__file__).resolve().parents[2]
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--run-live",
            "--env=local",
            "-q",
            "tests/testsunit/test_dashboard_login.py",
        ],
        cwd=root,
        env={
            **os.environ,
            "FIDES_USERNAME": "",
            "FIDES_PASSWORD": "",
            "PLAYWRIGHT_BROWSERS_PATH": str(tmp_path),
            "PYTEST_ADDOPTS": "",
        },
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 1, result.stdout + result.stderr
    assert (
        result.stdout.splitlines().count(
            "Set FIDES_USERNAME and FIDES_PASSWORD to run authenticated dashboard tests."
        )
        == 3
    )
    assert "BrowserType.launch" not in result.stdout


@pytest.mark.parametrize(
    ("args", "env_opts", "ini_opts", "slowmo", "expected"),
    [
        ((), "", [], 0, 300),
        (("--slowmo=0",), "", [], 0, 0),
        (("--slowmo", "0"), "", [], 0, 0),
        (("--slowmo=40",), "", [], 40, 40),
        ((), "--slowmo=0", [], 0, 0),
        ((), "", ["--slowmo=0"], 0, 0),
    ],
)
def test_dev_slowmo_respects_overrides(
    monkeypatch, args, env_opts, ini_opts, slowmo, expected
):
    monkeypatch.setenv("PYTEST_ADDOPTS", env_opts)
    config = SimpleNamespace(
        invocation_params=SimpleNamespace(args=args),
        getini=lambda name: ini_opts,
        getoption=lambda name: slowmo,
    )
    plugin_args = {"slow_mo": slowmo} if slowmo else {}

    launch_args = browser_type_launch_args.__wrapped__(
        plugin_args, Config("dev"), config
    )

    assert launch_args["slow_mo"] == expected
