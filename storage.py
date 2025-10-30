import json
import os
from datetime import datetime

def save_report_to_json(report_data: dict):
    """Save generated reports to JSON file for history"""
    reports_file = "generated_reports.json"
    
    # Load existing reports
    if os.path.exists(reports_file):
        with open(reports_file, 'r') as f:
            reports = json.load(f)
    else:
        reports = []
    
    # Add new report with timestamp
    report_data["timestamp"] = datetime.now().isoformat()
    reports.append(report_data)
    
    # Save back to file
    with open(reports_file, 'w') as f:
        json.dump(reports, f, indent=2)

def get_report_history():
    """Retrieve report history"""
    if os.path.exists("generated_reports.json"):
        with open("generated_reports.json", 'r') as f:
            return json.load(f)
    return []