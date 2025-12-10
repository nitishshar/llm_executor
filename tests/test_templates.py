"""Tests for template rendering."""

import pytest

from llm_batch_runner.templates import TemplateRenderer


def test_render_simple_template():
    """Test rendering a simple template."""
    renderer = TemplateRenderer()
    result = renderer.render("Hello {{ name }}!", {"name": "World"})
    assert result == "Hello World!"


def test_render_prompt():
    """Test rendering system and user prompts."""
    renderer = TemplateRenderer()
    system, user = renderer.render_prompt(
        "You are {{ role }}.",
        "Process: {{ text }}",
        {"role": "assistant", "text": "test"},
    )
    assert system == "You are assistant."
    assert user == "Process: test"


def test_render_prompt_no_user_template():
    """Test rendering when user template is None."""
    renderer = TemplateRenderer()
    system, user = renderer.render_prompt(
        "You are helpful.",
        None,
        {},
    )
    assert system == "You are helpful."
    assert user == ""


def test_render_template_error():
    """Test that template errors are raised."""
    renderer = TemplateRenderer()
    with pytest.raises(ValueError, match="Template rendering error"):
        renderer.render("{{ undefined_var }}", {})

