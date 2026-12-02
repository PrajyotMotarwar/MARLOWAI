"""User authentication, session tokens, and GitHub link connection service."""

import base64
import hashlib
import hmac
import json
import logging
import re
import secrets
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import httpx
from sqlalchemy import or_, select

from marlow.config import settings
from marlow.core.database import UserRecord, async_session_factory, init_db

logger = logging.getLogger("marlow.server.auth")

GITHUB_USERNAME_RE = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9]|-(?=[a-zA-Z0-9])){0,38}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
TOKEN_TTL_SECONDS = 7 * 24 * 60 * 60


class AuthError(Exception):
    """Raised on authentication, validation, or GitHub link errors."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _load_or_create_secret() -> str:
    """Resolve persistent HMAC signing key without hardcoding credentials."""
    if settings.auth_secret and len(settings.auth_secret) >= 16:
        return settings.auth_secret

    secret_file = Path(settings.data_dir) / ".auth_secret"
    secret_file.parent.mkdir(parents=True, exist_ok=True)
    if secret_file.exists():
        stored = secret_file.read_text(encoding="utf-8").strip()
        if len(stored) >= 32:
            return stored

    generated = secrets.token_urlsafe(48)
    secret_file.write_text(generated, encoding="utf-8")
    return generated


def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Hash password with salted PBKDF2-HMAC-SHA256."""
    actual_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        actual_salt.encode("utf-8"),
        120_000,
    ).hex()
    return f"{actual_salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time password hash check."""
    if "$" not in stored_hash:
        return False
    salt, expected_digest = stored_hash.split("$", 1)
    candidate = hash_password(password, salt=salt).split("$", 1)[1]
    return hmac.compare_digest(candidate, expected_digest)


def create_session_token(user_id: str, username: str, ttl_seconds: int = TOKEN_TTL_SECONDS) -> str:
    """Issue signed stateless HMAC-SHA256 bearer token."""
    payload = {
        "sub": user_id,
        "username": username,
        "iat": int(time.time()),
        "exp": int(time.time()) + ttl_seconds,
    }
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    b64_payload = base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
    secret = _load_or_create_secret().encode("utf-8")
    sig = hmac.new(secret, b64_payload.encode("ascii"), hashlib.sha256).digest()
    b64_sig = base64.urlsafe_b64encode(sig).rstrip(b"=").decode("ascii")
    return f"{b64_payload}.{b64_sig}"


def verify_session_token(token: str) -> Dict[str, Any]:
    """Validate token signature and expiration."""
    if not token or "." not in token:
        raise AuthError("Invalid authentication token.", status_code=401)

    b64_payload, b64_sig = token.split(".", 1)
    secret = _load_or_create_secret().encode("utf-8")
    expected_sig = base64.urlsafe_b64encode(
        hmac.new(secret, b64_payload.encode("ascii"), hashlib.sha256).digest()
    ).rstrip(b"=").decode("ascii")

    if not hmac.compare_digest(b64_sig, expected_sig):
        raise AuthError("Invalid token signature.", status_code=401)

    padding = "=" * (-len(b64_payload) % 4)
    try:
        payload = json.loads(base64.urlsafe_b64decode(b64_payload + padding))
    except Exception:
        raise AuthError("Malformed token payload.", status_code=401)

    if int(payload.get("exp", 0)) < int(time.time()):
        raise AuthError("Session expired. Please sign in again.", status_code=401)
    return payload


def parse_github_link(raw_input: str) -> Dict[str, Optional[str]]:
    """Parse a GitHub profile URL, repository URL, or username handle cleanly.

    Accepted examples:
      - https://github.com/octocat
      - https://github.com/octocat/hello-world
      - github.com/octocat
      - @octocat
      - octocat
    """
    value = raw_input.strip()
    if not value:
        raise AuthError("GitHub link or username cannot be empty.")

    if value.startswith("@"):
        value = value[1:].strip()

    # Handle bare username without slashes or scheme
    if "/" not in value and "." not in value:
        if not GITHUB_USERNAME_RE.match(value):
            raise AuthError("Invalid GitHub username format.")
        return {
            "username": value,
            "profile_url": f"https://github.com/{value}",
            "repo_url": None,
        }

    # Normalize missing scheme for domain inputs like github.com/user
    normalized = value if "://" in value else f"https://{value}"
    parsed = urlparse(normalized)
    host = parsed.netloc.lower()
    if host not in ("github.com", "www.github.com"):
        raise AuthError("Please provide a valid github.com link or GitHub username.")

    parts = [p for p in parsed.path.split("/") if p]
    if not parts:
        raise AuthError("GitHub link must include a username (e.g. https://github.com/username).")

    username = parts[0]
    if not GITHUB_USERNAME_RE.match(username):
        raise AuthError(f"Invalid GitHub username '{username}' in link.")

    profile_url = f"https://github.com/{username}"
    repo_url: Optional[str] = None
    if len(parts) >= 2:
        repo_name = parts[1].removesuffix(".git")
        if repo_name:
            repo_url = f"https://github.com/{username}/{repo_name}"

    return {
        "username": username,
        "profile_url": profile_url,
        "repo_url": repo_url,
    }


async def fetch_github_metadata(username: str) -> Dict[str, Any]:
    """Fetch public GitHub profile details with resilient offline fallback."""
    url = f"https://api.github.com/users/{username}"
    fallback = {
        "avatar_url": f"https://github.com/{username}.png",
        "bio": None,
        "public_repos": 0,
        "profile_url": f"https://github.com/{username}",
        "api_verified": False,
    }
    try:
        async with httpx.AsyncClient(timeout=3.5) as client:
            resp = await client.get(
                url,
                headers={"Accept": "application/vnd.github+json", "User-Agent": "Marlow-AI-ControlCenter"},
            )
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "avatar_url": data.get("avatar_url") or fallback["avatar_url"],
                    "bio": data.get("bio"),
                    "public_repos": int(data.get("public_repos") or 0),
                    "profile_url": data.get("html_url") or fallback["profile_url"],
                    "api_verified": True,
                }
            if resp.status_code == 404:
                raise AuthError(f"GitHub user '{username}' was not found on github.com.", status_code=404)
    except AuthError:
        raise
    except Exception as exc:
        logger.debug(f"GitHub API lookup skipped/offline for {username}: {exc}")
    return fallback


async def fetch_github_repos(
    username: str,
    specific_repo_url: Optional[str] = None,
) -> Dict[str, Any]:
    """Pull public GitHub repositories for a linked user handle (and optional explicit repo)."""
    clean_user = (username or "").strip().lstrip("@")
    if not clean_user:
        return {"username": "", "repos": [], "source": "none"}

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Marlow-AI-ControlCenter",
    }
    repos: List[Dict[str, Any]] = []
    seen_full_names = set()
    source = "offline_fallback"

    def _serialize_repo(raw: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": int(raw.get("id") or 0),
            "name": str(raw.get("name") or ""),
            "full_name": str(raw.get("full_name") or ""),
            "html_url": str(raw.get("html_url") or ""),
            "clone_url": str(raw.get("clone_url") or (f"{raw.get('html_url')}.git" if raw.get("html_url") else "")),
            "description": str(raw.get("description") or ""),
            "language": str(raw.get("language") or "Unknown"),
            "stargazers_count": int(raw.get("stargazers_count") or 0),
            "forks_count": int(raw.get("forks_count") or 0),
            "default_branch": str(raw.get("default_branch") or "main"),
            "updated_at": str(raw.get("updated_at") or ""),
            "private": bool(raw.get("private", False)),
        }

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(
                f"https://api.github.com/users/{clean_user}/repos",
                params={"sort": "updated", "per_page": 30, "type": "owner"},
                headers=headers,
            )
            if resp.status_code == 200:
                source = "github_api"
                for item in resp.json():
                    if isinstance(item, dict) and item.get("full_name"):
                        entry = _serialize_repo(item)
                        repos.append(entry)
                        seen_full_names.add(entry["full_name"].lower())

            # If user explicitly attached a specific repo link during signup, ensure it's included
            if specific_repo_url:
                parsed = parse_github_link(specific_repo_url)
                if parsed.get("repo_url"):
                    slug = parsed["repo_url"].replace("https://github.com/", "").strip("/")
                    if slug and slug.lower() not in seen_full_names:
                        r_resp = await client.get(
                            f"https://api.github.com/repos/{slug}",
                            headers=headers,
                        )
                        if r_resp.status_code == 200 and isinstance(r_resp.json(), dict):
                            entry = _serialize_repo(r_resp.json())
                            repos.insert(0, entry)
                            seen_full_names.add(entry["full_name"].lower())
                            source = "github_api"
    except Exception as exc:
        logger.debug(f"GitHub repo pull failed/offline for {clean_user}: {exc}")

    # Offline fallback for explicitly attached repo URL so user still sees & can trigger it
    if specific_repo_url and not repos:
        try:
            parsed = parse_github_link(specific_repo_url)
            if parsed.get("repo_url"):
                slug = parsed["repo_url"].replace("https://github.com/", "").strip("/")
                rname = slug.split("/")[-1] if "/" in slug else slug
                repos.append({
                    "id": 0,
                    "name": rname,
                    "full_name": slug,
                    "html_url": parsed["repo_url"],
                    "clone_url": f"{parsed['repo_url']}.git",
                    "description": "Linked repository from signup",
                    "language": "Unknown",
                    "stargazers_count": 0,
                    "forks_count": 0,
                    "default_branch": "main",
                    "updated_at": "",
                    "private": False,
                })
        except AuthError:
            pass

    return {"username": clean_user, "repos": repos, "source": source}


def serialize_user(user: UserRecord) -> Dict[str, Any]:
    """Serialize UserRecord without exposing password hash."""
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "email_verified": bool(user.email_verified),
        "github_username": user.github_username,
        "github_profile_url": user.github_profile_url,
        "github_avatar_url": user.github_avatar_url,
        "github_repo_url": user.github_repo_url,
        "github_connected": bool(user.github_connected),
        "github_bio": user.github_bio,
        "github_public_repos": user.github_public_repos or 0,
        "created_at": user.created_at,
    }


class AuthService:
    """Manages account registration, sign-in, session resolution, and GitHub linking."""

    async def register_user(
        self,
        username: str,
        email: str,
        password: str,
        full_name: str,
        github_link: Optional[str] = None,
    ) -> Tuple[Dict[str, Any], str]:
        await init_db()

        clean_username = username.strip()
        clean_email = email.strip().lower()
        clean_name = full_name.strip() or clean_username

        if len(clean_username) < 3:
            raise AuthError("Username must be at least 3 characters long.")
        if not EMAIL_RE.match(clean_email):
            raise AuthError("Please provide a valid email address.")
        if len(password) < 6:
            raise AuthError("Password must be at least 6 characters long.")
        if not github_link or not github_link.strip():
            raise AuthError(
                "GitHub connection is compulsory. Please provide your GitHub profile URL, repository link, or username.",
                status_code=400,
            )

        gh_parsed = parse_github_link(github_link)
        gh_meta = await fetch_github_metadata(gh_parsed["username"])

        async with async_session_factory() as session:
            existing = await session.execute(
                select(UserRecord).where(
                    or_(UserRecord.username == clean_username, UserRecord.email == clean_email)
                )
            )
            if existing.scalar_one_or_none():
                raise AuthError("An account with this username or email already exists.", status_code=409)

            user = UserRecord(
                id=f"usr_{secrets.token_hex(8)}",
                username=clean_username,
                email=clean_email,
                full_name=clean_name,
                password_hash=hash_password(password),
                role="Lead Architect",
                github_username=gh_parsed["username"] if gh_parsed else None,
                github_profile_url=(gh_meta["profile_url"] if gh_meta else None) or (gh_parsed["profile_url"] if gh_parsed else None),
                github_avatar_url=gh_meta["avatar_url"] if gh_meta else None,
                github_repo_url=gh_parsed["repo_url"] if gh_parsed else None,
                github_connected=bool(gh_parsed),
                github_bio=gh_meta["bio"] if gh_meta else None,
                github_public_repos=gh_meta["public_repos"] if gh_meta else 0,
            )
            session.add(user)
            await session.commit()
            await session.refresh(user)

        token = create_session_token(user.id, user.username)
        return serialize_user(user), token

    async def login_user(
        self,
        identifier: str,
        password: str,
        remember_me: bool = True,
    ) -> Tuple[Dict[str, Any], str]:
        await init_db()
        lookup = identifier.strip()
        if not lookup or not password:
            raise AuthError("Username/email and password are required.")

        async with async_session_factory() as session:
            stmt = select(UserRecord).where(
                or_(UserRecord.username == lookup, UserRecord.email == lookup.lower())
            )
            res = await session.execute(stmt)
            user = res.scalar_one_or_none()

            if not user or not verify_password(password, user.password_hash):
                raise AuthError("Invalid username/email or password.", status_code=401)

        ttl = 30 * 24 * 60 * 60 if remember_me else 24 * 60 * 60
        token = create_session_token(user.id, user.username, ttl_seconds=ttl)
        return serialize_user(user), token

    async def request_password_reset(self, email: str) -> Dict[str, Any]:
        """Generate a short-lived password recovery token for a registered email."""
        await init_db()
        clean_email = email.strip().lower()
        if not EMAIL_RE.match(clean_email):
            raise AuthError("Please enter a valid email address.")

        async with async_session_factory() as session:
            res = await session.execute(
                select(UserRecord).where(UserRecord.email == clean_email)
            )
            user = res.scalar_one_or_none()
            if not user:
                raise AuthError("No account was found with that email address.", status_code=404)

            recovery_code = secrets.token_urlsafe(12)
            user.reset_token = recovery_code
            user.reset_expires_at = int(time.time() * 1000) + (30 * 60 * 1000)
            await session.commit()

        return {
            "status": "recovery_issued",
            "email": clean_email,
            "recovery_token": recovery_code,
            "expires_in_minutes": 30,
        }

    async def reset_password(self, email: str, recovery_token: str, new_password: str) -> Dict[str, Any]:
        """Validate recovery token and update user password hash."""
        await init_db()
        clean_email = email.strip().lower()
        if len(new_password) < 6:
            raise AuthError("New password must be at least 6 characters long.")

        async with async_session_factory() as session:
            res = await session.execute(
                select(UserRecord).where(UserRecord.email == clean_email)
            )
            user = res.scalar_one_or_none()
            if not user or not user.reset_token:
                raise AuthError("No active recovery request found for this email.", status_code=400)

            now_ms = int(time.time() * 1000)
            if not hmac.compare_digest(user.reset_token, recovery_token.strip()):
                raise AuthError("Invalid recovery token.", status_code=400)
            if user.reset_expires_at and now_ms > int(user.reset_expires_at):
                raise AuthError("Recovery token has expired. Please request a new one.", status_code=400)

            user.password_hash = hash_password(new_password)
            user.reset_token = None
            user.reset_expires_at = None
            await session.commit()

        return {"status": "password_reset", "email": clean_email}

    async def update_profile(
        self,
        token: str,
        full_name: Optional[str] = None,
        role: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update user profile display fields."""
        await init_db()
        payload = verify_session_token(token)
        user_id = payload.get("sub")
        async with async_session_factory() as session:
            user = await session.get(UserRecord, user_id)
            if not user:
                raise AuthError("Account not found.", status_code=404)
            if full_name and full_name.strip():
                user.full_name = full_name.strip()
            if role and role.strip():
                user.role = role.strip()
            await session.commit()
            await session.refresh(user)
            return serialize_user(user)

    async def get_user_by_token(self, token: str) -> Dict[str, Any]:
        await init_db()
        payload = verify_session_token(token)
        user_id = payload.get("sub")
        async with async_session_factory() as session:
            user = await session.get(UserRecord, user_id)
            if not user:
                raise AuthError("Account not found.", status_code=401)
            return serialize_user(user)

    async def link_github(self, token: str, github_link: str) -> Tuple[Dict[str, Any], bool]:
        await init_db()
        payload = verify_session_token(token)
        user_id = payload.get("sub")

        gh_parsed = parse_github_link(github_link)
        gh_meta = await fetch_github_metadata(gh_parsed["username"])

        async with async_session_factory() as session:
            user = await session.get(UserRecord, user_id)
            if not user:
                raise AuthError("Account not found.", status_code=404)

            user.github_username = gh_parsed["username"]
            user.github_profile_url = gh_meta["profile_url"] or gh_parsed["profile_url"]
            user.github_avatar_url = gh_meta["avatar_url"]
            user.github_repo_url = gh_parsed["repo_url"]
            user.github_connected = True
            user.github_bio = gh_meta["bio"]
            user.github_public_repos = gh_meta["public_repos"]
            await session.commit()
            await session.refresh(user)

        return serialize_user(user), bool(gh_meta.get("api_verified", False))

    async def unlink_github(self, token: str) -> Dict[str, Any]:
        await init_db()
        payload = verify_session_token(token)
        user_id = payload.get("sub")

        async with async_session_factory() as session:
            user = await session.get(UserRecord, user_id)
            if not user:
                raise AuthError("Account not found.", status_code=404)

            user.github_username = None
            user.github_profile_url = None
            user.github_avatar_url = None
            user.github_repo_url = None
            user.github_connected = False
            user.github_bio = None
            user.github_public_repos = 0
            await session.commit()
            await session.refresh(user)

        return serialize_user(user)

    async def login_with_github_oauth_profile(self, gh_profile: Dict[str, Any]) -> Tuple[Dict[str, Any], str]:
        """Sign in or auto-create account from verified GitHub OAuth user profile."""
        await init_db()
        gh_login = str(gh_profile.get("login", "")).strip()
        if not gh_login:
            raise AuthError("GitHub OAuth profile did not return a login handle.")

        email = (gh_profile.get("email") or f"{gh_login}@users.noreply.github.com").lower()
        full_name = gh_profile.get("name") or gh_login

        async with async_session_factory() as session:
            res = await session.execute(
                select(UserRecord).where(UserRecord.github_username == gh_login)
            )
            user = res.scalar_one_or_none()
            if not user:
                # Ensure unique local username if taken
                candidate_username = gh_login
                existing_name = await session.execute(
                    select(UserRecord).where(UserRecord.username == candidate_username)
                )
                if existing_name.scalar_one_or_none():
                    candidate_username = f"{gh_login}_{secrets.token_hex(2)}"

                user = UserRecord(
                    id=f"usr_{secrets.token_hex(8)}",
                    username=candidate_username,
                    email=email,
                    full_name=full_name,
                    password_hash=hash_password(secrets.token_urlsafe(24)),
                    role="GitHub Developer",
                    github_username=gh_login,
                    github_profile_url=gh_profile.get("html_url") or f"https://github.com/{gh_login}",
                    github_avatar_url=gh_profile.get("avatar_url"),
                    github_connected=True,
                    github_bio=gh_profile.get("bio"),
                    github_public_repos=int(gh_profile.get("public_repos") or 0),
                )
                session.add(user)
            else:
                user.github_avatar_url = gh_profile.get("avatar_url") or user.github_avatar_url
                user.github_bio = gh_profile.get("bio") or user.github_bio
                user.github_public_repos = int(gh_profile.get("public_repos") or user.github_public_repos or 0)
                user.github_connected = True

            await session.commit()
            await session.refresh(user)

        token = create_session_token(user.id, user.username)
        return serialize_user(user), token


auth_service = AuthService()
