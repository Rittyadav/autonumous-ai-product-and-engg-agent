import unittest
from service import ledger, route


class Contract(unittest.TestCase):
    def setUp(self):
        self.db = ledger()
        self.addCleanup(self.db.close)

    def test_total(self):
        self.assertEqual(route("/collections", self.db, [])["settled"], 10000)

    def test_empty(self):
        self.db.execute("DELETE FROM payments")
        self.assertEqual(route("/collections", self.db, [])["settled"], 0)

    def test_net(self):
        self.assertEqual(route("/net", self.db, [])["net"], 9400)

    def test_call_boundary(self):
        self.assertFalse(route("/calls", self.db, [])["allowed"])
        self.assertTrue(route("/calls", self.db, [], hour=18)["allowed"])
