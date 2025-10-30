import logging
from datetime import datetime

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('api_logs.log'),
            logging.StreamHandler()
        ]
    )

def log_report_request(file_id: str, notes_length: int, condition_detected: str):
    logging.info(f"Report generated - File: {file_id}, Notes: {notes_length} chars, Condition: {condition_detected}")