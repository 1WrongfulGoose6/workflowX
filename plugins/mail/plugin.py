import base64
from datetime import datetime, timedelta, timedelta, timezone, timezone
from pathlib import Path

import requests

# Adjust this import to wherever your MSAL get_token(scopes) -> str function lives.
from plugins.microsoftAuth.auth import get_token

GRAPH = "https://graph.microsoft.com/v1.0"
SCOPES = ["Mail.Read"]


class EmailPlugin:
    """Input plugin: fetch emails via Microsoft Graph and save matching attachments."""

    def __init__(self, config):
        self.config = config

        self.mailbox = config.get("mailbox", "inbox")
        self.download_dir = Path(config.get("download_dir", "./downloads"))
        self.extensions = [e.lower() for e in config.get("extensions", [".csv"])]
        self.max_messages = config.get("max_messages", 10)
        self.days_back = config.get("days_back", 30)   # <-- add this line here

        self.session = None
        self.saved_files = []
        self.session = None
        self.saved_files = []

    def validate(self):
        """Check config before doing any work."""
        if self.max_messages < 1:
            raise ValueError("max_messages must be at least 1")
        if not self.extensions:
            raise ValueError("extensions must not be empty")

    def _connect(self):
        """Get a token and set up a session that sends it with every request."""
        token = get_token(SCOPES)
        self.session = requests.Session()
        self.session.headers.update({"Authorization": f"Bearer {token}"})

    def _get_messages(self):
        """Return messages with attachments from the last N days, newest first."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=self.days_back)
        cutoff_str = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")

        url = f"{GRAPH}/me/mailFolders/{self.mailbox}/messages"
        params = {
             # receivedDateTime must come first in the filter because it's also in $orderby
             "$filter": f"receivedDateTime ge {cutoff_str} and hasAttachments eq true",
             "$orderby": "receivedDateTime desc",
             "$top": self.max_messages,
             "$select": "id,subject,from,receivedDateTime",
         }
        response = self.session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json().get("value", [])

    def _get_attachments(self, message_id):
        url = f"{GRAPH}/me/messages/{message_id}/attachments"
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        return response.json().get("value", [])

    def _save_attachment(self, attachment, message_id):
        """Decode one file attachment and write it to download_dir."""
        # Path(...).name strips any folder parts, so a malicious filename can't escape download_dir
        name = Path(attachment["name"]).name
        target = self.download_dir / name
        if target.exists():
            # avoid overwriting an earlier file with the same name
            target = self.download_dir / f"{message_id[-8:]}_{name}"

        target.write_bytes(base64.b64decode(attachment["contentBytes"]))
        return target

    def run(self, _input=None):
        """Fetch attachments and return a list of saved file paths."""
        self.validate()
        self._connect()
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.saved_files = []

        for message in self._get_messages():
            print("MESSAGE:", message["subject"])
            for attachment in self._get_attachments(message["id"]):
                print(" ATTACHMENT:", attachment["name"], attachment.get("@odata.type"))
                # only real file attachments have contentBytes (skip embedded emails, links)
                if attachment.get("@odata.type") != "#microsoft.graph.fileAttachment":
                    continue
                if Path(attachment["name"]).suffix.lower() not in self.extensions:
                    continue
                self.saved_files.append(self._save_attachment(attachment, message["id"]))

        return self.saved_files

    def cleanup(self):
        if self.session:
            self.session.close()
            self.session = None


if __name__ == "__main__":
    test_config = {
        "mailbox": "inbox",
        "download_dir": "./downloads",
        "extensions": [".csv"],
        "max_messages": 5,
    }

    plugin = EmailPlugin(test_config)
    try:
        files = plugin.run()
        print(f"Saved {len(files)} file(s):")
        for f in files:
            print(f"  {f}")
    finally:
        plugin.cleanup()