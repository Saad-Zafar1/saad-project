import concurrent.futures
import http.cookiejar
import json
import os
import unittest
import urllib.error
import urllib.request
import uuid
from datetime import date, timedelta

BASE = os.getenv("CAMPUSBOOK_URL", "http://127.0.0.1:8080")


class Browser:
    def __init__(self):
        self.client = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        )

    def api(self, path, body=None):
        kwargs = {} if body is None else {
            "data": json.dumps(body).encode(), "headers": {"Content-Type": "application/json"}
        }
        request = urllib.request.Request(f"{BASE}/api/{path}", **kwargs)
        try:
            with self.client.open(request, timeout=12) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            with error:
                return error.code, json.load(error)


class CampusBookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.student, cls.admin = Browser(), Browser()
        for client, user, default in (
            (cls.student, "student", "LocalStudent!42"), (cls.admin, "admin", "LocalAdmin!42")
        ):
            status, reply = client.api("login", {
                "username": user, "password": os.getenv(f"{user.upper()}_PASSWORD", default)
            })
            if status != 200:
                raise RuntimeError(f"Could not sign in as {user}: {reply}")
        today = date.fromisoformat(cls.student.api("me")[1]["today"])
        cls.day = str(today + timedelta(days=1))

    def booking(self, client, hour, resources, status=201, **extra):
        result, response = client.api("bookings", {
            "day": self.day, "hour": hour, "resources": resources, **extra
        })
        self.assertEqual(result, status, response)
        if result == 201:
            self.addCleanup(client.api, f"bookings/{response['id']}/cancel", {})
        return response

    def test_health_and_permissions(self):
        anon = Browser()
        self.assertEqual(anon.api("health"), (200, {"status": "ok"}))
        self.assertEqual(anon.api("bookings")[0], 401)
        self.assertEqual(anon.api("login", {"username": "student", "password": "wrong"})[0], 401)
        self.assertEqual(self.student.api("admin/requests")[0], 403)
        self.assertEqual(self.admin.api("me")[1]["role"], "admin")
        status, calendar = self.student.api(f"calendar?day={self.day}")
        self.assertEqual(status, 200)
        self.assertEqual(len(calendar["resources"]), 6)

    def test_validation(self):
        self.booking(self.student, 8, [1], status=422)
        self.booking(self.student, 9, [99], status=422)
        self.booking(self.student, 9, [1, 1], status=422)
        self.booking(self.student, 9, [1], status=422, maximum=[0, 0, 0])
        self.assertEqual(self.student.api("bookings/xyz/cancel", {})[0], 422)
        self.assertEqual(self.student.api("notices", {"title": " ", "body": " "})[0], 422)

    def test_concurrent_grant_and_waitlist_promotion(self):
        with concurrent.futures.ThreadPoolExecutor(2) as executor:
            futures = [executor.submit(self.booking, client, 10, [1])
                       for client in (self.student, self.admin)]
            records = [future.result() for future in futures]
        self.assertCountEqual([row["state"] for row in records], ["confirmed", "waitlisted"])
        winner = next(i for i, row in enumerate(records) if row["state"] == "confirmed")
        clients = [self.student, self.admin]
        winning, waiting = records[winner], records[1 - winner]
        self.assertEqual(clients[1 - winner].api(f"bookings/{winning['id']}/cancel", {})[0], 404)
        self.assertEqual(clients[winner].api(f"bookings/{winning['id']}/cancel", {})[0], 200)
        history = clients[1 - winner].api("bookings")[1]
        self.assertEqual(next(row["state"] for row in history if row["id"] == waiting["id"]),
                         "confirmed")

    def test_safety_algorithm_and_approval(self):
        first = self.booking(self.student, 11, [1], maximum=[1, 2, 0])
        self.assertEqual(first["state"], "confirmed")
        rejected = self.booking(self.admin, 11, [3], status=409, maximum=[2, 1, 0], waitlist=False)
        self.assertIn("unsafe allocation", rejected["detail"])
        pending = self.booking(self.student, 12, [2])
        self.assertEqual(pending["state"], "pending")
        endpoint = f"admin/requests/{pending['id']}"
        self.assertEqual(self.student.api(endpoint, {"action": "approve"})[0], 403)
        self.assertEqual(self.admin.api(endpoint, {"action": "approve"})[1]["state"], "confirmed")
        another = self.booking(self.student, 13, [2, 4])
        self.assertEqual(self.admin.api(f"admin/requests/{another['id']}", {"action": "reject"})[1]
                         ["state"], "rejected")

    def test_noticeboard_and_duplicate_title(self):
        notice = {"title": f"API check {uuid.uuid4()}", "body": "Working noticeboard."}
        self.assertEqual(self.student.api("notices", notice)[0], 201)
        self.assertEqual(self.student.api("notices", notice)[0], 409)
        self.assertTrue(any(row["title"] == notice["title"] for row in self.admin.api("notices")[1]))


if __name__ == "__main__":
    unittest.main()
