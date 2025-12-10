"""Prompt definition models and loading."""

import json
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from pydantic import BaseModel, Field


class PromptDefinition(BaseModel):
    """A prompt definition loaded from YAML or JSON."""

    id: str = Field(description="Unique identifier for the prompt")
    name: str = Field(description="Human-readable name")
    description: Optional[str] = Field(default=None, description="Description of the prompt")
    system_prompt: str = Field(description="System prompt for the LLM")
    user_prompt_template: Optional[str] = Field(
        default=None,
        description="User prompt template (Jinja2) - if None, uses system_prompt only",
    )
    model: str = Field(default="gpt-4o-mini", description="Model identifier")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Temperature setting")
    max_tokens: Optional[int] = Field(default=None, description="Maximum tokens in response")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    @classmethod
    def from_file(cls, file_path: Path) -> "PromptDefinition":
        """Load a prompt definition from a YAML or JSON file."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            if file_path.suffix in (".yaml", ".yml"):
                data = yaml.safe_load(f)
            elif file_path.suffix == ".json":
                data = json.load(f)
            else:
                raise ValueError(f"Unsupported file format: {file_path.suffix}")

        return cls(**data)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return self.model_dump()


class PromptRegistry:
    """Registry for managing prompt definitions."""

    def __init__(self, prompt_packs_dir: Path):
        """Initialize registry with prompt packs directory."""
        self.prompt_packs_dir = Path(prompt_packs_dir)
        self._prompts: Dict[str, PromptDefinition] = {}

    def load_all(self) -> Dict[str, PromptDefinition]:
        """Load all prompt definitions from the prompt packs directory."""
        if not self.prompt_packs_dir.exists():
            return {}

        prompts = {}
        for file_path in self.prompt_packs_dir.glob("*.yaml"):
            try:
                prompt = PromptDefinition.from_file(file_path)
                prompts[prompt.id] = prompt
            except Exception as e:
                print(f"Warning: Failed to load {file_path}: {e}")

        for file_path in self.prompt_packs_dir.glob("*.yml"):
            try:
                prompt = PromptDefinition.from_file(file_path)
                prompts[prompt.id] = prompt
            except Exception as e:
                print(f"Warning: Failed to load {file_path}: {e}")

        for file_path in self.prompt_packs_dir.glob("*.json"):
            try:
                prompt = PromptDefinition.from_file(file_path)
                prompts[prompt.id] = prompt
            except Exception as e:
                print(f"Warning: Failed to load {file_path}: {e}")

        self._prompts = prompts
        return prompts

    def get(self, prompt_id: str) -> Optional[PromptDefinition]:
        """Get a prompt definition by ID."""
        if not self._prompts:
            self.load_all()
        return self._prompts.get(prompt_id)

    def list_all(self) -> list[PromptDefinition]:
        """List all loaded prompt definitions."""
        if not self._prompts:
            self.load_all()
        return list(self._prompts.values())

