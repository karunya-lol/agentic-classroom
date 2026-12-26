"""Load project settings from config.toml using Python's built-in tomllib."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.toml"
AGENT_NAMES = ("planner", "teacher", "classmate", "examiner", "mentor")


def load_config(config_path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Read and return the TOML configuration dictionary."""
    with config_path.open("rb") as f:
        return tomllib.load(f)


def resolve_path(relative_path: str) -> Path:
    """Resolve a path from config.toml relative to the project root."""
    return PROJECT_ROOT / relative_path


def get_agent_llm_config(
    agent_name: str, cfg: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Return effective LLM settings for one agent (defaults + optional override)."""
    config = load_config() if cfg is None else cfg
    llm_cfg = config["llm"]
    defaults = {k: v for k, v in llm_cfg.items() if k != "agents"}
    override = llm_cfg.get("agents", {}).get(agent_name.lower(), {})
    merged = {**defaults, **override}
    merged["agent"] = agent_name.lower()
    return merged


if __name__ == "__main__":
    cfg = load_config()
    ma_cfg = cfg["multi_agent"]
    wb_cfg = cfg["whiteboard"]
    print("Loaded config from:", CONFIG_PATH)
    print(f"  Default LLM  : {cfg['llm']['provider']} / {cfg['llm']['model']} ({cfg['llm']['api_key_env']})")
    print(f"  Strong model : {cfg['llm']['strong_model']}")
    print(f"  Max tokens   : {cfg['llm']['max_output_tokens']}")
    print(f"  Multi-agent  : max_review_rounds={ma_cfg['max_review_rounds']}, show_internal_debate={ma_cfg['show_internal_debate']}")
    print(f"  Whiteboard   : style={wb_cfg['style']}, font={wb_cfg['font']}, voice={wb_cfg['voice_enabled']}")
    print(f"  Embeddings   : {cfg['embeddings']['model']} ({cfg['embeddings']['provider']})")
    print(f"  Top-K chunks : {cfg['rag']['top_k_chunks']}")
    print(f"  Reteach <    : {int(cfg['session']['reteach_score_threshold'] * 100)}%")
    print("Agent LLM routing:")
    for name in AGENT_NAMES:
        ac = get_agent_llm_config(name, cfg)
        print(f"  {name:<10}: {ac['provider']} / {ac['model']} ({ac['api_key_env']})")
    print("Paths:")
    for key, val in cfg["paths"].items():
        print(f"  {key}: {resolve_path(val)}")
