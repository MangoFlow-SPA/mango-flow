"""OAuth provider implementations.

Generic base class + Google/GitHub specifics.
Pure Python — no external dependency required.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass
class OAuthUserInfo:
    """Normalized user info from an OAuth provider."""
    provider: str
    sub: str  # Provider's user ID
    email: str
    name: str = ""
    avatar: str = ""
    raw: dict[str, Any] = None  # type: ignore


class OAuthProvider:
    """Base OAuth 2.0 provider."""

    name: str = ""
    authorize_url: str = ""
    token_url: str = ""
    userinfo_url: str = ""
    scope: str = ""

    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri

    def get_authorize_url(self, state: str = "") -> str:
        """Build the authorization URL to redirect the user to."""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": self.scope,
        }
        if state:
            params["state"] = state
        return f"{self.authorize_url}?{urlencode(params)}"

    def exchange_code(self, code: str) -> dict[str, Any]:
        """Exchange an auth code for an access token."""
        data = urlencode({
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code",
        }).encode()

        req = Request(
            self.token_url,
            data=data,
            headers={"Accept": "application/json"},
            method="POST",
        )
        with urlopen(req, timeout=10) as response:
            return json.loads(response.read())

    def get_user_info(self, access_token: str) -> OAuthUserInfo:
        """Fetch user profile from the provider's userinfo endpoint."""
        req = Request(
            self.userinfo_url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/json",
            },
        )
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read())
        return self._normalize_user(data)

    def _normalize_user(self, data: dict[str, Any]) -> OAuthUserInfo:
        """Subclass-specific normalization."""
        raise NotImplementedError


class GoogleProvider(OAuthProvider):
    name = "google"
    authorize_url = "https://accounts.google.com/o/oauth2/v2/auth"
    token_url = "https://oauth2.googleapis.com/token"
    userinfo_url = "https://www.googleapis.com/oauth2/v3/userinfo"
    scope = "openid email profile"

    def _normalize_user(self, data: dict[str, Any]) -> OAuthUserInfo:
        return OAuthUserInfo(
            provider="google",
            sub=str(data.get("sub", "")),
            email=data.get("email", ""),
            name=data.get("name", ""),
            avatar=data.get("picture", ""),
            raw=data,
        )


class GitHubProvider(OAuthProvider):
    name = "github"
    authorize_url = "https://github.com/login/oauth/authorize"
    token_url = "https://github.com/login/oauth/access_token"
    userinfo_url = "https://api.github.com/user"
    scope = "read:user user:email"

    def _normalize_user(self, data: dict[str, Any]) -> OAuthUserInfo:
        return OAuthUserInfo(
            provider="github",
            sub=str(data.get("id", "")),
            email=data.get("email", "") or "",
            name=data.get("name", "") or data.get("login", ""),
            avatar=data.get("avatar_url", ""),
            raw=data,
        )


_providers: dict[str, type[OAuthProvider]] = {
    "google": GoogleProvider,
    "github": GitHubProvider,
}


def get_provider(name: str, client_id: str, client_secret: str, redirect_uri: str) -> OAuthProvider:
    """Get an OAuth provider instance by name."""
    cls = _providers.get(name)
    if cls is None:
        raise ValueError(f"Unknown OAuth provider '{name}'. Available: {', '.join(_providers.keys())}")
    return cls(client_id, client_secret, redirect_uri)
