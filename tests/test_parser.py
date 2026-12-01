# ruff: noqa
import json
import random
from os.path import dirname, join
import unittest
import uuid
from unittest.mock import Mock

from kaw.parser import parser
from kaw.tech_tree import tech_tree_path

import os

# These tests parse full account responses, which needs the game's TechTree.sqlite.
requires_tech_tree = unittest.skipUnless(
    tech_tree_path and os.path.exists(tech_tree_path),
    "set 'tech_tree' in the settings file to TechTree.sqlite to run this test",
)


def load_json_file(path: str):
    with open(path, "r") as f:
        return json.load(f)


response_file = join(dirname(__file__), "oauth_response.txt")


class TestParser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample_response = load_json_file(response_file)

    def test_parser_calls_functional_routine(self):
        """Ensures parser invokes functions."""
        res = parser.parse({"user_items": {"9": [{"id": 48479, "count": 6}]}})
        self.assertEqual(res["gold_bars"], 6)

    # Note:
    # Removed the below test since the way parser routines are
    # evaluated has changed. Now, parser routines are only allowed
    # to do two things:
    # - raise a KeyError if it's unable to parse the value
    # - return an accurate value that WILL update the internal data representation.
    # In the case below, a partial "user_items" is sent, which shouldn't be possible.
    # def test_functional_routine_only_triggers_itself(self):
    #     """Ensures parser invokes functions."""
    #     res = parser.parse({
    #         "user_items": {
    #             "9": [{'id': 48479, 'count': 6}]
    #         }
    #     })
    #     print(res)
    #     self.assertEqual(len(res), 1)

    def test_none_does_not_overwrite_data(self):
        """Make sure that a None value does not overwrite the current
        value for that key in data.

        For instance, `poll_newsfeed` contains many null values, like user_buildings -> user_land,
        need to make sure these don't overwrite whatever the existing value we have in data is.
        """
        res = parser.parse({"access_token": "val1"})
        self.assertIn("access_token", res)
        self.assertNotIn("refresh_token", res)

    def test_falsey_does_not_overwrite_data(self):
        """Same as above, but test for empty lists. Will it ever be an empty list, or can
        we simply check for None values.
        """
        res = parser.parse({"land_masks": []})
        self.assertNotIn("land_masks", res)

    def test_parsing_non_existent_key(self):
        """Try parsing a dictionary with no valid path in it."""
        res = parser.parse({"key_with_no_valid_path": "value"})
        self.assertEqual(res, {})

    def test_parsing_empty_dictionary(self):
        """Explanatory"""
        res = parser.parse({})
        self.assertEqual(res, {})

    def test_dictionary_with_single_valid_update_path(self):
        """Test parsing a dictionary that has one valid key: value path in it and
        ensure that it updates the underlying data dictionary without causing any
        issues or updating keys that werent found."""
        ...

    # Tests for parsing individual fields.

    def test_parse_user_id(self):
        _id = id(object())
        res = parser.parse(
            {
                "game_user": {
                    "user_id": _id,
                },
            }
        )
        self.assertEqual(res["user_id"], _id)

    def test_parse_username(self):
        username = str(uuid.uuid4())
        res = parser.parse(
            {
                "game_user": {
                    "username": username,
                },
            }
        )
        self.assertEqual(res["username"], username)

    def test_parse_access_token(self):
        token = str(uuid.uuid4())
        res = parser.parse(
            {
                "access_token": token,
            }
        )
        self.assertEqual(res["access_token"], token)

    def test_parse_refresh_token(self):
        token = str(uuid.uuid4())
        res = parser.parse(
            {
                "refresh_token": token,
            }
        )
        self.assertEqual(res["refresh_token"], token)

    def test_parse_gold(self):
        gold = random.randint(2**16, 2**32)
        res = parser.parse(
            {
                "bank_account": {
                    "balance": gold,
                },
            }
        )
        self.assertEqual(res["gold"], gold)

    def test_parse_guild_name(self):
        name = str(uuid.uuid4())
        res = parser.parse(
            {
                "guild_info": {
                    "guild_name": name,
                },
            }
        )
        self.assertEqual(res["guild_name"], name)

    def test_parse_guild_id(self):
        id_ = random.randint(2**24, 2**32)
        res = parser.parse(
            {
                "guild_info": {
                    "guild_id": id_,
                },
            }
        )
        self.assertEqual(res["guild_id"], id_)

    def test_parse_null_guild_id(self):
        """This key (and guild_name) will exist if the user is not in a clan, but its value
        will be null. In this context, we care about when the user is not in a clan
        and thus the null is critical for application logic. This null value should
        not be filtered out and should be persisted through to update the internal UserData.
        """
        id_ = None
        res = parser.parse(
            {
                "guild_info": {
                    "guild_id": None,
                },
            }
        )
        self.assertEqual(res["guild_id"], None)

    def test_parse_invalid_guild_id(self):
        """In /poll/regen/, no guild information is (ever) specified,
        but the first key exists in the response always. Make sure this
        doesn't update anything."""
        id_ = None
        res = parser.parse(
            {
                "guild_info": None,
            }
        )
        self.assertNotIn("guild_id", res)
        self.assertNotIn("guild_name", res)
        self.assertNotIn("epic_battle_instance_id", res)

    def test_parse_epic_battle_instance_id(self):
        id_ = random.randint(2**24, 2**32)
        res = parser.parse(
            {
                "guild_info": {
                    "instance_id": id_,
                }
            }
        )
        self.assertEqual(res["epic_battle_instance_id"], id_)

    @requires_tech_tree
    def test_parse_event_items(self):
        res = parser.parse(self.sample_response)
        self.assertEqual(res["event_items"], 0)
        self.sample_response["events_progress"][0]["user_item_count"] = 1738
        res = parser.parse(self.sample_response)
        self.assertEqual(res["event_items"], 1738)

    @requires_tech_tree
    def test_parse_questline_ids(self):
        # TODO: Validate off of a live example.
        res = parser.parse(self.sample_response)
        self.assertIn("questline_ids", res)

    @requires_tech_tree
    def test_parse_collectable_competition_ids(self):
        import copy

        response_copy = copy.deepcopy(self.sample_response)
        response_copy["competition_state"]["competition_progresses"]["846953445"][
            "uncollected_levels"
        ].extend([2, 3])
        res = parser.parse(response_copy)
        self.assertEqual(res["collectable_competition_ids"], {846953445: [2, 3]})
        # If there's no collectable competition ids, expect an empty dictionary.
        res = parser.parse(self.sample_response)
        self.assertEqual(res["collectable_competition_ids"], {})

    def test_parse_legends(self):
        pass

    def test_parse_land_masks_simple(self):
        m = {1: 6, 2: 12, 3: 18, 4: 24, 5: 30}
        res = parser.parse({"user_land": {"land_masks": m}})
        self.assertEqual(res["land_masks"], {1: 6, 2: 12, 3: 18, 4: 24, 5: 30})

    @requires_tech_tree
    def test_parse_land_masks_full(self):
        m = {
            "1": 33554431,
            "2": 32767,
            "3": 33554431,
            "4": 33554431,
            "5": 33554431,
            "6": 1023,
            "7": 16777727,
        }
        res = parser.parse(self.sample_response)
        self.assertEqual(res["land_masks"], m)

    def test_parse_buildings(self):
        buildings = [
            {
                "id": 56,
                "world": 4,
                "location": 128,
                "level": 3,
            },
            {
                "id": 57,
                "world": 4,
                "location": 256,
                "level": 4,
            },
            {
                "id": 57,
                "world": 4,
                "location": 512,
                "level": 7,
            },
            {
                "id": 122,
                "world": 6,
                "location": 1,
                "level": 7,
            },
            {
                "id": 123,
                "world": 6,
                "location": 2,
                "level": 7,
            },
        ]
        b = {"user_buildings": buildings}
        res = parser.parse(b)
        pb = {
            4: {
                128: {
                    "id": 56,
                    "level": 3,
                },
                256: {
                    "id": 57,
                    "level": 4,
                },
                512: {
                    "id": 57,
                    "level": 7,
                },
            },
            6: {
                1: {
                    "id": 122,
                    "level": 7,
                },
                2: {
                    "id": 123,
                    "level": 7,
                },
            },
        }
        self.assertEqual(res["buildings"], pb)

    def test_parse_explored_lands(self):
        mask = 17097123  # 1000001001110000110100011
        r = {"user_land": {"land_masks": {"6": mask}}}
        res = parser.parse(r)
        val = {6: [1, 2, 32, 128, 256, 8192, 16384, 32768, 262144, 16777216]}
        self.assertEqual(res["explored_lands"], val)

    def test_parse_open_lands(self):
        mask = 17097123  # 1000001001110000110100011
        r = {"user_land": {"land_masks": {"6": mask}}}
        buildings = [
            {
                "id": 56,
                "world": 6,
                "location": 1,
                "level": 3,
            },
            {
                "id": 57,
                "world": 6,
                "location": 2,
                "level": 4,
            },
            {
                "id": 57,
                "world": 6,
                "location": 32,
                "level": 7,
            },
            {
                "id": 122,
                "world": 6,
                "location": 8192,
                "level": 7,
            },
            {
                "id": 123,
                "world": 6,
                "location": 262144,
                "level": 7,
            },
        ]
        r["user_buildings"] = buildings
        res = parser.parse(r)
        expected = {6: [128, 256, 16384, 32768, 16777216]}
        self.assertEqual(res["open_lands"], expected)

    def test_parse_showcase(self):
        pass

    def test_parse_banner(self):
        pass

    @requires_tech_tree
    def test_parse_equipment(self):
        # TODO: Important
        r = {
            "user_items": {
                "13": [
                    {
                        "id": 140630,
                        "count": 1,
                        "expire_date": None,
                        "world": 0,
                        "location": 0,
                        "last_modified": 1688972634,
                    },
                    {
                        "id": 562,
                        "count": 1,
                        "expire_date": None,
                        "world": 0,
                        "location": 1,
                        "last_modified": 1695077104,
                    },
                    {
                        "id": 140624,
                        "count": 1,
                        "expire_date": None,
                        "world": 0,
                        "location": 0,
                        "last_modified": 1688207529,
                    },
                    {
                        "id": 619,
                        "count": 1,
                        "expire_date": None,
                        "world": 0,
                        "location": 1,
                        "last_modified": 1689167665,
                    },
                    {
                        "id": 624,
                        "count": 1,
                        "expire_date": None,
                        "world": 0,
                        "location": 1,
                        "last_modified": 1689167665,
                    },
                    {
                        "id": 145095,
                        "count": 2,
                        "expire_date": None,
                        "world": 0,
                        "location": 0,
                        "last_modified": 1695610104,
                    },
                ]
            }
        }
        expected = [562, 619, 624]
        res = parser.parse(r)
        self.assertEqual(res["equipment"], expected)


if __name__ == "__main__":
    unittest.main()
