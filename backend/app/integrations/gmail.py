from __future__ import annotations
import base64
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from app.config import settings

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

def get_auth_url() -> str:
    flow = Flow.from_client_config({"web": {"client_id": settings.GMAIL_CLIENT_ID, "client_secret": settings.GMAIL_CLIENT_SECRET, "auth_uri": "https://accounts.google.com/o/oauth2/auth", "token_uri": "https://oauth2.googleapis.com/token", "redirect_uris": [settings.GMAIL_REDIRECT_URI]}}, scopes=SCOPES)
    url, _ = flow.authorization_url(access_type="offline", include_granted_scopes="true")
    return url

def exchange_code(code: str) -> None:
    flow = Flow.from_client_config({"web": {"client_id": settings.GMAIL_CLIENT_ID, "client_secret": settings.GMAIL_CLIENT_SECRET, "auth_uri": "https://accounts.google.com/o/oauth2/auth", "token_uri": "https://oauth2.googleapis.com/token", "redirect_uris": [settings.GMAIL_REDIRECT_URI]}}, scopes=SCOPES)
    flow.fetch_token(code=code)
    with open(settings.GMAIL_TOKEN_PATH, "w") as f: f.write(flow.credentials.to_json())

def _load_creds() -> Credentials: return Credentials.from_authorized_user_file(settings.GMAIL_TOKEN_PATH, SCOPES)

def send_email(to: str, subject: str, body: str) -> str:
    creds = _load_creds()
    service = build("gmail", "v1", credentials=creds)
    full_body = body + "\n\n--\nTo unsubscribe from future messages, reply with UNSUBSCRIBE."
    msg = EmailMessage()
    msg["To"], msg["Subject"] = to, subject
    msg.set_content(full_body)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    result = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    return result.get("id", "")