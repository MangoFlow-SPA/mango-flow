"""OAuth 2.0 flow helpers for MangoFlow.

Currently supports the OAuth 2.0 authorization code flow for:
- Google
- GitHub
- Generic OIDC providers

No external dependency. Uses urllib + json for HTTP.
"""

from mangoflow.core.auth.oauth.providers import (
    OAuthProvider,
    GoogleProvider,
    GitHubProvider,
    get_provider,
)

__all__ = ["OAuthProvider", "GoogleProvider", "GitHubProvider", "get_provider"]
