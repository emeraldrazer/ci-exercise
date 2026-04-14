import hashlib
import hmac
import json
import os
import sys
from datetime import datetime, timezone

import requests

SIGNING_SECRET = "hello-there-from-b12"
SUBMIT_URL = "https://b12.io/apply/submission"


def main():
    name = os.environ.get("APPLICANT_NAME")
    email = os.environ.get("APPLICANT_EMAIL")
    resume_link = os.environ.get("RESUME_LINK")
    repository_link = os.environ.get("REPOSITORY_LINK")
    action_run_link = os.environ.get("ACTION_RUN_LINK")

    payload = {
        "action_run_link": action_run_link,
        "email": email,
        "name": name,
        "repository_link": repository_link,
        "resume_link": resume_link,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.") + f"{datetime.now(timezone.utc).microsecond // 1000:03d}Z",
    }

    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    signature = hmac.new(
        SIGNING_SECRET.encode("utf-8"),
        body,
        hashlib.sha256,
    ).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature}",
    }

    response = requests.post(SUBMIT_URL, data=body, headers=headers)

    print(f"status: {response.status_code}")
    print(f"response: {response.text}")

    if response.status_code == 200:
        data = response.json()
        if data.get("success"):
            print(f"\n=== RECEIPT ===\n{data.get('receipt')}\n===============")
        else:
            print("submission failed")
            sys.exit(1)
    else:
        print(f"request failed with status {response.status_code}")
        sys.exit(1)


if __name__ == "__main__":
    main()