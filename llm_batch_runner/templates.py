"""Templating utilities using Jinja2."""

from typing import Any, Dict

from jinja2 import Environment, Template, TemplateError


class TemplateRenderer:
    """Jinja2 template renderer."""

    def __init__(self):
        """Initialize the template environment."""
        self.env = Environment(
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True,
        )

    def render(self, template_str: str, context: Dict[str, Any]) -> str:
        """Render a template string with the given context."""
        if not template_str:
            return ""

        try:
            template = self.env.from_string(template_str)
            return template.render(**context)
        except TemplateError as e:
            raise ValueError(f"Template rendering error: {e}") from e

    def render_prompt(
        self, system_prompt: str, user_prompt_template: str | None, context: Dict[str, Any]
    ) -> tuple[str, str]:
        """Render system and user prompts."""
        rendered_system = self.render(system_prompt, context)
        rendered_user = self.render(user_prompt_template, context) if user_prompt_template else ""

        return rendered_system, rendered_user

