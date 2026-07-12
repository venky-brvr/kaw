# ruff: noqa
# type: ignore
import unittest
import tempfile
import os
from os.path import dirname, join

from kaw import AccountPool, Pool, User
from kaw.config.base import Singleton


class TestPool(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = join(dirname(__file__), "example.account.json")
        cls.context = join(dirname(__file__), "example.auth.context.yaml")
        cls.config_yaml = join(dirname(__file__), "example.account.yaml")
        cls.pool = Pool(cls.config, cls.context)
        cls.pool.load()
        cls.accountpool = AccountPool(cls.config, cls.context)
        cls.accountpool.load()

    def setUp(self):
        # Clear the Singleton cache.
        Singleton._instances = {}

    def test_pool_init(self):
        pool = Pool(self.config, self.context)

    def test_empty_context_file(self):
        with tempfile.NamedTemporaryFile(delete=False, mode="w", suffix=".yaml") as f:
            temp_file_path = f.name
        os.chmod(temp_file_path, 0o777)
        with self.assertRaises(ValueError):
            pool = Pool(config_path=self.config, context_path=temp_file_path)
        os.remove(temp_file_path)

    def test_empty_config_file(self):
        with tempfile.NamedTemporaryFile(delete=False, mode="w", suffix=".json") as f:
            temp_file_path = f.name
        os.chmod(temp_file_path, 0o777)
        with self.assertRaises(ValueError):
            pool = Pool(config_path=temp_file_path, context_path=self.context)
        os.remove(temp_file_path)

    def test_pool_iter(self):
        for a in self.accountpool:
            self.assertIsInstance(a, User)

    def test_pool_len(self):
        self.assertEqual(len(self.pool), 3)

    def test_pool_bool(self):
        self.assertTrue(self.pool)

    def test_getitem(self):
        self.assertIsInstance(self.accountpool[0], User)

    def test_account_pool_init(self):
        pool = AccountPool(config_path=self.config, context_path=self.context)
        pool.load()
        self.assertTrue(len(pool) > 0)
        for account in pool:
            self.assertIsInstance(account, User)

    def test_account_pool_iter(self):
        for a in self.accountpool:
            self.assertIsInstance(a, User)

    def test_account_pool_len(self):
        self.assertEqual(len(self.accountpool), 3)

    def test_account_pool_bool(self):
        self.assertTrue(self.accountpool)

    def test_account_pool_getitem(self):
        self.assertIsInstance(self.accountpool[0], User)

    def test_account_pool_query(self):
        pool = AccountPool(config_path=self.config, context_path=self.context)
        pool.load()
        r = pool.query("email", "teansrisotto1@verizonmail.ca")
        self.assertEqual(r[0].email, "teansrisotto1@verizonmail.ca")

    def test_account_pool_query_data(self):
        pool = AccountPool(config_path=self.config, context_path=self.context)
        pool.load()
        # Insert some arbitrary data.
        for i in range(3):
            pool[i].data.gold = i + 1
        r = pool.query_data("gold", 1)
        self.assertEqual(r[0], pool[0])
        self.assertEqual(len(r), 1)

    def test_account_pool_query_data_multiple_matches(self):
        r = self.accountpool.query_data("home_guild_name", "Knights in Pyjamas")
        self.assertEqual(len(r), 2)
        expected = ["teansrisotto1@verizonmail.ca", "exampleuser3@verizonmail.ca"]
        self.assertTrue(all((x.email in expected for x in r)))

    def test_account_pool_sort(self):
        r = self.accountpool.sort("newsfeed_last_viewed")
        last = r[0]
        for x in r:
            self.assertTrue(
                x.data.newsfeed_last_viewed >= last.data.newsfeed_last_viewed
            )
            last = x

    def test_account_pool_group(self):
        pass

    def test_account_pool_find(self):
        targ = "teansrisotto1@verizonmail.ca"
        r = self.accountpool.find(targ)
        self.assertEqual(r.email, targ)

    def test_from_json(self):
        pool = Pool.from_json(self.config, self.context)

    def test_from_yaml(self):
        pool = Pool.from_yaml(self.config_yaml, self.context)


if __name__ == "__main__":
    unittest.main()
