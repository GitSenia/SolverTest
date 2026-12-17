import unittest

from src.bot_tg.rules import ADMIN_IDS, is_admin, is_valid_login
from src.db.DB_f import _nick


class LoginRulesTest(unittest.TestCase):
    def test_eight_digits_are_valid(self):
        self.assertTrue(is_valid_login("42850065"))
        self.assertTrue(is_valid_login(" 42850065 "))

    def test_other_logins_are_rejected(self):
        for login in ("1234567", "123456789", "/admin", "4285006a", "", "4285 065"):
            with self.subTest(login=login):
                self.assertFalse(is_valid_login(login))


class AdminRulesTest(unittest.TestCase):
    def test_only_two_ids_are_admins(self):
        self.assertEqual(len(ADMIN_IDS), 2)
        for admin_id in ADMIN_IDS:
            self.assertTrue(is_admin(admin_id))
        self.assertFalse(is_admin(1))
        self.assertFalse(is_admin(ADMIN_IDS[0] + 1))


class NickRulesTest(unittest.TestCase):
    def test_at_sign_and_spaces_are_removed(self):
        self.assertEqual(_nick("@dharrisss"), "dharrisss")
        self.assertEqual(_nick(" dharrisss "), "dharrisss")
        self.assertEqual(_nick("dharrisss"), "dharrisss")


if __name__ == "__main__":
    unittest.main()
