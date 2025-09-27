"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import jinja2
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent

def load_prompt(filename, **context):
    """Load prompt from a file as a Jinja2 template and render with context."""
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TEMPLATE_DIR),
        autoescape=False
    )
    # Add .sql extension if not provided
    if not filename.endswith('.jinja'):
        filename = f"{filename}.jinja"
    template = env.get_template(filename)
    return template.render(**context)