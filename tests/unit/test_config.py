"""Tests for configuration module."""

import os
import tempfile
from pathlib import Path

import pytest

from nagioscli.core.config import NagiosConfig, _read_env_file, load_config
from nagioscli.core.exceptions import ConfigurationError


class TestLoadConfig:
    """Tests for load_config function."""

    def test_load_valid_config(self) -> None:
        """Test loading a valid configuration file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("""
[nagios]
url = http://nagios.example.com/nagios
username = testuser
password = testpass

[settings]
timeout = 60
verify_ssl = true
""")
            f.flush()

            try:
                config = load_config(f.name)

                assert config.url == "http://nagios.example.com/nagios"
                assert config.username == "testuser"
                assert config.password == "testpass"
                assert config.timeout == 60
                assert config.verify_ssl is True
            finally:
                os.unlink(f.name)

    def test_missing_url(self) -> None:
        """Test that missing URL raises error."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("""
[nagios]
username = testuser
password = testpass
""")
            f.flush()

            try:
                with pytest.raises(ConfigurationError) as exc_info:
                    load_config(f.name)

                assert "url" in str(exc_info.value).lower()
            finally:
                os.unlink(f.name)

    def test_missing_username(self) -> None:
        """Test that missing username raises error."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("""
[nagios]
url = http://nagios.example.com/nagios
password = testpass
""")
            f.flush()

            try:
                with pytest.raises(ConfigurationError) as exc_info:
                    load_config(f.name)

                assert "username" in str(exc_info.value).lower()
            finally:
                os.unlink(f.name)

    def test_missing_nagios_section(self) -> None:
        """Test that missing [nagios] section raises error."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("""
[settings]
timeout = 60
""")
            f.flush()

            try:
                with pytest.raises(ConfigurationError) as exc_info:
                    load_config(f.name)

                assert "nagios" in str(exc_info.value).lower()
            finally:
                os.unlink(f.name)

    def test_file_not_found(self) -> None:
        """Test that missing file raises error."""
        with pytest.raises(ConfigurationError) as exc_info:
            load_config("/nonexistent/path/config.ini")

        assert "not found" in str(exc_info.value).lower()

    def test_pass_path_auth(self) -> None:
        """Test configuration with pass_path authentication."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("""
[nagios]
url = http://nagios.example.com/nagios
username = testuser

[auth]
method = pass_path
pass_path = nagios/testuser
""")
            f.flush()

            try:
                config = load_config(f.name)

                assert config.password is None
                assert config.pass_path == "nagios/testuser"
            finally:
                os.unlink(f.name)


class TestNagiosConfig:
    """Tests for NagiosConfig dataclass."""

    def test_start_time_format_with_percent_loads(self) -> None:
        # Regression: ConfigParser's default %(name)s interpolation rejected
        # raw strftime patterns. Loading must not raise InterpolationSyntaxError.
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ini", delete=False) as f:
            f.write("""
[nagios]
url = http://nagios.example.com/nagios
username = u
password = p

[settings]
start_time_format = %d-%m-%Y %H:%M:%S
""")
            f.flush()
            try:
                config = load_config(f.name)
                assert config.start_time_format == "%d-%m-%Y %H:%M:%S"
            finally:
                os.unlink(f.name)

    def test_default_values(self) -> None:
        """Test default values are set correctly."""
        config = NagiosConfig(
            url="http://nagios.example.com",
            username="testuser",
        )

        assert config.password is None
        assert config.pass_path is None
        assert config.timeout == 30
        assert config.verify_ssl is False


def _write_env_var_ini(directory: Path, auth_extra: str = "") -> Path:
    """Write a method = env_var nagioscli.ini in ``directory``."""
    ini = directory / "nagioscli.ini"
    ini.write_text(
        "[nagios]\nurl = http://nagios.example.com/nagios\nusername = u\n"
        f"[auth]\nmethod = env_var\n{auth_extra}"
    )
    return ini


class TestReadEnvFile:
    """Tests for the .env parser (ken #1275)."""

    def test_format(self, tmp_path: Path) -> None:
        env = tmp_path / ".env"
        env.write_text(
            "﻿# comment\n\nnoequals\nA=1\nexport B = two \n  C=3  \r\n"
            "D=\"dq # kept\"\nS='sq'\nQ=b=c\nM=\"mismatch'\nE=\n"
        )
        assert _read_env_file(env) == {
            "A": "1",
            "B": "two",
            "C": "3",
            "D": "dq # kept",
            "S": "sq",
            "Q": "b=c",
            "M": "\"mismatch'",
            "E": "",
        }

    def test_missing_or_unreadable_is_empty(self, tmp_path: Path) -> None:
        (tmp_path / "dir.env").mkdir()
        (tmp_path / "bin.env").write_bytes(b"A=\xff\xfe\n")
        assert _read_env_file(tmp_path / "missing.env") == {}
        assert _read_env_file(tmp_path / "dir.env") == {}
        assert _read_env_file(tmp_path / "bin.env") == {}


class TestEnvVarPassword:
    """[auth] method = env_var with env_file (ken #1275)."""

    @pytest.fixture(autouse=True)
    def _clean_env(self, monkeypatch: pytest.MonkeyPatch) -> None:
        for name in ("NAGIOS_PASSWORD", "MY_PW"):
            monkeypatch.delenv(name, raising=False)

    def test_environment_wins_over_env_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        ini = _write_env_var_ini(tmp_path)
        (tmp_path / ".env").write_text("NAGIOS_PASSWORD=from-file\n")
        monkeypatch.setenv("NAGIOS_PASSWORD", "from-env")
        assert load_config(str(ini)).password == "from-env"

    def test_empty_environment_falls_back_to_env_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        ini = _write_env_var_ini(tmp_path)
        (tmp_path / ".env").write_text("NAGIOS_PASSWORD=from-file\n")
        monkeypatch.setenv("NAGIOS_PASSWORD", "")
        assert load_config(str(ini)).password == "from-file"

    def test_env_file_next_to_ini_whatever_the_cwd(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        conf = tmp_path / "conf"
        conf.mkdir()
        ini = _write_env_var_ini(conf)
        (conf / ".env").write_text("export NAGIOS_PASSWORD='s3cr=t'\n")
        (tmp_path / ".env").write_text("NAGIOS_PASSWORD=cwd-file\n")
        monkeypatch.chdir(tmp_path)
        assert load_config(str(ini)).password == "s3cr=t"

    def test_custom_env_var_and_relative_env_file(self, tmp_path: Path) -> None:
        ini = _write_env_var_ini(tmp_path, "env_var = MY_PW\nenv_file = secrets/nagios.env\n")
        (tmp_path / "secrets").mkdir()
        (tmp_path / "secrets" / "nagios.env").write_text('NAGIOS_PASSWORD=no\nMY_PW="yes"\n')
        assert load_config(str(ini)).password == "yes"

    def test_absolute_and_home_env_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        conf = tmp_path / "conf"
        conf.mkdir()
        (tmp_path / "abs.env").write_text("NAGIOS_PASSWORD=abs\n")
        ini = _write_env_var_ini(conf, f"env_file = {tmp_path / 'abs.env'}\n")
        assert load_config(str(ini)).password == "abs"

        monkeypatch.setenv("HOME", str(tmp_path))
        ini = _write_env_var_ini(conf, "env_file = ~/abs.env\n")
        assert load_config(str(ini)).password == "abs"

    def test_missing_file_or_empty_value_is_none(self, tmp_path: Path) -> None:
        ini = _write_env_var_ini(tmp_path)
        assert load_config(str(ini)).password is None
        (tmp_path / ".env").write_text("NAGIOS_PASSWORD=\nOTHER=x\n")
        assert load_config(str(ini)).password is None

    def test_environment_is_not_modified(self, tmp_path: Path) -> None:
        ini = _write_env_var_ini(tmp_path)
        (tmp_path / ".env").write_text("NAGIOS_PASSWORD=from-file\nOTHER_VAR_1275=x\n")
        before = dict(os.environ)
        assert load_config(str(ini)).password == "from-file"
        assert dict(os.environ) == before

    def test_other_methods_ignore_env_file(self, tmp_path: Path) -> None:
        ini = tmp_path / "nagioscli.ini"
        ini.write_text("[nagios]\nurl = http://n/nagios\nusername = u\n")
        (tmp_path / ".env").write_text("NAGIOS_PASSWORD=from-file\n")
        assert load_config(str(ini)).password is None
