"""Minimal hosted OAuth callback for connecting the channel owner."""
from __future__ import annotations

import os
from flask import Flask, redirect, request, session, jsonify
from google_auth_oauthlib.flow import Flow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/youtube.readonly",
]
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "replace-this-before-deploy")
app.config.update(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


def make_flow(state=None):
    client = {
        "web": {
            "client_id": os.environ["GOOGLE_CLIENT_ID"],
            "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [os.environ["GOOGLE_REDIRECT_URI"]],
        }
    }
    flow = Flow.from_client_config(client, scopes=SCOPES, state=state)
    flow.redirect_uri = os.environ["GOOGLE_REDIRECT_URI"]
    return flow


@app.get("/")
def home():
    return jsonify({"service": "YouTube Shorts Studio OAuth", "status": "ready",
                    "connected": bool(session.get("credentials")),
                    "publishing_enabled": False})


@app.get("/connect")
def connect():
    flow = make_flow()
    url, state = flow.authorization_url(
        access_type="offline", include_granted_scopes="true", prompt="consent"
    )
    session["oauth_state"] = state
    return redirect(url)


@app.get("/oauth2/callback")
def callback():
    state = session.get("oauth_state")
    if not state or request.args.get("state") != state:
        return "OAuth state verification failed. Restart /connect.", 400
    flow = make_flow(state)
    flow.fetch_token(authorization_response=request.url)
    creds = flow.credentials
    # Store credentials in server-side secret storage in production; session storage is intentionally
    # not used for refresh tokens. This starter only confirms OAuth and requires secure persistence
    # to be configured before upload/analytics features can run.
    session["oauth_connected"] = True
    session["oauth_expiry"] = creds.expiry.isoformat() if creds.expiry else None
    return jsonify({"connected": True,
                    "message": "Google authorization completed. Configure secure token persistence before enabling uploads.",
                    "refresh_token_received": bool(creds.refresh_token),
                    "publishing_enabled": False})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
