import asyncio
import os
import unittest

from src.bot_tg import config as c
from src.db import DB_f


def _settings():
    needed = ("TEST_PG_HOST", "TEST_PG_PORT", "TEST_PG_USER", "TEST_PG_PASSWORD", "TEST_PG_DB")
    if not all(os.getenv(name) for name in needed):
        return None
    return {
        "host": os.environ["TEST_PG_HOST"],
        "port": os.environ["TEST_PG_PORT"],
        "user": os.environ["TEST_PG_USER"],
        "password": os.environ["TEST_PG_PASSWORD"],
        "database": os.environ["TEST_PG_DB"],
    }


class DatabaseIntegrationTest(unittest.TestCase):
    login = "99990001"
    tg_id = 910000000001
    nick = "unit_test_nick"

    def setUp(self):
        settings = _settings()
        if settings is None:
            self.skipTest("TEST_PG_* is not set")
        self._old = (c.HOST, c.PORT, c.USER, c.PASSWORD, c.DATABASE)
        c.HOST = settings["host"]
        c.PORT = settings["port"]
        c.USER = settings["user"]
        c.PASSWORD = settings["password"]
        c.DATABASE = settings["database"]
        asyncio.run(DB_f.delete_user_by_login(self.login))

    def tearDown(self):
        if not hasattr(self, "_old"):
            return
        asyncio.run(DB_f.delete_user_by_login(self.login))
        c.HOST, c.PORT, c.USER, c.PASSWORD, c.DATABASE = self._old

    def test_payment_by_login_and_nick_then_delete(self):
        async def scenario():
            created = await DB_f.insert_user(self.login, "secret", self.tg_id, self.nick)
            self.assertTrue(created)
            self.assertFalse(await DB_f.insert_user(self.login, "secret", self.tg_id, self.nick))
            self.assertIsNone(await DB_f.user_info(self.tg_id))

            self.assertTrue(await DB_f.update_info(self.login))
            paid = await DB_f.user_info(self.tg_id)
            self.assertEqual(paid["username"], self.login)
            self.assertEqual(paid["tg_name"], self.nick)

            self.assertTrue(await DB_f.update_payment_by_nick("@" + self.nick.upper()))
            listed = await DB_f.list_users()
            self.assertTrue(any(row["username"] == self.login for row in listed))

            self.assertTrue(await DB_f.delete_user_by_nick("@" + self.nick))
            self.assertIsNone(await DB_f.user_info(self.tg_id))

            await DB_f.insert_user(self.login, "secret", self.tg_id, self.nick)
            self.assertTrue(await DB_f.delete_user_by_login(" " + self.login + " "))
            self.assertFalse(await DB_f.delete_user_by_login(self.login))

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
