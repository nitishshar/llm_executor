"""Tests for prompt loading."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
import yaml

from llm_batch_runner.prompts import PromptDefinition, PromptRegistry


def test_prompt_definition_from_yaml():
    """Test loading a prompt from YAML."""
    with TemporaryDirectory() as tmpdir:
        yaml_file = Path(tmpdir) / "test.yaml"
        yaml_file.write_text(
            """
id: "test_prompt"
name: "Test Prompt"
description: "A test prompt"
system_prompt: "You are a helpful assistant."
user_prompt_template: "Process: {{ text }}"
model: "gpt-4o-mini"
temperature: 0.5
max_tokens: 100
metadata:
  category: "test"
"""
        )

        prompt = PromptDefinition.from_file(yaml_file)
        assert prompt.id == "test_prompt"
        assert prompt.name == "Test Prompt"
        assert prompt.system_prompt == "You are a helpful assistant."
        assert prompt.user_prompt_template == "Process: {{ text }}"
        assert prompt.model == "gpt-4o-mini"
        assert prompt.temperature == 0.5
        assert prompt.max_tokens == 100
        assert prompt.metadata["category"] == "test"


def test_prompt_definition_from_json():
    """Test loading a prompt from JSON."""
    with TemporaryDirectory() as tmpdir:
        json_file = Path(tmpdir) / "test.json"
        data = {
            "id": "test_prompt",
            "name": "Test Prompt",
            "system_prompt": "You are helpful.",
            "model": "gpt-4o-mini",
        }
        json_file.write_text(json.dumps(data))

        prompt = PromptDefinition.from_file(json_file)
        assert prompt.id == "test_prompt"
        assert prompt.name == "Test Prompt"
        assert prompt.system_prompt == "You are helpful."


def test_prompt_registry_load_all():
    """Test loading all prompts from a directory."""
    with TemporaryDirectory() as tmpdir:
        prompt_dir = Path(tmpdir)
        (prompt_dir / "prompt1.yaml").write_text(
            """
id: "prompt1"
name: "Prompt 1"
system_prompt: "System 1"
model: "gpt-4o-mini"
"""
        )
        (prompt_dir / "prompt2.json").write_text(
            json.dumps(
                {
                    "id": "prompt2",
                    "name": "Prompt 2",
                    "system_prompt": "System 2",
                    "model": "gpt-4o-mini",
                }
            )
        )

        registry = PromptRegistry(prompt_dir)
        prompts = registry.load_all()

        assert len(prompts) == 2
        assert "prompt1" in prompts
        assert "prompt2" in prompts


def test_prompt_registry_get():
    """Test getting a prompt by ID."""
    with TemporaryDirectory() as tmpdir:
        prompt_dir = Path(tmpdir)
        (prompt_dir / "test.yaml").write_text(
            """
id: "test"
name: "Test"
system_prompt: "System"
model: "gpt-4o-mini"
"""
        )

        registry = PromptRegistry(prompt_dir)
        prompt = registry.get("test")

        assert prompt is not None
        assert prompt.id == "test"
        assert registry.get("nonexistent") is None

