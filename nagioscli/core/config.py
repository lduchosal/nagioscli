"""Configuration management for nagioscli."""

import configparser
import os
from dataclasses import dataclass
from pathlib import Path

from .exceptions import ConfigurationError

DEFAULT_ENV_VAR = "NAGIOS_PASSWORD"
DEFAULT_ENV_FILE = ".env"


@dataclass
class NagiosConfig:
    """Nagios connection configuration."""

    url: str
    username: str
    password: str | None = None
    pass_path: str | None = None
    vouch_cookie: str | None = None
    nginx_token: str | None = None
    timeout: int = 30
    verify_ssl: bool = False
    start_time_format: str = "%m-%d-%Y %H:%M:%S"


def load_config(config_path: str = "nagioscli.ini") -> NagiosConfig:
    """Load configuration from file.

    Args:
        config_path: Path to configuration file

    Returns:
        NagiosConfig object

    Raises:
        ConfigurationError: If configuration is invalid
    """
    # interpolation=None: strftime patterns like %d-%m-%Y in start_time_format
    # contain literal `%` which would otherwise trigger ConfigParser's `%(name)s`
    # interpolation and crash on load.
    config = configparser.ConfigParser(interpolation=None)

    config_file = _find_config_file(config_path)

    if not config_file or not Path(config_file).exists():
        raise ConfigurationError(f"Configuration file not found: {config_path}")

    config.read(config_file)

    return _parse_config(config, Path(config_file).parent)


def _find_config_file(config_path: str) -> str | None:
    """Find configuration file in standard locations.

    Search order:
    1. Absolute path (if provided)
    2. Current directory
    3. User home directory (~/.nagioscli.ini)
    4. /usr/local/etc/nagioscli.ini
    """
    if Path(config_path).is_absolute():
        return config_path

    # Current directory
    current_dir = Path.cwd() / config_path
    if current_dir.exists():
        return str(current_dir)

    # Home directory
    home_dir = Path.home() / f".{config_path}"
    if home_dir.exists():
        return str(home_dir)

    # System config
    system_config = Path("/usr/local/etc") / config_path
    if system_config.exists():
        return str(system_config)

    return config_path


def _read_env_file(path: Path) -> dict[str, str]:
    """Read ``KEY=VALUE`` pairs from a ``.env`` file (ken #1275).

    Minimal, dependency-free parser: one pair per line, split on the first
    ``=``; blank lines, ``#`` comments and lines without ``=`` are skipped;
    an ``export`` prefix is tolerated; key and value are stripped and one
    pair of identical enclosing quotes is removed. No ``${VAR}`` expansion,
    multi-line values or escapes. A missing or unreadable file yields
    nothing.

    Args:
        path: The ``.env`` file

    Returns:
        Mapping of keys to values (the last assignment of a key wins)
    """
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}
    values: dict[str, str] = {}
    for raw in text.removeprefix("\ufeff").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.removeprefix("export ").partition("=")
        if not sep:
            continue
        value = value.strip()
        quote = value[:1]
        if quote in {'"', "'"} and value[1:].endswith(quote):
            value = value[1:-1]
        values[key.strip()] = value
    return values


def _env_var_password(auth_section: configparser.SectionProxy, config_dir: Path) -> str | None:
    """Resolve the ``method = env_var`` password (ken #1275).

    Order: ``os.environ[env_var]`` when set and non-empty, then the same
    key in ``env_file`` (default ``.env``, a relative path being resolved
    against the nagioscli.ini directory, ``~`` expanded), then None. The
    environment is only read, never modified.

    Args:
        auth_section: The ``[auth]`` section
        config_dir: Directory of the nagioscli.ini in use

    Returns:
        The password, or None when neither source has a non-empty value
    """
    env_var = auth_section.get("env_var", DEFAULT_ENV_VAR)
    if password := os.environ.get(env_var):
        return password
    env_file = config_dir / Path(auth_section.get("env_file", DEFAULT_ENV_FILE)).expanduser()
    return _read_env_file(env_file).get(env_var) or None


def _parse_config(config: configparser.ConfigParser, config_dir: Path) -> NagiosConfig:
    """Parse configuration into NagiosConfig object."""
    if "nagios" not in config:
        raise ConfigurationError("Missing [nagios] section in configuration")

    nagios_section = config["nagios"]

    url = nagios_section.get("url")
    if not url:
        raise ConfigurationError("Missing 'url' in [nagios] section")

    username = nagios_section.get("username")
    if not username:
        raise ConfigurationError("Missing 'username' in [nagios] section")

    # Get password from various sources
    password = None
    pass_path = None
    vouch_cookie = None
    nginx_token = None

    if "auth" in config:
        auth_section = config["auth"]
        method = auth_section.get("method", "password")

        if method == "password":
            password = auth_section.get("password")
        elif method == "pass_path":
            pass_path = auth_section.get("pass_path")
        elif method == "env_var":
            password = _env_var_password(auth_section, config_dir)
        elif method == "vouch_cookie":
            vouch_cookie = auth_section.get("vouch_cookie")
        elif method == "nginx_token":
            nginx_token = auth_section.get("nginx_token")
    else:
        # Default: try to get password directly from nagios section
        password = nagios_section.get("password")

    # Settings
    timeout = 30
    verify_ssl = False
    start_time_format = "%m-%d-%Y %H:%M:%S"

    if "settings" in config:
        settings_section = config["settings"]
        timeout = settings_section.getint("timeout", 30)
        verify_ssl = settings_section.getboolean("verify_ssl", False)
        start_time_format = settings_section.get("start_time_format", start_time_format)

    return NagiosConfig(
        url=url,
        username=username,
        password=password,
        pass_path=pass_path,
        vouch_cookie=vouch_cookie,
        nginx_token=nginx_token,
        timeout=timeout,
        verify_ssl=verify_ssl,
        start_time_format=start_time_format,
    )
