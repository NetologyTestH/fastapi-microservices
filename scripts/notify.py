#!/usr/bin/env python
"""Send pipeline status notification.

Supports Slack webhook and SMTP email. If neither is configured, just logs.
"""
import os
import smtplib
import ssl
import sys


def main() -> None:
    slack_url = os.environ.get("SLACK_WEBHOOK_URL", "").strip()
    email_user = os.environ.get("EMAIL_SMTP_USER", "").strip()
    email_pass = os.environ.get("EMAIL_SMTP_PASS", "").strip()
    email_to = os.environ.get("EMAIL_TO", "").strip()
    email_from = os.environ.get("EMAIL_FROM", "").strip() or email_user
    status = os.environ.get("STATUS", "unknown")
    repo = os.environ.get("REPO", "unknown")
    branch = os.environ.get("BRANCH", "unknown")

    if slack_url:
        import urllib.request
        import json
        payload = {"text": f"Pipeline 'CI' on {repo} (branch {branch}): {status}"}
        req = urllib.request.Request(
            slack_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            print(f"Slack notified (HTTP {r.status})")
        return

    if email_user and email_pass and email_to:
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Pipeline CI on {repo}: {status}"
        msg["From"] = email_from
        msg["To"] = email_to
        body = f"Pipeline 'CI' on {repo} (branch {branch}) finished with status: {status}"
        msg.attach(MIMEText(body, "plain", "utf-8"))
        ctx = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx) as s:
            s.login(email_user, email_pass)
            s.send_message(msg)
        print("Email notified")
        return

    print(f"No notifications configured; pipeline status: {status}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Notification failed (non-fatal): {e}", file=sys.stderr)
        sys.exit(0)
