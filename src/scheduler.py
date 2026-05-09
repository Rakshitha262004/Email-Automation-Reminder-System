# scheduler.py - Reminder scheduling logic

import pandas as pd
import logging
import schedule
import time
from datetime import datetime
from src.email_sender import load_template, personalize_email, send_email
from src.report_generator import save_result_to_log

logger = logging.getLogger(__name__)


def load_contacts(filepath: str = "data/contacts.csv") -> pd.DataFrame:
    """
    Loads contact data from CSV file.
    Returns a pandas DataFrame.
    """
    try:
        df = pd.read_csv(filepath)
        logger.info(f"Contacts loaded: {len(df)} records from {filepath}")
        return df
    except FileNotFoundError:
        logger.error(f"Contacts file not found: {filepath}")
        raise


def load_reminders(filepath: str = "data/reminders.csv") -> pd.DataFrame:
    """
    Loads reminder data from CSV file.
    Returns only pending reminders.
    """
    try:
        df = pd.read_csv(filepath)
        pending = df[df["status"] == "pending"]
        logger.info(f"Reminders loaded: {len(pending)} pending reminders")
        return pending
    except FileNotFoundError:
        logger.error(f"Reminders file not found: {filepath}")
        raise


def process_reminder(contact: dict, reminder: dict, template: str) -> dict:
    """
    Processes a single reminder:
    1. Personalizes the email template
    2. Sends the email
    3. Returns result dictionary
    """
    try:
        subject, body = personalize_email(template, contact, reminder)
        result = send_email(contact["email"], subject, body)
        result["name"] = contact["name"]
        result["reminder_type"] = reminder["reminder_type"]
        result["company"] = contact["company"]
        return result
    except Exception as e:
        logger.error(f"Error processing reminder for {contact.get('name', 'Unknown')}: {e}")
        return {
            "status": "failed",
            "email": contact.get("email", "unknown"),
            "name": contact.get("name", "Unknown"),
            "reminder_type": reminder.get("reminder_type", "Unknown"),
            "company": contact.get("company", "Unknown"),
            "subject": reminder.get("subject", ""),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "error": str(e)
        }


def run_all_reminders():
    """
    Main function to process all pending reminders.
    Matches each reminder with its contact and sends the email.
    """
    logger.info("="*50)
    logger.info("Starting Email Reminder Processing Run")
    logger.info("="*50)
    
    contacts_df = load_contacts()
    reminders_df = load_reminders()
    template = load_template("templates/reminder_template.txt")
    
    results = []
    sent_count = 0
    failed_count = 0
    
    for _, reminder in reminders_df.iterrows():
        # Match reminder to contact by contact_id
        contact_match = contacts_df[contacts_df["id"] == reminder["contact_id"]]
        
        if contact_match.empty:
            logger.warning(f"No contact found for contact_id: {reminder['contact_id']}")
            continue
        
        contact = contact_match.iloc[0].to_dict()
        reminder_dict = reminder.to_dict()
        
        # Process and send the reminder
        result = process_reminder(contact, reminder_dict, template)
        results.append(result)
        
        if result["status"] in ["sent", "simulated"]:
            sent_count += 1
        else:
            failed_count += 1
        
        # Save each result immediately to log
        save_result_to_log(result)
    
    # Summary
    logger.info("="*50)
    logger.info(f"Run Complete | Sent/Simulated: {sent_count} | Failed: {failed_count}")
    logger.info("="*50)
    
    return results, sent_count, failed_count


def schedule_daily_run(run_time: str = "09:00"):
    """
    Schedules the reminder system to run daily at a specified time.
    
    Args:
        run_time: Time in HH:MM format (24-hour)
    
    Example: schedule_daily_run("09:00") runs every day at 9 AM
    """
    logger.info(f"Scheduler activated. Will run daily at {run_time}")
    print(f"\n⏰ Scheduler active. Running daily at {run_time}")
    print("Press Ctrl+C to stop.\n")
    
    schedule.every().day.at(run_time).do(run_all_reminders)
    
    # Keep running in background
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute