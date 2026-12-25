"""Repeatable, non-destructive post-deployment smoke test for TenderLens AI.

Usage (credentials via environment variables only, never hardcoded):
  TENDERLENS_API_BASE=https://api.staging.example.com/api/v1 \\
  TENDERLENS_FRONTEND_URL=https://staging.example.com \\
  TENDERLENS_TEST_EMAIL=smoke@example.com \\
  TENDERLENS_TEST_PASSWORD=... \\
  python scripts/smoke_test.py
"""

import os
import sys
import httpx


def main() -> int:
    api_base = os.environ.get("TENDERLENS_API_BASE", "http://127.0.0.1:8000/api/v1").rstrip("/")
    frontend_url = os.environ.get("TENDERLENS_FRONTEND_URL", "").rstrip("/")
    email = os.environ.get("TENDERLENS_TEST_EMAIL", "")
    password = os.environ.get("TENDERLENS_TEST_PASSWORD", "")

    with httpx.Client(timeout=10.0) as client:
        if frontend_url:
            fe = client.get(frontend_url)
            print(f"GET {frontend_url} -> {fe.status_code}")
            if fe.status_code != 200:
                return 1

        health = client.get(f"{api_base}/health")
        print(f"GET {api_base}/health -> {health.status_code} {health.text}")
        if health.status_code != 200:
            return 1

        unauth = client.get(f"{api_base}/auth/me")
        print(f"GET {api_base}/auth/me (unauthenticated) -> {unauth.status_code}")
        if unauth.status_code != 401:
            return 1

        if email and password:
            login = client.post(
                f"{api_base}/auth/login",
                json={"email": email, "password": password},
            )
            print(f"POST {api_base}/auth/login -> {login.status_code}")
            if login.status_code != 200:
                return 1

            token = login.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            for path in ("/auth/me", "/company/profile", "/tenders"):
                resp = client.get(f"{api_base}{path}", headers=headers)
                print(f"GET {api_base}{path} -> {resp.status_code}")
                if resp.status_code != 200:
                    return 1

            logout = client.post(f"{api_base}/auth/logout", headers=headers)
            print(f"POST {api_base}/auth/logout -> {logout.status_code}")
            if logout.status_code != 200:
                return 1

            after_logout = client.get(f"{api_base}/auth/me", headers=headers)
            print(f"GET {api_base}/auth/me (after logout) -> {after_logout.status_code}")
            if after_logout.status_code != 401:
                return 1

    print("SMOKE TEST PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
