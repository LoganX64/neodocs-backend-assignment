import logging
import json
import sys

# Configure logging

logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    stream=sys.stdout
)

def log_message(message):
    """
    Structured logging in JSON format.
    """
    logging.info(json.dumps(message))