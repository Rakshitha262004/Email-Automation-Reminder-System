# 📧 Email Automation & Reminder System

> A Python-based automated email reminder system with scheduling,
> logging, CSV reporting, and a Streamlit dashboard.

## 🎯 Problem Statement
Manual email reminders waste time and are error-prone.
This system automates personalized email sending to hundreds of
contacts with zero manual effort.

## 🏭 Industry Relevance
| Team       | Use Case                          |
|------------|-----------------------------------|
| HR         | Interview reminders, onboarding   |
| Sales      | Follow-ups, payment alerts        |
| Operations | Task notifications, deadlines     |
| Training   | Webinar reminders, session alerts |

## ✨ Features
- 📋 CSV-based contact and reminder management
- ✉️ Personalized email templates
- ⏰ Automated scheduling (daily/custom time)
- 🔒 Dry-run mode for safe testing
- 📊 Streamlit dashboard with charts
- 📝 Logging + CSV report generation
- 🔐 Secure credential handling via .env

## 🛠️ Tech Stack
Python | Pandas | smtplib | schedule | Streamlit | Jinja2 | dotenv

--

## ⚙️ Setup
bash
git clone https://github.com/YOUR_USERNAME/email-automation-reminder-system
cd email-automation-reminder-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

--
# Edit .env with your details (or keep DRY_RUN=True)


--


## 📸 Screenshots

![Dashboard](outputs/dashboard1.png)
![Dashboard](outputs/dashboard2.png)
![Dashboard](outputs/dashboard3.png)
![Dashboard](outputs/dashboard4.png)
![Dashboard](outputs/dashboard5.png)
![Dashboard](outputs/dashboard6.png)
![Dashboard](outputs/dashboard7.png)

--

## 🎬 Demo Video
[▶️ Watch Demo on Google Drive](https://drive.google.com/file/d/1r59IDpdTMBx7ZVW-zLNFeIsfuuHyO5Ca/view?usp=drive_link)

--

## 🎓 Learning Outcomes
Email automation with Python smtplib
CSV data processing with pandas
Scheduling with the schedule library
Secure credential management
Streamlit dashboard building
Logging and reporting systems
