# nagioscli

[![PyPI version](https://img.shields.io/pypi/v/nachos.svg)](https://pypi.org/project/nachos/)
[![Python versions](https://img.shields.io/pypi/pyversions/nachos.svg)](https://pypi.org/project/nachos/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Build](https://github.com/lduchosal/nagioscli/actions/workflows/python-package.yml/badge.svg)](https://github.com/lduchosal/nagioscli/actions/workflows/python-package.yml)
[![Publish](https://github.com/lduchosal/nagioscli/actions/workflows/python-publish.yml/badge.svg)](https://github.com/lduchosal/nagioscli/actions/workflows/python-publish.yml)
[![codecov](https://codecov.io/gh/lduchosal/nagioscli/branch/main/graph/badge.svg)](https://codecov.io/gh/lduchosal/nagioscli)
[![Docstring coverage](./interrogate_badge.svg)](./interrogate_badge.svg)
[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Maintainability Rating](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Reliability Rating](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Security Rating](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Bugs](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=bugs)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Vulnerabilities](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=vulnerabilities)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Code Smells](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=code_smells)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)
[![Technical Debt](https://sonarcloud.io/api/project_badges/measure?project=lduchosal_nagioscli&metric=sqale_index)](https://sonarcloud.io/summary/new_code?id=lduchosal_nagioscli)

A CLI tool to manage Nagios Core via HTTP REST API.

## Features

- Query host and service status
- List all problems (warning, critical, unknown)
- Force immediate checks
- Acknowledge problems
- List hosts and services
- JSON output support
- Multiple authentication methods:
  - Basic auth (password, environment variable)
  - Password manager (`pass`) integration
  - Vouch Proxy (SSO/OAuth) support
  - Nginx API token (for CLI/automation)
- VS Code extension: host and service problems, service groups and host
  groups in the sidebar, status
  detail with plugin output, force check, acknowledge — reads the same
  `nagioscli.ini` (see [VS Code extension](#vs-code-extension))

## Installation

```bash
# From PyPI
pip install nachos

# From source
pip install git+https://github.com/lduchosal/nagioscli.git

# Development
git clone https://github.com/lduchosal/nagioscli.git
cd nagioscli
pdm install
```

### VS Code extension

Each [GitHub release](https://github.com/lduchosal/nagioscli/releases)
attaches `nagioscli-vscode-<version>.vsix` (no Marketplace):

```bash
gh release download v<version> -R lduchosal/nagioscli -p '*.vsix'
code --install-extension nagioscli-vscode-<version>.vsix
```

It finds `nagioscli.ini` from the workspace folder upwards (then
`~/.nagioscli.ini`, `/usr/local/etc/nagioscli.ini`) and honours every
`[auth]` method (including `pass_path` and the `nagioscli login` Vouch
token) and the `[settings]` like the CLI. The tree and the open status
documents refresh every 60 s (`nagioscli.autoRefreshSeconds`). Details:
[`vscode/README.md`](vscode/README.md).

## Quick Start

### Configuration

Create `nagioscli.ini` in the current directory or `~/.nagioscli.ini`:

```ini
[nagios]
url = http://nagios.example.com/nagios
username = nagiosadmin

[auth]
method = pass_path
pass_path = nagios/admin

[settings]
timeout = 30
```

### Basic Usage

```bash
# List all problems
nagioscli problems

# Query service status
nagioscli status service web01.example.com HTTP

# Query host status
nagioscli status host web01.example.com

# Force service check
nagioscli check web01.example.com HTTP

# Force check of every service in error (warning/critical/unknown),
# optionally filtered by service name, across all hosts
nagioscli check-problems
nagioscli check-problems PKGVULN

# Acknowledge a problem
nagioscli ack web01.example.com HTTP "Working on it"

# List all hosts
nagioscli hosts

# List services for a host
nagioscli services web01.example.com
```

## Commands

| Command | Description |
|---------|-------------|
| `problems` | List all services with problems |
| `status service <host> <service>` | Query service status |
| `status host <host>` | Query host status |
| `check <host> <service>` | Force service check |
| `check-host <host>` | Force host check |
| `check-host-services <host>` | Force check of every service of a host |
| `check-problems [service]` | Force check of every service in error, all hosts |
| `ack <host> <service> <comment>` | Acknowledge service problem |
| `ack-host <host> <comment>` | Acknowledge host problem |
| `hosts` | List all monitored hosts |
| `services <host>` | List services for a host |
| `login` | Authenticate via Vouch Proxy (SSO) |
| `logout` | Clear saved authentication token |

## Output Options

```bash
# JSON output
nagioscli problems --json

# Quiet mode (exit codes only)
nagioscli problems --quiet

# Verbose debugging
nagioscli problems -v
nagioscli problems -vv
nagioscli problems -vvv
```

## Configuration Options

### Authentication Methods

nagioscli supports multiple authentication methods for different environments.

#### Basic Auth - Password in config file
```ini
[nagios]
url = http://nagios.example.com/nagios
username = admin
password = secret
```

#### Basic Auth - Password from pass (password-store)
```ini
[nagios]
url = http://nagios.example.com/nagios
username = admin

[auth]
method = pass_path
pass_path = nagios/admin
```

#### Basic Auth - Password from environment variable
```ini
[nagios]
url = http://nagios.example.com/nagios
username = admin

[auth]
method = env_var
env_var = NAGIOS_PASSWORD
env_file = .env   ; optional, default .env
```

The password is resolved in this order:

1. `$NAGIOS_PASSWORD` (the `env_var` name) when set and non-empty — the
   environment always wins (CI, one-off overrides);
2. otherwise the same key in `env_file`, so `nagioscli.ini` can be
   versioned without a secret while the password lives in an unversioned,
   `chmod 600` `.env` beside it — no `set -a; . ./.env` needed in each
   shell, cron or agent session;
3. otherwise no password (`No password configured`).

A relative `env_file` is resolved against the directory of the
`nagioscli.ini` in use (not the current directory); absolute paths and `~`
are accepted. A missing or unreadable file is ignored, and the environment
is never modified. Accepted format: one `KEY=VALUE` per line (split on the
first `=`), `#` comments, optional `export` prefix, one pair of enclosing
`"…"` or `'…'` quotes removed; an empty value counts as absent. No
`${VAR}` expansion, multi-line values or escapes.

#### Vouch Proxy (SSO/OAuth)

For Nagios behind [Vouch Proxy](https://github.com/vouch/vouch-proxy) with SSO authentication:

```bash
# Interactive login - opens browser, paste cookie from DevTools
nagioscli login
```

The token is cached in `~/.nagioscli_token` and used automatically.

Alternatively, set the cookie directly in config:
```ini
[nagios]
url = https://nagios.example.com/nagios
username = admin

[auth]
method = vouch_cookie
vouch_cookie = H4sIAAAA...
```

To get the cookie value manually:
1. Open browser to your Nagios URL
2. Authenticate via SSO
3. Open DevTools (F12) → Application → Cookies
4. Copy the `VouchCookie` value

To logout and clear the cached token:
```bash
nagioscli logout
```

#### Nginx API Token

For Nagios behind nginx with Vouch Proxy, you can use a static API token for CLI/automation access without requiring interactive browser authentication.

This method requires nginx to be configured to accept `X-API-Key` header and map it to a Nagios user.

```ini
[nagios]
url = https://nagios.example.com/nagios
username = claude

[auth]
method = nginx_token
nginx_token = your-secret-token-here

[settings]
timeout = 30
verify_ssl = false
```

**nginx configuration:**

Add to your nginx `http` block:
```nginx
map $http_x_api_key $api_user {
    default "";
    "your-secret-token-here" "claude";
}

map $http_x_api_key $api_key_valid {
    default 0;
    "your-secret-token-here" 1;
}
```

Update your CGI location to check for API key:
```nginx
location @cgi_api {
    try_files $uri =404;
    include fastcgi_params;
    fastcgi_pass unix:/var/run/fcgiwrap/nagios.socket;
    fastcgi_param SCRIPT_FILENAME $document_root$fastcgi_script_name;
    fastcgi_param REMOTE_USER $api_user;
}

location ~ \.cgi$ {
    if ($api_key_valid) {
        error_page 418 = @cgi_api;
        return 418;
    }

    # Vouch authentication fallback
    auth_request /vouch/validate;
    # ...
}
```

This allows:
- Browser users: Authenticate via Vouch/ADFS SSO
- CLI/automation: Authenticate via static API token

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | General error |
| 2 | Configuration error |
| 3 | Authentication error |
| 4 | API error |
| 5 | Not found |

## Development

```bash
# Clone and setup
git clone https://github.com/lduchosal/nagioscli.git
cd nagioscli
pdm install -G dev

# Run tests
pdm test

# Lint and format
pdm lint
pdm format

# Type check
pdm typecheck

# Build
pdm build

# VS Code extension (vscode/, Node >= 20)
pdm run vscode-install    # npm ci
pdm run vscode-check      # biome + tsc --noEmit + node --test (coverage gate)
pdm run vscode-package    # vscode/nagioscli-vscode-<version>.vsix

# Full local quality gate, no release
./publish.sh --quality
```

## Architecture

```
nagioscli/
├── cli/                    # Click CLI interface
│   ├── commands/           # Individual commands
│   ├── decorators.py       # Common CLI options
│   └── handlers.py         # Error handlers
├── core/                   # Core business logic
│   ├── auth.py             # Authentication
│   ├── client.py           # Nagios HTTP client
│   ├── config.py           # Configuration
│   ├── encoding.py         # Tolerant response decoding
│   ├── exceptions.py       # Custom exceptions
│   └── models.py           # Data models
└── services/               # Business services
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## Related Projects

- [check_msdefender](https://github.com/lduchosal/check_msdefender) - Nagios plugin for Microsoft Defender
