"""Offline tests for the GitHub contribution calendar adapter."""

import json
import unittest
from datetime import date, timedelta
from http.client import HTTPException
from unittest.mock import patch

from night_city.github import fetch_activity, parse_activity, validate_username


def calendar_response(counts=None, *, start=date(2025, 1, 1), length=366):
    """Use GitHub's Sunday-based weeks, including partial edges."""
    counts = counts or {}
    weeks = []
    for index in range(length):
        current = start + timedelta(days=index)
        if index == 0 or current.weekday() == 6:
            weeks.append({"contributionDays": []})
        weeks[-1]["contributionDays"].append({
            "date": current.isoformat(),
            "contributionCount": counts.get(index, 0),
        })
    calendar = {"totalContributions": sum(counts.values()), "weeks": weeks}
    user = {"login": "Octo-Cat", "contributionsCollection": {"contributionCalendar": calendar}}
    return {"data": {"user": user}}, calendar


class CalendarTests(unittest.TestCase):
    def test_username_contract(self):
        for name in ("a", "A2-3-b", "a" * 39):
            self.assertEqual(validate_username(name), name)
        for name in ("", None, 2, "a" * 40, "-a", "a-", "a--b", "a_b", "x\n", "é", " x", "x/y"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_username(name)

    def test_peak_not_sum_and_full_calendar_total(self):
        # The first four days are outside the 52-lot display window.
        payload, _ = calendar_response({0: 200, 4: 3, 5: 4, 11: 1, 18: 7, 365: 31})
        heights, total = parse_activity(payload, "octo-cat")
        self.assertEqual(heights, [70, 36, 88] + [0] * 48 + [140])
        self.assertEqual(total, 246)

    def test_half_ties_round_up(self):
        payload, _ = calendar_response({4: 1, 365: 15})
        self.assertEqual(parse_activity(payload, "Octo-Cat")[0][0], 43)

    def test_zero_activity_and_discarded_peak(self):
        for counts in ({}, {0: 12}):
            payload, _ = calendar_response(counts)
            self.assertEqual(parse_activity(payload, "Octo-Cat"), ([0] * 52, sum(counts.values())))

    def test_shortest_and_longest_supported_calendar(self):
        for start, length, size in ((date(2024, 1, 7), 364, 52), (date(2024, 1, 6), 366, 54)):
            payload, calendar = calendar_response({length - 1: 1}, start=start, length=length)
            self.assertEqual(len(calendar["weeks"]), size)
            self.assertEqual(parse_activity(payload, "Octo-Cat"), ([0] * 51 + [140], 1))

    def test_partial_graphql_response_unknown_account_and_mismatched_login(self):
        valid, _ = calendar_response()
        for payload in (
            None, [], {}, {"data": None}, {"data": {"user": None}},
            {"data": {"user": {"login": "Octo-Cat"}}},
            {**valid, "errors": [{"message": "private-message"}]},
        ):
            with self.assertRaises(ValueError) as caught:
                parse_activity(payload, "Octo-Cat")
            self.assertNotIn("private-message", str(caught.exception))
        with self.assertRaises(ValueError):
            parse_activity(valid, "somebody-else")

    def test_invalid_counts_and_impossible_total(self):
        for number in (None, -1, True, 0.5, "1", 10**9 + 1):
            for field in ("totalContributions", "contributionCount"):
                payload, calendar = calendar_response()
                obj = calendar if field == "totalContributions" else calendar["weeks"][0]["contributionDays"][0]
                obj[field] = number
                with self.subTest(field=field, value=number), self.assertRaises(ValueError):
                    parse_activity(payload, "Octo-Cat")
        payload, calendar = calendar_response({0: 1, 4: 6, 5: 2})
        calendar["totalContributions"] = 8
        with self.assertRaises(ValueError):
            parse_activity(payload, "Octo-Cat")

    def test_reject_missing_days_weeks_and_invalid_dates(self):
        for mutate in (
            lambda w: w.clear(),
            lambda w: w.__delitem__(slice(0, 2)),
            lambda w: w.pop(5),
            lambda w: w.extend(w[:2]),
            lambda w: w.__setitem__(3, None),
            lambda w: w[0].pop("contributionDays"),
            lambda w: w[5]["contributionDays"].clear(),
            lambda w: w[6]["contributionDays"].pop(),
            lambda w: w[3]["contributionDays"].reverse(),
            lambda w: w[0]["contributionDays"][0].update(date="2025-02-30"),
            lambda w: w[0]["contributionDays"][0].update(date="20250101"),
            lambda w: w[0]["contributionDays"][0].pop("date"),
            lambda w: w[0]["contributionDays"][0].pop("contributionCount"),
            lambda w: w[0]["contributionDays"].append(w[1]["contributionDays"].pop(0)),
        ):
            payload, calendar = calendar_response()
            mutate(calendar["weeks"])
            with self.subTest(line=mutate.__code__.co_firstlineno), self.assertRaises(ValueError):
                parse_activity(payload, "Octo-Cat")


class RequestTests(unittest.TestCase):
    def setUp(self):
        patcher = patch("night_city.github.HTTPSConnection")
        self.client = patcher.start()
        self.addCleanup(patcher.stop)
        self.connection = self.client.return_value
        self.response = self.connection.getresponse.return_value
        self.response.status = 200
        self.response.read.return_value = json.dumps(calendar_response()[0]).encode()

    def test_request_contract(self):
        self.assertEqual(fetch_activity("Octo-Cat", "mock-secret"), ([0] * 52, 0))
        self.client.assert_called_once_with("api.github.com", timeout=15)
        args, kwargs = self.connection.request.call_args
        self.assertEqual(args, ("POST", "/graphql"))
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer mock-secret")
        self.assertEqual(kwargs["headers"]["Content-Type"], "application/json")
        body = json.loads(kwargs["body"])
        self.assertEqual(body["variables"], {"login": "Octo-Cat"})
        query = body["query"]
        self.assertIn("user(login: $login)", query)
        self.assertIn("contributionCalendar", query)
        self.assertNotIn("Octo-Cat", query)
        self.assertNotIn("mock-secret", query)
        self.response.read.assert_called_once_with(256 * 1024 + 1)
        self.connection.close.assert_called_once()

    def test_invalid_input_never_makes_a_request(self):
        for token in ("", "a b", "a\r\nb", "é", "x" * 4097, None):
            with self.assertRaises(ValueError):
                fetch_activity("Octo-Cat", token)
        with self.assertRaises(ValueError):
            fetch_activity("not/valid", "mock-secret")
        self.client.assert_not_called()

    def test_redirect_http_errors_and_transport_failure(self):
        for status in (301, 307, 401, 403, 429, 500):
            self.response.status = status
            with self.assertRaises(RuntimeError):
                fetch_activity("Octo-Cat", "mock-secret")
        self.assertEqual(self.connection.request.call_count, 6)
        self.response.read.assert_not_called()
        for error in (TimeoutError, HTTPException, OSError):
            self.connection.getresponse.side_effect = error("Octo-Cat mock-secret")
            with self.assertRaises(RuntimeError) as caught:
                fetch_activity("Octo-Cat", "mock-secret")
            self.assertNotIn("mock-secret", str(caught.exception))
            self.assertNotIn("Octo-Cat", str(caught.exception))
        self.assertEqual(self.connection.close.call_count, 9)

    def test_malformed_graphql_and_oversize_response(self):
        for raw in (b"\xff", b"mock-secret", b"[" * 2000, b'{"errors":[{"message":"mock-secret"}]}',
                    self.response.read.return_value + b" " * (256 * 1024)):
            self.response.read.return_value = raw
            with self.assertRaises(ValueError) as caught:
                fetch_activity("Octo-Cat", "mock-secret")
            self.assertNotIn("mock-secret", str(caught.exception))
