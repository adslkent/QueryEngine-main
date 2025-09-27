"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""

import jinja2
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent


def load_sql(filename, **context):
    """Load SQL from a file as a Jinja2 template and render with context."""
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TEMPLATE_DIR), autoescape=False
    )
    # Add .sql extension if not provided
    if not filename.endswith(".sql"):
        filename = f"{filename}.sql"
    template = env.get_template(filename)
    return template.render(**context)
