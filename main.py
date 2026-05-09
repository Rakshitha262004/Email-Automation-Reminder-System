# main.py - Entry point for the Email Automation & Reminder System

import sys
import argparse
from src.utils import setup_logging, ensure_directories, is_dry_run
from src.scheduler import run_all_reminders, schedule_daily_run
from src.report_generator import generate_summary_report

def main():
    """
    Main entry point.
    Supports two modes:
      --run     : Process all pending reminders immediately
      --schedule: Run daily at specified time (default 09:00)
    """
    # Setup argument parser for CLI options
    parser = argparse.ArgumentParser(
        description="📧 Email Automation & Reminder System"
    )
    parser.add_argument(
        "--run", 
        action="store_true", 
        help="Run all pending reminders immediately"
    )
    parser.add_argument(
        "--schedule", 
        type=str, 
        metavar="HH:MM",
        help="Schedule daily run at specified time (e.g., 09:00)"
    )
    parser.add_argument(
        "--report", 
        action="store_true", 
        help="Generate and display summary report"
    )
    
    args = parser.parse_args()
    
    # Initialize logging and directories
    logger = setup_logging()
    ensure_directories()
    
    # Display startup banner
    print("\n" + "🔥"*30)
    print("   📧  EMAIL AUTOMATION & REMINDER SYSTEM")
    print("🔥"*30)
    
    mode = "DRY RUN (Simulation)" if is_dry_run() else "LIVE (Real Emails)"
    print(f"\n   Mode: {mode}")
    print(f"   Status: System Ready\n")
    
    if args.run:
        logger.info("Manual run triggered via --run flag")
        results, sent, failed = run_all_reminders()
        generate_summary_report()
        print(f"\n✅ Done! Processed {len(results)} reminders.")
    
    elif args.schedule:
        logger.info(f"Scheduler mode triggered for {args.schedule}")
        schedule_daily_run(args.schedule)
    
    elif args.report:
        generate_summary_report()
    
    else:
        # Default: run all reminders immediately
        print("No flag specified. Running all reminders now...\n")
        results, sent, failed = run_all_reminders()
        generate_summary_report()


if __name__ == "__main__":
    main()