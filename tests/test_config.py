"""Unit tests for config loading and per-agent LLM routing."""

from __future__ import annotations

import unittest

from src.config import AGENT_NAMES, get_agent_llm_config, load_config


class TestConfig(unittest.TestCase):
    def test_config_sections_present(self) -> None:
        cfg = load_config()
        for section in (
            "llm",
            "multi_agent",
            "embeddings",
            "rag",
            "session",
            "whiteboard",
            "paths",
        ):
            self.assertIn(section, cfg)

    def test_agent_llm_config_falls_back_to_defaults(self) -> None:
        cfg = load_config()
        for name in AGENT_NAMES:
            agent_cfg = get_agent_llm_config(name, cfg)
            self.assertEqual(agent_cfg["agent"], name)
            self.assertIn("provider", agent_cfg)
            self.assertIn("model", agent_cfg)
            self.assertIn("api_key_env", agent_cfg)
            self.assertNotIn("agents", agent_cfg)

    def test_agent_llm_config_applies_override(self) -> None:
        fake_cfg = {
            "llm": {
                "provider": "gemini",
                "model": "gemini-3.5-flash-lite",
                "api_key_env": "GEMINI_API_KEY",
                "max_output_tokens": 400,
                "agents": {
                    "classmate": {
                        "provider": "groq",
                        "model": "llama-3.3-70b-versatile",
                        "api_key_env": "GROQ_API_KEY",
                    }
                },
            }
        }
        classmate = get_agent_llm_config("Classmate", fake_cfg)
        self.assertEqual(classmate["provider"], "groq")
        self.assertEqual(classmate["model"], "llama-3.3-70b-versatile")
        self.assertEqual(classmate["api_key_env"], "GROQ_API_KEY")
        self.assertEqual(classmate["max_output_tokens"], 400)

        teacher = get_agent_llm_config("teacher", fake_cfg)
        self.assertEqual(teacher["provider"], "gemini")
        self.assertEqual(teacher["model"], "gemini-3.5-flash-lite")


if __name__ == "__main__":
    unittest.main()
