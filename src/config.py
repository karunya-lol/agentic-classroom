"""Load project settings from config.toml using Python's built-in tomllib."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.toml"


def load_config(config_path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Read and return the TOML configuration dictionary."""
    with config_path.open("rb") as f:
        return tomllib.load(f)


def resolve_path(relative_path: str) -> Path:
    """Resolve a path from config.toml relative to the project root."""
    return PROJECT_ROOT / relative_path


if __name__ == "__main__":
    cfg = load_config()
    print("Loaded config from:", CONFIG_PATH)
    print(f"  LLM provider : {cfg['llm']['provider']}")
    print(f"  LLM model    : {cfg['llm']['model']}")
    print(f"  Strong model : {cfg['llm']['strong_model']}")
    print(f"  API key env  : {cfg['llm']['api_key_env']}")
    print(f"  Max tokens   : {cfg['llm']['max_output_tokens']}")
    print(f"  Embeddings   : {cfg['embeddings']['model']} ({cfg['embeddings']['provider']})")
    print(f"  Top-K chunks : {cfg['rag']['top_k_chunks']}")
    print(f"  Reteach <    : {int(cfg['session']['reteach_score_threshold'] * 100)}%")
    print("Paths:")
    for key, val in cfg["paths"].items():
        print(f"  {key}: {resolve_path(val)}")
