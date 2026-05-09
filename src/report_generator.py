# report_generator.py - Logging and CSV report generation

import os
import csv
import pandas as pd
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Output CSV file path
OUTPUT_FILE = "outputs/email_log.csv"

# CSV column headers
COLUMNS = ["timestamp", "name", "email", "company", "reminder_type", 
           "subject", "status", "error"]


def initialize_log_file():
    """
    Creates the output CSV file with headers if it doesn't exist.
    Called once at the start of each run.
    """
    os.makedirs("outputs", exist_ok=True)
    
    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNS)
            writer.writeheader()
        logger.info(f"Log file created: {OUTPUT_FILE}")


def save_result_to_log(result: dict):
    """
    Appends a single email result to the CSV log file.
    
    Args:
        result: Dictionary containing email send result details
    """
    initialize_log_file()
    
    # Extract only the columns we need
    row = {
        "timestamp": result.get("timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        "name": result.get("name", "Unknown"),
        "email": result.get("email", ""),
        "company": result.get("company", ""),
        "reminder_type": result.get("reminder_type", ""),
        "subject": result.get("subject", ""),
        "status": result.get("status", "unknown"),
        "error": result.get("error", "") or ""
    }
    
    with open(OUTPUT_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writerow(row)


def generate_summary_report() -> pd.DataFrame:
    """
    Reads the email log and generates a summary report.
    
    Returns:
        Pandas DataFrame with the full log
    """
    try:
        df = pd.read_csv(OUTPUT_FILE)
        
        total = len(df)
        sent = len(df[df["status"].isin(["sent", "simulated"])])
        failed = len(df[df["status"] == "failed"])
        
        print("\n" + "="*50)
        print("       📊 EMAIL AUTOMATION SUMMARY REPORT")
        print("="*50)
        print(f"  Total Processed : {total}")
        print(f"  ✅ Sent/Simulated: {sent}")
        print(f"  ❌ Failed        : {failed}")
        print(f"  📈 Success Rate  : {(sent/total*100):.1f}%" if total > 0 else "  No data")
        print("="*50)
        
        logger.info(f"Report Generated | Total: {total} | Sent: {sent} | Failed: {failed}")
        return df
    
    except FileNotFoundError:
        logger.warning("No log file found. Run the system first.")
        return pd.DataFrame(columns=COLUMNS)


def get_stats() -> dict:
    """
    Returns statistics dictionary for the Streamlit dashboard.
    """
    try:
        df = pd.read_csv(OUTPUT_FILE)
        total = len(df)
        sent = len(df[df["status"].isin(["sent", "simulated"])])
        failed = len(df[df["status"] == "failed"])
        
        return {
            "total": total,
            "sent": sent,
            "failed": failed,
            "success_rate": round((sent / total * 100), 1) if total > 0 else 0,
            "dataframe": df,
            "type_counts": df["reminder_type"].value_counts().to_dict() if total > 0 else {},
            "status_counts": df["status"].value_counts().to_dict() if total > 0 else {}
        }
    except FileNotFoundError:
        return {
            "total": 0, "sent": 0, "failed": 0,
            "success_rate": 0, "dataframe": pd.DataFrame(columns=COLUMNS),
            "type_counts": {}, "status_counts": {}
        }