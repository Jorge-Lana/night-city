"""Read GitHub's contributions calendar and map it to the 52 city lots."""

import json
import math
import re
from contextlib import closing
from datetime import date
from http.client import HTTPException, HTTPSConnection

_QUERY = """
query NightCity($login: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""
_MAX_BYTES = 256 * 1024
_WEEKS = 52


def validate_username(username: str) -> str:
    """Accept a GitHub user login, preserving its spelling for display."""
    if (not isinstance(username, str) or not 1 <= len(username) <= 39
            or not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", username)):
        raise ValueError("Invalid GitHub username")
    return username


def _count(value: int) -> int:
    if type(value) is not int or not 0 <= value <= 10**9:
        raise ValueError("Invalid contribution count")
    return value


def _weekly_peaks(weeks: list, total: int) -> list[int]:
    # The default one-year calendar can span up to 54 calendar weeks.
    if not isinstance(weeks, list) or not _WEEKS <= len(weeks) <= 54:
        raise ValueError("Incomplete calendar")
    previous = None
    observed = 0
    peaks = []
    for week in weeks:
        days = week["contributionDays"]
        if not isinstance(days, list) or not 1 <= len(days) <= 7:
            raise ValueError("Invalid week")
        peak = 0
        for offset, day in enumerate(days):
            stamp = day["date"]
            current = date.fromisoformat(stamp)
            if stamp != current.isoformat():
                raise ValueError("Invalid date")
            if previous is not None:
                if (current - previous).days != 1 or (offset == 0) != (current.weekday() == 6):
                    raise ValueError("Nonconsecutive calendar or invalid week boundary")
            previous = current
            count = _count(day["contributionCount"])
            observed += count
            peak = max(peak, count)
        peaks.append(peak)
    if observed > total:
        raise ValueError("Inconsistent calendar total")
    return peaks[-_WEEKS:]


def parse_activity(payload: dict, username: str) -> tuple[list[int], int]:
    """Normalize daily peaks within the latest 52 weeks, retaining the full total."""
    username = validate_username(username)
    if not isinstance(payload, dict) or "errors" in payload:
        raise ValueError("GitHub GraphQL did not return a complete response")
    try:
        user = payload["data"]["user"]
        if validate_username(user["login"]).lower() != username.lower():
            raise ValueError("Unexpected account")
        calendar = user["contributionsCollection"]["contributionCalendar"]
        total = _count(calendar["totalContributions"])
        peaks = _weekly_peaks(calendar["weeks"], total)
    except (KeyError, TypeError, ValueError):
        raise ValueError("Invalid GitHub contribution calendar") from None

    maximum = max(peaks)
    if maximum == 0:
        return peaks, total
    # Match JavaScript Math.round for nonnegative heights, including half ties.
    scale = math.log1p(maximum)
    heights = [
        math.floor(10 + 130 * math.log1p(peak) / scale + 0.5) if peak else 0
        for peak in peaks
    ]
    return heights, total


def fetch_activity(username: str, token: str) -> tuple[list[int], int]:
    """Request only the public identity and calendar. Never follow redirects."""
    username = validate_username(username)
    if not isinstance(token, str) or not re.fullmatch(r"[\x21-\x7e]{1,4096}", token):
        raise ValueError("Invalid GitHub token")
    body = json.dumps({"query": _QUERY, "variables": {"login": username}}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "night-city",
    }
    try:
        # HTTPSConnection never follows Location headers, even on the same host.
        with closing(HTTPSConnection("api.github.com", timeout=15)) as connection:
            connection.request("POST", "/graphql", body=body, headers=headers)
            response = connection.getresponse()
            if response.status != 200:
                raise RuntimeError("GitHub GraphQL request was unsuccessful")
            raw = response.read(_MAX_BYTES + 1)
    except (OSError, HTTPException, ValueError):
        raise RuntimeError("Could not read GitHub GraphQL response") from None
    if len(raw) > _MAX_BYTES:
        raise ValueError("GitHub GraphQL response exceeds size limit")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        raise ValueError("Invalid GitHub GraphQL JSON response") from None
    return parse_activity(payload, username)
