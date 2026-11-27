"""Health check and crypto key endpoints for HA integration."""
import base64
import os
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel

from ...core.config import settings

router = APIRouter()


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str


class PublicKeyResponse(BaseModel):
    public_key: str


# Generate or load server keypair for encrypted communication
_SERVER_PRIVATE_KEY: bytes | None = None
_SERVER_PUBLIC_KEY: bytes | None = None


def _init_server_keys():
    """Initialize server key pair for encrypted communication with HA."""
    global _SERVER_PRIVATE_KEY, _SERVER_PUBLIC_KEY
    
    if _SERVER_PRIVATE_KEY is not None:
        return
    
    try:
        from cryptography.hazmat.primitives.asymmetric import x25519
        from cryptography.hazmat.primitives import serialization
    except ImportError:
        # If cryptography isn't available, use a placeholder
        _SERVER_PRIVATE_KEY = b""
        _SERVER_PUBLIC_KEY = b"placeholder-key-cryptography-not-installed"
        return
    
    key_path = settings.DATA_DIR / "server_key.pem"
    
    if key_path.exists():
        # Load existing key
        with open(key_path, "rb") as f:
            _SERVER_PRIVATE_KEY = f.read()
        private_key = x25519.X25519PrivateKey.from_private_bytes(_SERVER_PRIVATE_KEY[:32])
    else:
        # Generate new keypair
        private_key = x25519.X25519PrivateKey.generate()
        _SERVER_PRIVATE_KEY = private_key.private_bytes_raw()
        key_path.parent.mkdir(parents=True, exist_ok=True)
        with open(key_path, "wb") as f:
            f.write(_SERVER_PRIVATE_KEY)
    
    _SERVER_PUBLIC_KEY = private_key.public_key().public_bytes_raw()


def get_server_public_key() -> str:
    """Get the server's public key as base64."""
    _init_server_keys()
    return base64.b64encode(_SERVER_PUBLIC_KEY).decode("utf-8")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for Home Assistant integration."""
    return HealthResponse(
        status="ok",
        version=settings.APP_VERSION
    )


@router.get("/crypto/key", response_model=PublicKeyResponse)
async def get_public_key():
    """Get server public key for encrypted communication."""
    return PublicKeyResponse(public_key=get_server_public_key())
