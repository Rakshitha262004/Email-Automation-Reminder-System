# dashboard.py - Streamlit Dashboard for Email Automation System
# Run with: streamlit run dashboard.py

import streamlit as st
import pandas as pd
import os
import sys
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils import setup_logging, ensure_directories, is_dry_run
from src.scheduler import run_all_reminders, load_contacts, load_reminders
from src.report_generator import generate_summary_report, get_stats, OUTPUT_FILE
from src.email_sender import load_template, personalize_email

# ─── PAGE CONFIGURATION ──────────────────────────────────────────────────────
st.set_page_config(
    page_title="Email Automation System",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS STYLING ───────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
        color: #ffffff;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
        border-right: 1px solid #4a4a8a;
    }
    
    /* Metric cards */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #1e3c72, #2a5298);
        border: 1px solid #4a90d9;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 15px rgba(74, 144, 217, 0.3);
    }
    
    div[data-testid="metric-container"] label {
        color: #a8c8ff !important;
        font-size: 0.85rem !important;
    }
    
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    
    /* Section headers */
    .section-header {
        background: linear-gradient(90deg, #667eea, #764ba2);
        padding: 10px 20px;
        border-radius: 8px;
        margin: 15px 0 10px 0;
        font-size: 1.1rem;
        font-weight: 600;
        color: white;
        letter-spacing: 0.5px;
    }
    
    /* Status badges */
    .badge-sent {
        background: #1a4731;
        color: #4ade80;
        border: 1px solid #4ade80;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .badge-failed {
        background: #4a1a1a;
        color: #f87171;
        border: 1px solid #f87171;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .badge-simulated {
        background: #1a3a4a;
        color: #60b8ff;
        border: 1px solid #60b8ff;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    /* Info cards */
    .info-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 10px;
        padding: 15px;
        margin: 8px 0;
        backdrop-filter: blur(5px);
    }
    
    /* Run button */
    .stButton > button {
        background: linear-gradient(90deg, #667eea, #764ba2);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 30px;
        font-size: 1rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102,126,234,0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102,126,234,0.6);
    }
    
    /* Dataframe styling */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
        padding: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #a8c8ff;
        font-weight: 500;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #667eea, #764ba2);
        color: white;
        border-radius: 6px;
    }
    
    /* Alert boxes */
    .mode-banner {
        background: linear-gradient(90deg, #0f3460, #16213e);
        border-left: 4px solid #667eea;
        padding: 12px 20px;
        border-radius: 0 8px 8px 0;
        margin: 10px 0;
        font-size: 0.95rem;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #667eea, #4ade80);
    }
    
    /* Divider */
    hr {
        border-color: rgba(255,255,255,0.1) !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── INITIALIZE ───────────────────────────────────────────────────────────────
ensure_directories()
logger = setup_logging()

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📧 Email Automation")
    st.markdown("---")
    
    # Mode indicator
    dry_run = is_dry_run()
    if dry_run:
        st.success("🟢 DRY RUN MODE", icon="🔒")
        st.caption("Emails are simulated — nothing is actually sent.")
    else:
        st.error("🔴 LIVE MODE", icon="⚡")
        st.caption("Real emails will be sent!")
    
    st.markdown("---")
    st.markdown("### 🧭 Navigation")
    page = st.radio(
        "",
        ["🏠 Dashboard", "📋 Contacts", "⏰ Reminders", 
         "📧 Send Emails", "📊 Reports", "👁️ Preview Email"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### ℹ️ System Info")
    st.caption(f"🕐 {datetime.now().strftime('%d %b %Y, %H:%M')}")
    st.caption("📁 Logs → logs/app.log")
    st.caption("📈 Report → outputs/email_log.csv")
    
    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; color:#667eea; font-size:0.8rem;'>"
        "Email Automation System v1.0<br>Built with Python & Streamlit"
        "</div>", 
        unsafe_allow_html=True
    )

# ─── PAGE: DASHBOARD ─────────────────────────────────────────────────────────
if page == "🏠 Dashboard":
    st.markdown("# 📧 Email Automation & Reminder System")
    st.markdown(
        "<div class='mode-banner'>⚙️ System running in <strong>{}</strong> | "
        "All actions are logged to <code>logs/app.log</code></div>".format(
            "DRY RUN (Simulation)" if is_dry_run() else "LIVE Mode"
        ),
        unsafe_allow_html=True
    )
    
    st.markdown("---")
    
    # Load stats
    stats = get_stats()
    
    # KPI Metrics Row
    st.markdown("<div class='section-header'>📊 Key Metrics</div>", unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📨 Total Processed", stats["total"], 
                  help="Total emails processed in this session")
    with col2:
        st.metric("✅ Sent / Simulated", stats["sent"],
                  delta=f"+{stats['sent']}" if stats['sent'] > 0 else None)
    with col3:
        st.metric("❌ Failed", stats["failed"],
                  delta=f"-{stats['failed']}" if stats['failed'] > 0 else None,
                  delta_color="inverse")
    with col4:
        st.metric("📈 Success Rate", f"{stats['success_rate']}%")
    
    st.markdown("---")
    
    # Charts Row
    if stats["total"] > 0:
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("<div class='section-header'>📊 Status Distribution</div>", 
                       unsafe_allow_html=True)
            status_df = pd.DataFrame.from_dict(
                stats["status_counts"], orient="index", columns=["Count"]
            )
            st.bar_chart(status_df, color="#667eea", height=250)
        
        with col_right:
            st.markdown("<div class='section-header'>🏷️ Reminder Types</div>", 
                       unsafe_allow_html=True)
            type_df = pd.DataFrame.from_dict(
                stats["type_counts"], orient="index", columns=["Count"]
            )
            st.bar_chart(type_df, color="#764ba2", height=250)
        
        # Success rate progress bar
        st.markdown("<div class='section-header'>📈 Success Rate Progress</div>", 
                   unsafe_allow_html=True)
        st.progress(stats["success_rate"] / 100)
        st.caption(f"✅ {stats['success_rate']}% success rate across {stats['total']} emails")
        
        # Timeline chart
        if "timestamp" in stats["dataframe"].columns and len(stats["dataframe"]) > 0:
            st.markdown("<div class='section-header'>⏱️ Email Activity Timeline</div>", 
                       unsafe_allow_html=True)
            df_time = stats["dataframe"].copy()
            df_time["timestamp"] = pd.to_datetime(df_time["timestamp"])
            df_time["hour"] = df_time["timestamp"].dt.hour
            hourly = df_time.groupby("hour").size().reset_index(name="emails_sent")
            if len(hourly) > 1:
                st.line_chart(hourly.set_index("hour"), color="#4ade80", height=200)
    else:
        st.info("📭 No email logs yet. Go to **Send Emails** tab to process reminders.")
    
    # Quick Actions
    st.markdown("---")
    st.markdown("<div class='section-header'>⚡ Quick Actions</div>", 
               unsafe_allow_html=True)
    
    qcol1, qcol2, qcol3 = st.columns(3)
    with qcol1:
        if st.button("🚀 Run All Reminders Now"):
            st.switch_page = "📧 Send Emails"
            st.info("Go to **Send Emails** tab to run reminders.")
    with qcol2:
        if st.button("📊 View Full Report"):
            st.info("Go to **Reports** tab to view the full report.")
    with qcol3:
        if st.button("📋 View Contacts"):
            st.info("Go to **Contacts** tab to manage contacts.")

# ─── PAGE: CONTACTS ──────────────────────────────────────────────────────────
elif page == "📋 Contacts":
    st.markdown("# 📋 Contact Management")
    st.markdown("---")
    
    try:
        contacts_df = load_contacts()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("👥 Total Contacts", len(contacts_df))
        with col2:
            st.metric("🏢 Companies", contacts_df["company"].nunique())
        with col3:
            st.metric("💼 Roles", contacts_df["role"].nunique())
        
        st.markdown("---")
        
        # Search and filter
        st.markdown("<div class='section-header'>🔍 Search & Filter</div>", 
                   unsafe_allow_html=True)
        
        search_col, filter_col = st.columns(2)
        with search_col:
            search_term = st.text_input("🔎 Search by name or email", "")
        with filter_col:
            company_filter = st.selectbox(
                "🏢 Filter by company", 
                ["All"] + list(contacts_df["company"].unique())
            )
        
        # Apply filters
        filtered_df = contacts_df.copy()
        if search_term:
            mask = (
                contacts_df["name"].str.contains(search_term, case=False) |
                contacts_df["email"].str.contains(search_term, case=False)
            )
            filtered_df = filtered_df[mask]
        if company_filter != "All":
            filtered_df = filtered_df[filtered_df["company"] == company_filter]
        
        st.markdown(f"<div class='section-header'>📋 Contacts ({len(filtered_df)} records)</div>", 
                   unsafe_allow_html=True)
        st.dataframe(
            filtered_df, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "name": st.column_config.TextColumn("👤 Name"),
                "email": st.column_config.TextColumn("📧 Email"),
                "company": st.column_config.TextColumn("🏢 Company"),
                "role": st.column_config.TextColumn("💼 Role"),
            }
        )
        
        # Download button
        csv_data = filtered_df.to_csv(index=False)
        st.download_button(
            "⬇️ Download Contacts CSV",
            data=csv_data,
            file_name="contacts_filtered.csv",
            mime="text/csv"
        )
        
        # Company distribution chart
        st.markdown("---")
        st.markdown("<div class='section-header'>🏢 Contacts by Company</div>", 
                   unsafe_allow_html=True)
        company_counts = contacts_df["company"].value_counts()
        st.bar_chart(company_counts, color="#667eea", height=250)
        
    except FileNotFoundError:
        st.error("❌ contacts.csv not found. Please create data/contacts.csv first.")

# ─── PAGE: REMINDERS ─────────────────────────────────────────────────────────
elif page == "⏰ Reminders":
    st.markdown("# ⏰ Reminder Management")
    st.markdown("---")
    
    try:
        contacts_df = load_contacts()
        reminders_df = load_reminders()
        
        # All reminders (not just pending)
        all_reminders = pd.read_csv("data/reminders.csv")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📋 Total Reminders", len(all_reminders))
        with col2:
            pending = len(all_reminders[all_reminders["status"] == "pending"])
            st.metric("⏳ Pending", pending)
        with col3:
            types = all_reminders["reminder_type"].nunique()
            st.metric("🏷️ Reminder Types", types)
        
        st.markdown("---")
        
        # Reminder type filter
        type_filter = st.selectbox(
            "🏷️ Filter by Reminder Type",
            ["All"] + list(all_reminders["reminder_type"].unique())
        )
        
        filtered_reminders = all_reminders.copy()
        if type_filter != "All":
            filtered_reminders = filtered_reminders[
                filtered_reminders["reminder_type"] == type_filter
            ]
        
        # Merge with contacts for display
        merged = filtered_reminders.merge(
            contacts_df[["id", "name", "email"]], 
            left_on="contact_id", 
            right_on="id", 
            how="left"
        )
        
        display_cols = ["name", "email", "reminder_type", "subject", 
                       "send_date", "send_time", "status"]
        
        st.markdown(f"<div class='section-header'>📋 Reminders ({len(filtered_reminders)} records)</div>", 
                   unsafe_allow_html=True)
        st.dataframe(
            merged[display_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "name": st.column_config.TextColumn("👤 Contact"),
                "email": st.column_config.TextColumn("📧 Email"),
                "reminder_type": st.column_config.TextColumn("🏷️ Type"),
                "subject": st.column_config.TextColumn("📌 Subject"),
                "send_date": st.column_config.TextColumn("📅 Date"),
                "send_time": st.column_config.TextColumn("🕐 Time"),
                "status": st.column_config.TextColumn("📊 Status"),
            }
        )
        
        st.markdown("---")
        st.markdown("<div class='section-header'>🏷️ Reminder Type Distribution</div>", 
                   unsafe_allow_html=True)
        type_counts = all_reminders["reminder_type"].value_counts()
        st.bar_chart(type_counts, color="#764ba2", height=250)
        
    except FileNotFoundError as e:
        st.error(f"❌ File not found: {e}")

# ─── PAGE: SEND EMAILS ───────────────────────────────────────────────────────
elif page == "📧 Send Emails":
    st.markdown("# 📧 Send Emails")
    st.markdown("---")
    
    # Mode warning
    if is_dry_run():
        st.info("🔒 **DRY RUN MODE**: No real emails will be sent. "
                "Simulated output will be shown below.")
    else:
        st.warning("⚡ **LIVE MODE**: Real emails will be sent to all contacts!")
    
    st.markdown("---")
    
    # Show what will be sent
    try:
        contacts_df = load_contacts()
        reminders_df = load_reminders()
        
        st.markdown("<div class='section-header'>📋 Pending Reminders to Process</div>", 
                   unsafe_allow_html=True)
        
        # Preview merged data
        preview = reminders_df.merge(
            contacts_df[["id", "name", "email"]], 
            left_on="contact_id", 
            right_on="id", 
            how="left"
        )[["name", "email", "reminder_type", "subject"]]
        
        st.dataframe(preview, use_container_width=True, hide_index=True)
        
        st.markdown(f"**{len(reminders_df)} reminders** will be processed.")
        
        st.markdown("---")
        
        # Run button
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            run_clicked = st.button(
                "🚀 Run Email Automation Now", 
                type="primary",
                use_container_width=True
            )
        
        if run_clicked:
            with st.spinner("📧 Processing reminders..."):
                progress_bar = st.progress(0)
                status_area = st.empty()
                
                results, sent, failed = run_all_reminders()
                
                for i, result in enumerate(results):
                    progress = (i + 1) / len(results)
                    progress_bar.progress(progress)
                    status_area.text(
                        f"Processing {i+1}/{len(results)}: "
                        f"{result.get('name', 'Unknown')} → {result['status'].upper()}"
                    )
                
                status_area.empty()
                progress_bar.progress(1.0)
            
            # Results summary
            st.markdown("---")
            st.success(f"✅ Processing complete!")
            
            res_col1, res_col2, res_col3 = st.columns(3)
            with res_col1:
                st.metric("📨 Total Processed", len(results))
            with res_col2:
                st.metric("✅ Sent/Simulated", sent)
            with res_col3:
                st.metric("❌ Failed", failed)
            
            # Detailed results table
            st.markdown("<div class='section-header'>📋 Detailed Results</div>", 
                       unsafe_allow_html=True)
            results_df = pd.DataFrame(results)
            
            if "status" in results_df.columns:
                # Color-code status
                def highlight_status(row):
                    if row["status"] in ["sent", "simulated"]:
                        return ["background-color: rgba(74,222,128,0.1)"] * len(row)
                    elif row["status"] == "failed":
                        return ["background-color: rgba(248,113,113,0.1)"] * len(row)
                    return [""] * len(row)
                
                display_cols = [c for c in ["name", "email", "reminder_type", 
                               "subject", "status", "timestamp"] if c in results_df.columns]
                st.dataframe(
                    results_df[display_cols].style.apply(highlight_status, axis=1),
                    use_container_width=True,
                    hide_index=True
                )
            
            st.info("📁 Full log saved to `outputs/email_log.csv` and `logs/app.log`")
    
    except FileNotFoundError as e:
        st.error(f"❌ Required file not found: {e}")
        st.info("Make sure `data/contacts.csv` and `data/reminders.csv` exist.")

# ─── PAGE: REPORTS ───────────────────────────────────────────────────────────
elif page == "📊 Reports":
    st.markdown("# 📊 Reports & Analytics")
    st.markdown("---")
    
    stats = get_stats()
    
    if stats["total"] == 0:
        st.info("📭 No data yet. Run the email system first to generate reports.")
    else:
        # Summary cards
        st.markdown("<div class='section-header'>📊 Summary Statistics</div>", 
                   unsafe_allow_html=True)