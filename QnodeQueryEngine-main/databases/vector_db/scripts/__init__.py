"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import jinja2
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent

def load_sql(filename, **context):
    """Load SQL from a file as a Jinja2 template and render with context."""
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(TEMPLATE_DIR),
        autoescape=False
    )
    # Add .sql extension if not provided
    if not filename.endswith('.sql'):
        filename = f"{filename}.sql"
    template = env.get_template(filename)
    return template.render(**context)

# def load_sql(filename, **format_params):
#     """Load SQL with special handling for column lists."""
#     if not filename.endswith('.sql'):
#         filename = f"{filename}.sql"
    
#     full_path = TEMPLATE_DIR / filename
#     with open(full_path, 'r') as f:
#         sql = f.read()
    
#     # Handle any direct formatting (for column names, etc.)
#     if 'display_fields' in format_params:
#         columns = format_params.pop('display_fields')
#         sql = sql.replace("%(display_fields)s", columns)
    
#     return sql