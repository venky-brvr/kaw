<p align="center">
    <img src="/assets/42433aed-4b14-41be-b8c2-044ee5f98494.png?raw=true" width="300" height="300">
</p>

<h2 align="center">KAW API Client Library</h3>

## Disclaimer

This is a public version of our API client for the game [Kingdoms at War](https://play.google.com/store/apps/details?id=ata.squid.kaw&hl=en_CA)
that was in use from 2020 - 2025.
The code is still functional, but some of the version parameters - game version, client version, etc. - need to be
updated and maintained by anyone looking to use this client.

## Related Projects

1. [kaw-growth](https://github.com/breid48/kaw-growth) - A Kingdoms at War growth bot that completes epic battles, competitions, legends, collects and open boxes, and enchants and transmutes equipment.

## Documentation

- [Quick Start](#quick-start)
- [KaW API Documentation](#api-documentation)
- [Account File](#account-file)
- [Context File](#context-file)
- [Settings File](#settings-file)

## Quick Start

1. Clone this repository.

```bash
git clone https://github.com/breid48/kaw.git
```

2. Install the package

```bash
cd kaw && pip install -e .
```

3. Login to an account and perform an action.

> `Note`
>
> `with account:` will login to the account, initiate a websocket connection to KaW's servers and create the neccessary websocket subscriptions.

```python
from kaw import AccountPool

pool = AccountPool(your_account_config_file.json, auth.context.yaml)

for account in pool:
    with account:
        if not r.guild_info.guild_name:
            r = account.request_join(account.data.home_guild_name)
```


## API Documentation

The OpenAPI Documentation is available on redocly:

https://warm-bat-41.redoc.ly/

## Account File

Accounts are configured in a `JSON` file. The `JSON` file must follow the structure defined in the example below.

Your account configuration file will be validated at runtime against the defined specification.

> [!TIP]\
> The command line utility can be used to validate your configuration file ahead of time:

```bash
python -m kaw validate-config path_to_your_file.json
```

Example:

```json
{
    "teansrisotto1@verizonmail.ca": {
        "email": "teansrisotto1@verizonmail.ca",
        "clan_name": "Knights in Pyjamas",
        "client_information": {
            "android_advertising": "a8a30292-6c87-4011-a7e0-a7df88871402",
            "android_id": "eb4eb14553bcf8d2",
            "app_set_id": "e5055486-b841-4069-b897-b7207e472616",
            "bundle_id": "ata.squid.kaw",
            "country": "CA",
            "dpi": "xhdpi",
            "ether_map": {
                "1": "0E:1E:96:91:9C:B0"
            },
            "hardware_version": "Android|SM-A405FN",
            "language": "en",
            "limit_ad_tracking": false,
            "locale": "en_CA",
            "os_build": "Build/SP1A.210812.016",
            "os_name": "Android",
            "os_version": "12",
            "referrer": "utm_source=google-play&utm_medium=organic",
            "screen_size": "screen_large",
            "user_agent": "Mozilla/5.0 (Linux; Android 12; SM-A405FN Build/SP1A.210812.016; wv) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/4.0 Chrome/103.0.5060.53.6 Mobile Safari/604.1",
            "version_name": "4.73"
        },
        "last_applied": {"Knights in Pyjamas": 75679195.01179348},
        "newsfeed_last_viewed": 1692546393,
        "password": "R*8J%?0np40)",
        "type": "eb",
        "device_id": "e5055486-b841-4069-b897-b7207e472616",
        "proxy": "http://dqtonyta:l9newfx70e7r@45.170.13.131:8157/",
        "refresh_token": "RKIcWFjtCKfO0+wWMjbEVwuWDdFm7CRiLvyoTitWMyYZNsXMLqUxTQ69cpNGMYUdu8a55Q0bQYzW6Mo3ybUP7g=="
    }
}
```

### Account File Specification

| Key                  | Type      | Description      |
| --------             | -------   | ------------     |
| email                | string    | The email associated with the account.
| password             | string    | The password associated with the account.
| clan_name            | string    | The home clan for this account. This will be passed to `structs/UserData` and made available through the `data` attribute on `User` objects.
| client_information   | dict      | A dictionary containing the client information for this account. The client information should stay static over time with exception of the `version_name` field. The following fields are required in the client information: `android_advertising`
| last_applied         | dict      | A dictionary whos keys are clan names and values are UNIX timestamps representing the last time the account applied to that clan.
| newsfeed_last_viewed | integer   | A UNIX timestamp representing the last time the account viewed its newsfeed.
| type                 | string    | The type of account. See: `structs.AccountType`
| device_id            | string    | A UUID4 used for identifying this device. This value should be the same as the `app_set_id` in client_information.
| proxy                | string    | Optional. The HTTP proxy used by this account. Leave it out (or empty) to connect directly. Required if `require_proxy` is true in the `settings.yaml` file.
| refresh_token        | string    | The active refresh_token for this account.

## Context File

API metadata is defined in a context file. It's recommended that you create a context file in your home directory and use it across
all of your programs.

Your context file will be validated at runtime against the defined specification.

> [!TIP]\
> The command line utility can be used to validate your context file ahead of time:

```bash
python -m kaw validate-context path_to_your_file.yaml
```

```yaml
kaw:
  android:
    version: 186784
    client_version: 311
    channel_id: 16
    bundle_id: ata.squid.kaw
    client_id: ata.squid.kaw
    scope: '["all"]'
    client_secret: n0ts0s3cr3t
  client_information:
    version: '4.83'
```

Configuration parameters can be accessed using dot notation, leveraging the `python-box` module.

```
> config.kaw.android.version
186784
```

The configuration is shared amongt all accounts and substituted into requests to the API.


## Settings File

To allow new item updates to the TechTree, you must have a local
copy of the TechTree available on your system. The TechTree gets automatically updated
with new item information on login when it's available.

The path to your local TechTree must be configured
in the settings.yaml file as shown below.

The recommended approach is to have one root TechTree on your system which is pointed to
from all projects.

The structure of the `settings.yaml` file is as so:

```yaml
config:
  require_proxy: true
  request_timeout: 20
  tech_tree: /path/to/TechTree.sqlite
  websocket_enable: true
  websocket_url: wss://api.kingdomsatwar.com/

data_push:
  enabled: True
  base_url: http://base_url_here
  username: your_api_username
  password: your_api_password
```

Every field has a default, so a minimal `settings.yaml` can be just `config: {}`.
Defaults: `require_proxy: false`, `request_timeout: 20`, `tech_tree:` unset (only the
boxes/equipment services and full-response parsing need it), `websocket_enable: false`,
`websocket_url: wss://api.kingdomsatwar.com/`, and no `data_push` section.

## Running the tests

Requires Python 3.12 or newer.

```bash
pip install -e . -r requirements-dev.txt
python tests/run.py                       # core tests
AUTH_CONTEXT=./tests/example.auth.context.yaml \
SETTINGS_CONFIG=./tests/example.settings.yaml \
python -m pytest tests kaw/services       # everything, including service tests
```

Tests that parse full account responses are skipped unless `tech_tree` points to a
local `TechTree.sqlite`.

## Keeping up with game updates

When the Android app updates, copy the new values from the `/game/login/oauth/`
request (for example with HTTP Toolkit) into your auth context file:
`version`, `client_version` (the app sends `user-agent: kawdroid/<client_version>`),
and `client_information.version_name`.
