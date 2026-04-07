"""Tests for the Auth Enterprise sprint: JWT, MFA TOTP, OAuth."""

import json
import time

import pytest
from django.test import RequestFactory


# ── JWT Tokens ──


class TestJWTTokens:
    def setup_method(self):
        from mangoflow.core.auth.jwt.tokens import clear_revoked
        clear_revoked()

    def test_create_and_decode_access_token(self, settings):
        settings.SECRET_KEY = "test-secret-key-for-jwt"
        from mangoflow.core.auth.jwt.tokens import create_access_token, decode_token

        token = create_access_token(user_id=42)
        payload = decode_token(token)

        assert payload["sub"] == "42"
        assert payload["type"] == "access"
        assert "exp" in payload

    def test_refresh_token_longer_lifetime(self, settings):
        settings.SECRET_KEY = "test-secret-key-for-jwt"
        from mangoflow.core.auth.jwt.tokens import create_access_token, create_refresh_token, decode_token

        access = decode_token(create_access_token(1))
        refresh = decode_token(create_refresh_token(1))

        assert refresh["exp"] > access["exp"]
        assert refresh["type"] == "refresh"

    def test_invalid_signature(self, settings):
        settings.SECRET_KEY = "test-secret-key-for-jwt"
        from mangoflow.core.auth.jwt.tokens import create_access_token, decode_token, JWTError

        token = create_access_token(1)
        # Tamper with signature
        parts = token.split(".")
        bad_token = f"{parts[0]}.{parts[1]}.aGVsbG8"

        with pytest.raises(JWTError, match="signature"):
            decode_token(bad_token)

    def test_expired_token(self, settings):
        settings.SECRET_KEY = "test-secret-key-for-jwt"
        from mangoflow.core.auth.jwt.tokens import create_access_token, decode_token, JWTError

        token = create_access_token(1, lifetime=-1)
        with pytest.raises(JWTError, match="expired"):
            decode_token(token)

    def test_revoke_token(self, settings):
        settings.SECRET_KEY = "test-secret-key-for-jwt"
        from mangoflow.core.auth.jwt.tokens import (
            create_access_token, revoke_token, verify_token, is_revoked,
        )

        token = create_access_token(1)
        assert verify_token(token) is not None

        revoke_token(token)
        assert is_revoked(token) is True
        assert verify_token(token) is None

    def test_extra_claims(self, settings):
        settings.SECRET_KEY = "test-secret-key-for-jwt"
        from mangoflow.core.auth.jwt.tokens import create_access_token, decode_token

        token = create_access_token(1, role="admin", email="user@example.com")
        payload = decode_token(token)
        assert payload["role"] == "admin"
        assert payload["email"] == "user@example.com"


# ── JWT Endpoints ──


@pytest.mark.django_db
class TestJWTEndpoints:
    def test_token_endpoint_invalid_credentials(self, settings):
        settings.SECRET_KEY = "test-secret-key"
        from mangoflow.core.auth.jwt.views import jwt_token

        rf = RequestFactory()
        request = rf.post(
            "/api/auth/token",
            json.dumps({"email": "x", "password": "y"}),
            content_type="application/json",
        )
        response = jwt_token(request)
        assert response.status_code == 401

    def test_refresh_endpoint(self, settings):
        settings.SECRET_KEY = "test-secret-key"
        from mangoflow.core.auth.jwt.tokens import create_refresh_token
        from mangoflow.core.auth.jwt.views import jwt_refresh

        refresh = create_refresh_token(1)
        rf = RequestFactory()
        request = rf.post(
            "/api/auth/token/refresh",
            json.dumps({"refresh": refresh}),
            content_type="application/json",
        )
        response = jwt_refresh(request)
        assert response.status_code == 200
        data = json.loads(response.content)
        assert "access" in data

    def test_verify_endpoint(self, settings):
        settings.SECRET_KEY = "test-secret-key"
        from mangoflow.core.auth.jwt.tokens import create_access_token
        from mangoflow.core.auth.jwt.views import jwt_verify

        token = create_access_token(1)
        rf = RequestFactory()
        request = rf.post(
            "/api/auth/token/verify",
            json.dumps({"token": token}),
            content_type="application/json",
        )
        response = jwt_verify(request)
        assert response.status_code == 200
        assert json.loads(response.content)["valid"] is True


# ── TOTP MFA ──


class TestTOTP:
    def test_generate_secret(self):
        from mangoflow.core.auth.mfa import generate_secret

        s1 = generate_secret()
        s2 = generate_secret()
        assert s1 != s2
        assert len(s1) >= 16

    def test_get_totp_returns_6_digits(self):
        from mangoflow.core.auth.mfa import generate_secret, get_totp

        secret = generate_secret()
        code = get_totp(secret)
        assert len(code) == 6
        assert code.isdigit()

    def test_verify_correct_code(self):
        from mangoflow.core.auth.mfa import generate_secret, get_totp, verify_totp

        secret = generate_secret()
        code = get_totp(secret)
        assert verify_totp(secret, code) is True

    def test_verify_wrong_code(self):
        from mangoflow.core.auth.mfa import generate_secret, verify_totp

        secret = generate_secret()
        assert verify_totp(secret, "000000") is False

    def test_verify_within_window(self):
        from mangoflow.core.auth.mfa import generate_secret, get_totp, verify_totp

        secret = generate_secret()
        # Get a code from 30s ago
        code = get_totp(secret, t=int(time.time()) - 30)
        # Should still verify within window=1
        assert verify_totp(secret, code, window=1) is True

    def test_qr_uri(self):
        from mangoflow.core.auth.mfa import get_qr_uri

        uri = get_qr_uri("ABCDEF234567", "user@example.com", "MyApp")
        assert uri.startswith("otpauth://totp/")
        assert "ABCDEF234567" in uri
        assert "MyApp" in uri

    def test_recovery_codes(self):
        from mangoflow.core.auth.mfa import generate_recovery_codes

        codes = generate_recovery_codes(count=10)
        assert len(codes) == 10
        # All unique
        assert len(set(codes)) == 10
        # Format XXXX-XXXX-XXXX
        for code in codes:
            assert len(code) == 14
            assert code.count("-") == 2


# ── OAuth Providers ──


class TestOAuthProviders:
    def test_google_provider(self):
        from mangoflow.core.auth.oauth import GoogleProvider

        provider = GoogleProvider("client-id", "client-secret", "https://app.com/callback")
        url = provider.get_authorize_url(state="abc123")

        assert "accounts.google.com" in url
        assert "client_id=client-id" in url
        assert "state=abc123" in url
        assert "openid" in url

    def test_github_provider(self):
        from mangoflow.core.auth.oauth import GitHubProvider

        provider = GitHubProvider("client-id", "client-secret", "https://app.com/callback")
        url = provider.get_authorize_url()

        assert "github.com/login/oauth" in url
        assert "client_id=client-id" in url

    def test_get_provider_factory(self):
        from mangoflow.core.auth.oauth import get_provider, GoogleProvider

        provider = get_provider("google", "id", "secret", "https://app.com/cb")
        assert isinstance(provider, GoogleProvider)

    def test_get_provider_unknown(self):
        from mangoflow.core.auth.oauth import get_provider

        with pytest.raises(ValueError, match="Unknown"):
            get_provider("nonexistent", "id", "secret", "https://app.com/cb")

    def test_normalize_google_user(self):
        from mangoflow.core.auth.oauth import GoogleProvider

        provider = GoogleProvider("id", "secret", "https://app.com/cb")
        user = provider._normalize_user({
            "sub": "12345",
            "email": "test@example.com",
            "name": "Test User",
            "picture": "https://example.com/avatar.jpg",
        })

        assert user.provider == "google"
        assert user.sub == "12345"
        assert user.email == "test@example.com"
        assert user.avatar == "https://example.com/avatar.jpg"


# ── Config ──


class TestAuthConfig:
    def test_jwt_settings_in_config(self):
        from mangoflow.conf.config import Config

        config = Config(auth=Config.Auth(
            jwt_access_lifetime=600,
            jwt_refresh_lifetime=86400,
        ))
        assert config.auth.jwt_access_lifetime == 600
        assert config.auth.jwt_refresh_lifetime == 86400

    def test_auth_required_default(self):
        from mangoflow.conf.config import Config

        config = Config(auth=Config.Auth(auth_required_default=True))
        assert config.auth.auth_required_default is True
