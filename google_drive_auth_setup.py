"""One-time local OAuth setup for Shubhvastra Google Drive backup.

Run: python google_drive_auth_setup.py path/to/client_secret_xxxxx.json
It opens a Google sign-in page and prints the Streamlit secrets values.
"""
import json
import sys
from pathlib import Path


def main():
    if len(sys.argv) > 1:
        secret_file = Path(sys.argv[1]).expanduser()
    else:
        secret_file = Path(input("Google OAuth client JSON file path: ").strip().strip('"')).expanduser()
    if not secret_file.is_file():
        raise SystemExit(f"File not found: {secret_file}")

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        raise SystemExit("Install dependencies first: pip install google-auth-oauthlib google-api-python-client")

    scopes = ["https://www.googleapis.com/auth/drive.file"]
    flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), scopes=scopes)
    credentials = flow.run_local_server(port=0, prompt="consent", access_type="offline")

    # Extract OAuth app credentials from either Desktop or Web client JSON.
    raw = json.loads(secret_file.read_text(encoding="utf-8"))
    app = raw.get("installed") or raw.get("web") or {}
    values = {
        "client_id": app.get("client_id", credentials.client_id),
        "client_secret": app.get("client_secret", credentials.client_secret),
        "refresh_token": credentials.refresh_token,
        "token_uri": app.get("token_uri", "https://oauth2.googleapis.com/token"),
    }
    if not values["refresh_token"]:
        raise SystemExit("Google એ refresh token આપ્યો નથી. OAuth consent ફરી ચલાવો અને prompt=consent મંજૂર કરો.")

    print("\n--- Copy this into Streamlit Cloud > App settings > Secrets ---\n")
    print("[gdrive]")
    for key, value in values.items():
        print(f'{key} = "{value}"')
    print("\nઆ values ગુપ્ત રાખો. GitHub અથવા કોઈ public chat માં share ન કરો.")


if __name__ == "__main__":
    main()
