"""Encrypted API key storage using Fernet symmetric encryption."""

import json
import os
import stat
from typing import Dict, List, Optional

from cryptography.fernet import Fernet


class KeyStore:
    """Manages encrypted storage of API keys for AI vendors.

    Keys are encrypted with a Fernet key stored at .verba.key and
    persisted as encrypted JSON at .verba_keys.dat.
    """

    VENDORS = [
        "abacus_chatllm",
        "anthropic",
        "circuit",
        "google",
        "ollama",
        "openai",
    ]

    VENDOR_LABELS = {
        "abacus_chatllm": "Abacus.ChatLLM",
        "anthropic": "Anthropic",
        "circuit": "Circuit",
        "google": "Google",
        "ollama": "Ollama",
        "openai": "OpenAI",
    }

    ENV_VAR_MAP = {
        "abacus_chatllm": "ABACUS_CHATLLM_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "circuit": "CIRCUIT_API_KEY",
        "google": "GOOGLE_API_KEY",
        "ollama": "OLLAMA_API_KEY",
        "openai": "OPENAI_API_KEY",
    }

    def __init__(self, web_dir: str):
        self.key_path = os.path.join(web_dir, ".verba.key")
        self.data_path = os.path.join(web_dir, ".verba_keys.dat")
        self._fernet = self._load_or_create_fernet()

    def _load_or_create_fernet(self) -> Fernet:
        if os.path.exists(self.key_path):
            with open(self.key_path, "rb") as f:
                key = f.read().strip()
        else:
            key = Fernet.generate_key()
            fd = os.open(self.key_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(key)
        return Fernet(key)

    def save_key(self, vendor: str, api_key: str) -> None:
        keys = self._load_all()
        keys[vendor] = api_key
        encrypted = self._fernet.encrypt(json.dumps(keys).encode())
        with open(self.data_path, "wb") as f:
            f.write(encrypted)

    def get_key(self, vendor: str) -> Optional[str]:
        return self._load_all().get(vendor)

    def get_all(self) -> Dict[str, str]:
        return self._load_all()

    def stored_vendors(self) -> List[str]:
        return sorted(v for v, k in self._load_all().items() if k)

    def _load_all(self) -> Dict[str, str]:
        if not os.path.exists(self.data_path):
            return {}
        with open(self.data_path, "rb") as f:
            data = f.read()
        return json.loads(self._fernet.decrypt(data).decode())

    def apply_to_env(self) -> None:
        """Load all stored keys into os.environ."""
        for vendor, key in self._load_all().items():
            env_var = self.ENV_VAR_MAP.get(vendor)
            if env_var and key:
                os.environ[env_var] = key
