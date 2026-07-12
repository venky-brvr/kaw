import json
import logging
import random
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, Tuple, Union

import requests

_context = {"user": None}  # Logging context.

logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
handler.terminator = ""
formatter = logging.Formatter("%(asctime)s <%(user)s> | %(message)s", "%H:%M:%S")
handler.setFormatter(formatter)
logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger = logging.LoggerAdapter(logger, _context)


class Urls(Enum):
    """API Endpoints."""

    OAUTH = "https://api.kingdomsatwar.com/game/login/oauth/"
    ACTIVATE = "https://api.kingdomsatwar.com/game/purchase/convert_and_activate/"
    MARKETPLACE_BUY = "https://api.kingdomsatwar.com/game/purchase/buy_item/"
    STEAL = "https://api.kingdomsatwar.com/game/fight/espionage/steal/"
    ATTACK = "https://api.kingdomsatwar.com/game/fight/attack/"
    GET_PROFILE_BY_USERNAME = (
        "https://api.kingdomsatwar.com/game/user/get_profile_by_username"
    )
    HIRE = "https://api.kingdomsatwar.com/game/purchase/buy_clan_member/"
    QUEST_STATE_URL = (
        "https://api.kingdomsatwar.com/game/quest/get_user_quest_task_states/"
    )
    POLL_URL = "https://api.kingdomsatwar.com/game/poll/regen/"
    GAME_STATE_URL = (
        "https://api.kingdomsatwar.com/game/competition/get_competition_game_state/"
    )
    REGEN_URL = "https://api.kingdomsatwar.com/game/purchase/redeem_regen"


@dataclass
class UserData:
    token: str = None
    username: str = None
    user_id: int = None
    gold: int = None
    headers: dict = None
    xstal_count: int = 0
    max_xstals: int = None
    steal_count: int = 0


class ConfigException(Exception):
    pass


class TokenExpiredException(Exception):
    pass


class DefenderTooWeakException(Exception):
    pass


class OutOfRangeException(Exception):
    pass


class NotEnoughUnitsException(Exception):
    pass


class UnhandledException(Exception):
    pass


class Config:
    """Configuration wrapper implementing the minimum
    requirements for ingesting a configuration file.

    Attributes:
        path (str): Path to the configuration file.
        json (dict): JSON-parsed configuration.
    """

    _all = [
        "email",
        "password",
        "version",
        "client_version",
        "channel_id",
        "user_agent",
        "client_information",
        "client_information.af_id",
        "client_information.android_advertising",
        "client_information.android_id",
        "client_information.bundle_id",
        "client_information.app_set_id",
        "client_information.version_name",
        "client_information.user_agent",
        "client_information.os_version",
        "client_information.os_name",
        "client_information.os_build",
    ]

    def __init__(self, path: str):
        """Initalize the config.

        Args:
            path (str): Path to the configuration file.
        """
        self.path = path
        self.json = self._load()
        _context["user"] = self.email

    def _load(self) -> Dict[str, Union[str, dict]]:
        """Expose key/value pairs as attributes of the class.

        Returns:
            dict: Parsed JSON.
        """
        with open(self.path) as f:
            data = json.load(f)
        for _key in data:
            _val = data[_key]
            if isinstance(_val, dict):
                _val = self.Node.create(_val)
            setattr(self, _key, _val)

        self._validate()
        return data

    def _validate(self):
        """Validate the configuration."""

        def get_attribute(obj, field):
            try:
                return getattr(obj, field)
            except AttributeError:
                raise ConfigException(f"Expected value for field: {field}")

        for field in self._all:
            if "." in field:
                nested_fields = field.split(".")
                root_obj = self
                for field in nested_fields:
                    root_obj = get_attribute(root_obj, field)
                    if not root_obj:
                        raise ConfigException(f"Expected value for field: {field}")
            else:
                value = get_attribute(self, field)
                if not value:
                    raise ConfigException(f"Expected value for field: {field}")

    class Node:
        """A node representing a nested dictionary in the configuration.

        Args:
            data (dict): The dictionary representing the nested node.
        """

        def __init__(self, data: dict):
            for _key in data:
                _val = data[_key]
                if isinstance(_val, dict):
                    _val = self.create(_val)
                setattr(self, _key, _val)

        @classmethod
        def create(cls, data: dict):
            """Create a Node instance

            Args:
                data (dict): The dictionary representing the nested node.

            Returns:
                Config.Node: Node representing the nested dictionary.
            """
            return cls(data)


class Steal:
    """Steal.

    Attributes:
        config (Config): Configuration object.
    """

    def __init__(self, config_path):
        self.config = Config(config_path)
        self.data = UserData()
        self.app_events = [
            self.poll_regen,
            self.get_competition_game_state,
            self.get_user_quest_task_states,
        ]
        self.hires = {}

    def _generate_events(self):
        """Simulates (some) app behaviour."""
        random.shuffle(self.app_events)

        for login_event in self.app_events:
            login_event()

    def refresh(self) -> bool:
        """Login using the given refresh token.

        Args:
            config (Config): Configuration object.

        Returns:
            str: Access token.
        """
        print("\n")
        logger.info("Logging in with Refresh Token\n")

        data = {
            "channel_id": self.config.channel_id,
            "client_id": "ata.squid.kaw",
            "client_version": self.config.client_version,
            "scope": '["all"]',
            "version": self.config.version,
            "client_secret": "n0ts0s3cr3t",
            "device_id": self.config.client_information.app_set_id,
            "grant_type": "refresh_token",
            "refresh_token": self.config.refresh_token,
            "client_information": json.dumps(self.config.json["client_information"]),
        }
        try:
            r = requests.post(Urls.OAUTH.value, data=data)

            if "exception" in r.json():
                if "session expired" in r.json["exception"].lower():
                    raise TokenExpiredException("refresh token expired.")
                raise UnhandledException(r.text)

            _json = r.json()
            self.token = _json["access_token"]
            self.username = _json["game_user"]["username"]
            _context["user"] = self.username
            self.user_id = _json["game_user"]["user_id"]
            self.gold = _json["bank_account"]["balance"]
            self.headers = self.get_headers(token=self.token)

            self._generate_events()

        except Exception as e:
            message = f"Unhandled Exception while Logging in with Refresh Token: {e}"
            message += f" Got Response: {r.text}" if r else ""
            raise UnhandledException(message)

    def login(self) -> bool:
        """Login using email/password.

        Returns:
            bool: True on success, False otherwise.
        """
        logger.info("Logging on with Email/Password\n")

        data = {
            "username": self.config.email,
            "password": self.config.password,
            "version": self.config.version,
            "client_version": self.config.client_version,
            "channel_id": self.config.channel_id,
            "device_id": self.config.app_set_id,
            "grant_type": "password",
            "client_id": "ata.squid.kaw",
            "client_secret": "n0ts0s3cr3t",
            "scope": '["all"]',
            "client_information": json.dumps(self.config.json["client_information"]),
        }

        try:
            r = requests.post(Urls.OAUTH.value, data=data)
            _json = r.json()
            self.token = _json["access_token"]
            self.username = _json["game_user"]["username"]
            _context["user"] = self.username
            self.user_id = _json["game_user"]["user_id"]
            self.gold = _json["bank_account"]["balance"]
            self.headers = self.get_headers(token=self.token)

            self._generate_events()

        except Exception as e:
            message = f"Unhandled Exception while Logging in with Email/Password: {e}."
            message += f" Got Response: {r.text}" if r else ""
            raise UnhandledException(message)

    def update_json(self, filename: str, key: str, value: Any) -> None:
        """Update a JSON file with a new key-value pair.

        TRADEMARK MALI TM. PATENT PENDING*'

        Parameters:
        - filename (str): Path to the JSON file.
        - key (str): Key to be updated or added.
        - value: Value to be set for the given key.
        """
        try:
            with open(filename) as file:
                data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError) as exc:
            logger.exception(f"{exc}")

        data[key] = value

        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

    def get_headers(self, token: str) -> Dict[str, str]:
        return {
            "User-Agent": self.config.user_agent,
            "Accept": "application/json",
            "Accept-Language": "en-us,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Accept-Charset": "ISO-8859-1",
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": f"Bearer {token}",
        }

    def activate_spell(self, spell_id: Union[int, str]) -> bool:
        """Activate a spell.

        Seal of Loyalty (8 Hours): 162
        Oath of Fealty (24 Hours): 163
        Unholy Aura: (12 Hours): 164

        Args:
            spell_id (int|str): ID of the spell to cast.

        Returns:
            bool: True on success, False otherwise.
        """
        data = {"count": 1, "conversion_id": 1, "item_id": spell_id}
        r = requests.post(Urls.ACTIVATE.value, data, headers=self.headers)

        if "exception" in r.json().keys():
            logger.info(f"Exception Activating Spell: {r.json()['exception']}\n")
            return False
        logger.info(f"Successfully Activated Spell with ID: {spell_id}\n")
        return True

    def purchase_mithril(self, count: Union[str, int]) -> bool:
        """Purchase mithril.

        Args:
            count (int|str): Count of mithril to purchase.

        Returns:
            bool: True on success, False otherwise.
        """
        data = {"count": count, "item_id": 155}
        r = requests.post(Urls.MARKETPLACE_BUY.value, data, self.headers)

        if "exception" in r.json().keys():
            logger.info(f"Exception Buying Mithril: {r.json()['exception']}")
            return False
        logger.info(f"Successfully Purchased {count} Mithril.")
        return True

    def steal(self, target_id: Union[str, int]) -> bool:
        """PvP Steal.

        Args:
            target_id (int|str): Target User ID.

        Returns:
            bool: True on Steal Win, False otherwise.
        """
        r = requests.post(
            Urls.STEAL.value,
            {"defender_id": target_id},
            headers=self.headers,
        )
        _json = r.json()

        if "won" in _json:
            if _json["won"]:
                return True
            return False

        if "Not enough units" in _json.get("exception"):
            raise NotEnoughUnitsException

        if "Defender is too weak" in _json.get("exception"):
            raise DefenderTooWeakException

        if "too strong" in _json.get("exception"):
            raise OutOfRangeException
        # Testing remove before shipping
        logger.error(f"Unhandled Exception while Stealing: {r.text}")
        raise RuntimeError  # Testing

    def attack(self, target_id: Union[str, int]) -> requests.Response:
        """PvP Attack.

        Args:
            target_id (int|str): Target User ID.

        Returns:
            requests.response: Response object.
        """
        r = requests.post(
            Urls.ATTACK.value,
            {"defender_id": target_id},
            headers=self.headers,
        )
        _json = r.json()

        if "won" in _json:
            if _json["won"]:
                return True
            return False

        if "Not enough units" in _json.get("exception"):
            raise NotEnoughUnitsException

        if "Defender is too weak" in _json.get("exception"):
            raise DefenderTooWeakException

        if "too strong" in _json.get("exception"):
            raise OutOfRangeException
        # Testing remove before shipping
        logger.error(f"Unhandled Exception while Attacking: {r.text}")
        raise RuntimeError  # Testing

    def get_user(self, username: str) -> Tuple[str, int]:
        """Fetch a User's ID and hire price.

        Args:
            username (str): Username to lookup.

        Returns:
            int: User ID.
        """
        try:
            r = requests.post(
                Urls.GET_PROFILE_BY_USERNAME.value,
                {"profile_username": username},
                headers=self.headers,
            )
            _json = r.json()

            if "exception" in _json:
                logger.info(f"Exception Fetching User ID for {username}: {r.text}")
                return None
            return _json["user_id"], int(_json["value"])

        except Exception:
            message = f"Unhandled Exception Fetching User: {username}."
            message += f" Got Response: {r.text}" if r else ""
            logger.info(message)
            return False, False

    def hire_ally(
        self,
        ally_user_id: Union[str, int],
        ally_value: Union[str, int],
    ) -> bool:
        try:
            r = requests.post(
                Urls.HIRE.value,
                {"clan_member_id": ally_user_id},
                headers=self.headers,
            )
            _json = r.json()

            if "exception" in _json:
                logger.info(
                    f"Exception Purchasing Ally with User ID: {ally_user_id} | {_json['exception']}",
                )
                return False
            _value = readable_number(int(ally_value))
            logger.info(
                f"Successfully Hired Ally with User ID: {ally_user_id} | Value: {_value}",
            )
            return True

        except Exception:
            logger.exception(f"Unhandled Exception Hiring Ally with ID: {ally_user_id}")
            return False

    def get_user_quest_task_states(self):
        try:
            r = requests.post(
                Urls.QUEST_STATE_URL.value,
                {"receive_group_announcement_enabled": True},
                headers=self.headers,
            )
            if r.ok:
                return True
            return False

        except Exception:
            return False

    def poll_regen(self):
        try:
            r = requests.post(
                Urls.POLL_URL.value,
                {"receive_group_announcement_enabled": True},
                headers=self.headers,
            )
            if r.ok:
                return True
            return False

        except Exception:
            return False

    def get_competition_game_state(self):
        try:
            r = requests.post(
                Urls.GAME_STATE_URL.value,
                {"receive_group_announcement_enabled": True},
                headers=self.headers,
            )
            if r.ok:
                return True
            return False

        except Exception:
            return False

    def do_health_crystal(self) -> bool:
        """Use a Health Crystal.

        Returns:
            bool: True on success, False otherwise.
        """
        try:
            r = requests.post(Urls.REGEN_URL.value, headers=self.headers)
            _json = r.json()

            if "exception" in _json:
                logger.info(f"Exception using Health Crystal: {_json['exception']}")
                return False

            items = _json.get("user_items", {}).get("7", [])
            for item in items:
                if item["id"] == 35:
                    xstal_count = item["count"]
                    logger.info(
                        f"Successfully used Health Crystal | Remaining: {xstal_count}\n",
                    )
                    self.xstal_count += 1
                    return True

        except Exception as e:
            logger.info(f"Unhandled Exception Using Health Crystal : {e}")

        return False

    def _handle_defender_too_weak(self, action_count, type, sit_flag):
        """Handle DefenderTooWeakException.

        Args:
            action_count (int): Current action count.

        Returns:
            int: Current action count.
        """
        logger.info(f"Defender is Too Weak. Total {type}s: {action_count}")
        if not sit_flag:
            return action_count
        self._sleep_random_time([20, 90])

    def _handle_out_of_range(self, action_count):
        """Handle OutOfRangeException.

        Args:
            action_count (int): Current action count.

        Returns:
            int: Current action count.
        """
        logger.info("Target is Out of Range.\n")
        return action_count

    def _handle_not_enough_units(self, action_count, action):
        """Handle NotEnoughUnitsException.

        Args:
            action_count (int): Current action count.

        Returns:
            bool: True if current xstal usage is below the limit, False otherwise.
        """
        logger.info(f"Current {action} Count: {action_count}\n")
        if self.xstal_count >= self.max_xstals:
            logger.info(
                f"Xstal Limit Reached. Total Successful {action}s: {action_count}",
            )
            self.xstal_count = 0  # Reset the count.
            return False
        return True

    def _handle_attack_limit_reached(self, action_count):
        logger.info(f"Attack Limit Reached. Total Attacks Won: {action_count}\n")

    def _log_action_time(self, start, name):
        """Log action duration.

        Args:
            start (int): Start time.
        """
        elapsed = round(time.perf_counter() - start, 3)
        print(f" [Time: {elapsed}]")

    def _sleep_random_time(self, rate):
        """Sleep for a random amount of time bounded by the selected sleep configuration."""
        if rate:
            duration = float(random.randrange(rate[0], rate[1])) / 10
            time.sleep(duration)

    def steal_controller(
        self,
        target_id: Union[int, str],
        rate: list,
        sit_flag: bool,
    ) -> Union[None, int]:
        """Handle steals.

        Args:
            target_id (int|str): The target's User ID.

        Returns:
            int: Total steals performed.
        """
        steal_count = 0

        while True:
            start = time.perf_counter()

            try:
                if self.steal(target_id):
                    logger.info("Steal Successful")
                    self.steal_count += 1
                else:
                    logger.info("Steal Lost")

            except NotEnoughUnitsException:
                if not self._handle_not_enough_units(self.steal_count, "Steal"):
                    return self.steal_count

                if self.do_health_crystal():
                    continue
                return self.steal_count

            except DefenderTooWeakException:
                if self._handle_defender_too_weak(self.steal_count, "Steal", sit_flag):
                    return None

            except OutOfRangeException:
                return self._handle_out_of_range(self.steal_count)

            self._sleep_random_time(rate)
            self._log_action_time(start, "Steal")

    def attack_controller(
        self,
        target_id: Union[str, int],
        max_attacks: int,
        rate: list,
    ) -> Union[None, int]:

        attack_count = total_attempts = 0

        while total_attempts <= max_attacks:
            start = time.perf_counter()

            try:
                if self.attack(target_id):
                    logger.info("Attack Successful")
                    attack_count += 1
                else:
                    logger.info("Attack Lost")
                total_attempts += 1

            except NotEnoughUnitsException:
                if not self._handle_not_enough_units(attack_count, "Attack"):
                    return attack_count

                if not self.do_health_crystal():
                    return attack_count

            except DefenderTooWeakException:
                return self._handle_defender_too_weak(attack_count, "Attack")

            except OutOfRangeException:
                return self._handle_out_of_range(attack_count)

            self._sleep_random_time(rate)
            self._log_action_time(start, "Attack")

        self._handle_attack_limit_reached(attack_count)

    def hire(self, rate):
        """Perform Hires.

        Args:
            rate (list): Action rate range.
        """
        if not self.hires:
            return

        for _id in self.hires:
            start = time.perf_counter()
            _value = self.hires[_id]
            if self.hire_ally(_id, _value):
                self._log_action_time(start, "Hire")
            self._sleep_random_time(rate)

        print("\n")

    def compile_allies_user_ids(self, hire_list):
        """Compile User ID's.

        Args:
            allies_list (list): List of usernames to hire.
        """
        wait = True if len(hire_list) >= 12 else False

        for ally in hire_list:
            user_id, value = self.get_user(username=ally)
            if not user_id:
                return False
            self.hires[user_id] = value
            if wait:
                self._sleep_random_time([2, 7])
        self.hires = dict(sorted(self.hires.items(), key=lambda x: x[1], reverse=True))

    def load_hire_list(self, hire_list):
        """Load the hire list.

        Args:
            hire_list (list): List of usernames to hire.
        """
        logger.info("Compiling Hire Data...\n")
        self.compile_allies_user_ids(hire_list)

        hire_sum = sum(self.hires.values())
        if hire_sum > self.gold:
            logger.info("Exception: Total Value of Allies Exceeds Gold Liquid.\n")
            return False
        logger.info(
            f"Gold Liquid: {readable_number(self.gold)} | Total Value of Allies to be Hired: {readable_number(hire_sum)}\n",
        )
        return True

    @property
    def username(self):
        return self.data.username

    @username.setter
    def username(self, username):
        self.data.username = username

    @property
    def user_id(self):
        return self.data.user_id

    @user_id.setter
    def user_id(self, user_id):
        self.data.user_id = user_id

    @property
    def gold(self):
        return self.data.gold

    @gold.setter
    def gold(self, gold):
        self.data.gold = gold

    @property
    def token(self):
        return self.data.token

    @token.setter
    def token(self, token):
        self.data.token = token

    @property
    def headers(self):
        return self.data.headers

    @headers.setter
    def headers(self, headers):
        self.data.headers = headers

    @property
    def xstal_count(self):
        return self.data.xstal_count

    @xstal_count.setter
    def xstal_count(self, count):
        self.data.xstal_count = count

    @property
    def max_xstals(self):
        return self.data.max_xstals

    @max_xstals.setter
    def max_xstals(self, max):
        self.data.max_xstals = max

    @property
    def action_rate(self):
        return self.data.action_rate

    @action_rate.setter
    def action_rate(self, max):
        self.data.action_rate = max

    @property
    def steal_count(self):
        return self.data.steal_count

    @steal_count.setter
    def steal_count(self, count):
        self.data.steal_count = count


def parse_allies_usernames(allies_input):
    # Example Input: "DeFi-Novelist,     DeFi-Dreams, DeFi-TRUTH,  DeFi-King_Requiem"
    return [x.strip() for x in allies_input.split(",")]


def get_rate(selection):
    """Get steal rate range.

    Args:
        selection (int): Rate selection.

    Returns:
        list: Rate Range.
    """
    rate_map = {3: [1, 3], 2: [2, 4], 1: [5, 8], 9: [0, 0]}

    return rate_map.get(selection)


def readable_number(value):
    """Convert a large number to a readable format.

    Args:
        value (int|str): Number.

    Returns:
        str: Readable.
    """
    value = int(value)
    magnitude = 0
    while abs(value) >= 1000:
        magnitude += 1
        value /= 1000.0

    return "%.2f%s" % (value, ["", "K", "M", "B", "T", "Q", "Qi"][magnitude])


def main(
    target_username,
    xstal_ceiling,
    ua_flag,
    sit_flag,
    oath_flag,
    seal_flag,
    steal_rate,
    hire_rate=None,
    hire_list=None,
    attack_limit=None,
):
    """Main event loop.

    Args:
        target_username (str): Target's username.
        xstal_ceiling (int|str): Health Crystal Limit.
        ua_flag (bool): Activate UA?
        sit_flag (bool): Sit on the Target?
        oath_flag (bool): Activate Oath of Fealty?
        seal_flag (bool): Activate Seal of Loyalty?
        steal_rate (int|str): Steal rate selection.
        hire_rate (int|str, optional): Hire rate. Defaults to None.
        hire_list (list, optional): List of usernames to hire. Defaults to None.
        attack_limit (int|str, optional): Attack limit. Defaults to None.
    """
    client = Steal("account.config.json")
    client.max_xstals = xstal_ceiling

    max_rate = True if steal_rate == "9" else False

    steal_rate = get_rate(int(steal_rate))

    if hire_rate:
        hire_rate = get_rate(int(hire_rate))

    try:
        client.refresh()
    except TokenExpiredException:
        client.login()

    if not client.token:
        return

    enemy_id, value = client.get_user(target_username)
    if not enemy_id:
        return

    # Activate Spells
    if oath_flag:
        client.activate_spell(163)
    elif seal_flag:
        client.activate_spell(162)

    if hire_list:
        if not client.load_hire_list(hire_list):
            return

    input("\nSuccessfully Loaded. Press Enter to Start...\n")

    if ua_flag:
        client.activate_spell(164)

    if hire_list:
        client.hire(hire_rate)
        print("\n")
        time.sleep(float(random.randrange(2, 4)) / 10)

    if not enemy_id:
        return

    if attack_limit:
        if client.attack_controller(
            target_id=enemy_id,
            max_attacks=attack_limit,
            rate=steal_rate,
        ):
            if input(
                "\nPress Enter to Resume Stealing, or Enter Any Other Key to Stop: \n",
            ):
                return

    time.sleep(float(random.randrange(2, 4)) / 10)

    while True:
        client.steal_controller(enemy_id, steal_rate, sit_flag)
        if input(
            "\nPress Enter to Resume Stealing, or Enter Any Other Key to Stop: \n",
        ):
            break


class InputHandler:
    """Handle User Inputs."""

    @staticmethod
    def _input(prompt):
        return input(prompt).lower().strip()

    @staticmethod
    def integer_input(prompt):
        while True:
            try:
                res = int(InputHandler._input(prompt))
                return res
            except ValueError:
                print("Invalid Input. Try again.")

    @staticmethod
    def selection_input(prompt, options):
        while True:
            res = InputHandler._input(prompt)
            if res in options:
                return res
            print(f"Invalid Input. Please Enter one of: {', '.join(options)}.")

    @staticmethod
    def boolean_input(prompt, options, true):
        while True:
            res = InputHandler._input(prompt)
            if res in options and res == true:
                return True
            if res in options:
                return False
            print(f"Invalid Input. Please Enter one of: {', '.join(options)}.")

    @staticmethod
    def string_input(prompt):
        while True:
            res = InputHandler._input(prompt)
            if res:
                return res


def quick_start():
    """Quick Start. Process input arguments.

    Invokes main()
    """
    handler = InputHandler()

    enemy_username = handler.string_input("Enter the Targets Username: ")
    steal_speed = handler.selection_input(
        "Enter the Steal Speed (1 - Slow, 2 - Medium, 3 - Fast, 9 - MAX): ",
        options=["1", "2", "3", "9"],
    )
    sit_flag = handler.boolean_input(
        "Sit on the Target after DTW? (Y/N): ",
        options=["y", "n"],
        true="y",
    )
    ua_flag = handler.boolean_input(
        "Cast Unholy Aura? (Y/N): ",
        options=["y", "n"],
        true="y",
    )
    attack_flag = handler.boolean_input(
        "Run Attacks? (Y/N): ",
        options=["y", "n"],
        true="y",
    )
    if attack_flag:
        attack_count = handler.integer_input("Number of Attacks to Attempt: ")
    else:
        attack_count = None
    max_xstal_count = handler.integer_input("Max Number of Health Crystals to Use: ")

    main(
        target_username=enemy_username,
        xstal_ceiling=max_xstal_count,
        ua_flag=ua_flag,
        sit_flag=sit_flag,
        oath_flag=None,
        seal_flag=None,
        steal_rate=steal_speed,
        hire_rate=None,
        hire_list=None,
        attack_limit=attack_count,
    )


def configure_start():
    """Configure Options. Process input arguments.

    Invokes main()
    """
    seal_flag = oath_flag = attack_count = hire_list = hire_speed = False

    handler = InputHandler()

    enemy_username = handler.string_input("Enter the Targets Username: ")
    steal_speed = handler.selection_input(
        "Select Steal Speed (1 - Slow, 2 - Medium, 3 - Fast, 9 - MAX): ",
        ["1", "2", "3", "9"],
    )
    sit_flag = handler.boolean_input(
        "Sit on the Target after DTW? (Y/N): ",
        options=["y", "n"],
        true="y",
    )
    ua_flag = handler.boolean_input(
        "Cast Unholy Aura? (Y/N): ",
        options=["y", "n"],
        true="y",
    )
    hire_flag = handler.boolean_input(
        "Hire Allies? (Y/N): ",
        options=["y", "n"],
        true="y",
    )

    if hire_flag:
        oath_flag = handler.boolean_input(
            "Cast Oath of Fealty - 24 Hour? (Y/N): ",
            options=["y", "n"],
            true="y",
        )
        if not oath_flag:
            seal_flag = handler.boolean_input(
                "Cast Seal of Loyalty - 8 Hour? (Y/N): ",
                options=["y", "n"],
                true="y",
            )
        hire_speed = handler.selection_input(
            "Select Hire Speed (1 - Slow, 2 - Medium, 3 - Fast, 9 - MAX): ",
            ["1", "2", "3", "9"],
        )
        allies = handler.string_input(
            "Enter the Allies Usernames, Separated by a Comma (Ex: DeFi-Novelist, DeFi-Dreams, DeFi-Truth): \n",
        )
    attack_flag = handler.boolean_input(
        "Run Attacks? (Y/N): ",
        options=["y", "n"],
        true="y",
    )

    if attack_flag:
        attack_count = handler.integer_input("Number of Attacks to Attempt: ")
    max_xstal_count = handler.integer_input("Max Number of Health Crystals to Use: ")

    if hire_flag:
        hire_list = parse_allies_usernames(allies_input=allies)

    main(
        enemy_username,
        max_xstal_count,
        ua_flag,
        sit_flag,
        oath_flag,
        seal_flag,
        steal_speed,
        hire_speed,
        hire_list,
        attack_count,
    )


# ----------------------------------------------
# --------------- Process Config ---------------
# ----------------------------------------------

while True:
    try:
        menu_selection = int(
            input(
                "----------------------\nEnter 1 to Quick Start\nEnter 2 to Configure Options\n----------------------\n",
            ),
        )
        break
    except ValueError:
        print("Exception: Invalid Input. Options include '1' or '2'\n")

if menu_selection == 1:
    quick_start()
elif menu_selection == 2:
    configure_start()
else:
    print("Exception: Invalid Input. Options include '1' or '2'\n")
