"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
import os
from pathlib import Path

print(f"ENV: {os.environ.get('ENV')}")

if os.environ.get("ENV") == "prod":
    logging_config_path = Path(__file__).parent / "prod_logging_config.ini"
    print(f"Using production logging config: {logging_config_path}")
else:
    logging_config_path = Path(__file__).parent / "dev_logging_config.ini"
    print(f"Using development logging config: {logging_config_path}")
