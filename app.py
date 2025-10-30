"""
AI Job Application Assistant - Professional Production Version
Author: Priyanka Malavade
Version: 2.0
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
from datetime import datetime
import json

sys.path.append(str(Path(__file__).parent))

from src.database.application_tracker import ApplicationTracker
from src.scrapers.linkedin_scraper import LinkedInJobScraper
from src.analyzers.skill_analyzer import SkillGapAnalyzer
from config import DATA_DIR, APP_CONFIG

# Page config
st.set_page_config(
    page_title=APP_CONFIG['app_name'],
    page_icon=APP_CONFIG['page_icon'],
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(120deg, #1f77b4 0%, #2ca02c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1.5rem 0;
        margin-bottom: 2rem;
    }
    .job-card {
        background: white;
        padding: 1.5rem;
        border-radius: 0.75rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .job-card:hover {
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        transform: translateY(-2px);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 0.75rem;
        color: white;
        text-align: center;
    }
    .success-badge {
        background: #28a745;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .info-badge {
        background: #17a2b8;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .warning-badge {
        background: #ffc107;
        color: #000;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .section-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #1f77b4;
        border-bottom: 3px solid #1f77b4;
        padding-bottom: 0.5rem;
        margin: 2rem 0 1rem 0;
    }
    .stButton>button {
        border-radius: 0.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state"""
    if 'tracker' not in st.session_state:
        st.session_state.tracker = ApplicationTracker()
    if 'refresh_data' not in st.session_state:
        st.session_state.refresh_data = False


def show_home():
    """Professional home dashboard"""
    st.markdown('<h1 class="main-header">🤖 AI Job Application Assistant</h1>', unsafe_allow_html=True)
    
    # Welcome section
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("### 👋 Welcome Back, Priyanka!")
        st.info("**Your AI-Powered Career Companion** • Analyze jobs, generate documents, and track applications - all in one place!")
    
    with col2:
        if st.button("🔄 Refresh Dashboard", use_container_width=True):
            st.rerun()
    
    # Quick stats
    stats = st.session_state.tracker.get_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = [
        ("📝 Total Applications", stats['total_applications'], "applications tracked"),
        ("📈 Response Rate", f"{stats['response_rate']}%", "interview callbacks"),
        ("🎯 Avg Match Score", f"{stats['average_match']}%", "skill alignment"),
        ("⏰ This Week", stats['recent_applications'], "new applications")
    ]
    
    for col, (label, value, desc) in zip([col1, col2, col3, col4], metrics):
        with col:
            st.metric(label, value, desc)
    
    st.markdown("---")
    
    # Charts section
    col1, col2 = st.columns(2)
    
    with col1:
        if stats['total_applications'] > 0:
            st.subheader("📊 Application Status Distribution")
            status_df = pd.DataFrame(
                list(stats['status_breakdown'].items()),
                columns=['Status', 'Count']
            )
            fig = px.pie(status_df, values='Count', names='Status',
                        color_discrete_sequence=px.colors.qualitative.Set3,
                        hole=0.4)
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No applications yet. Start applying to see your progress!")
    
    with col2:
        # Jobs analysis summary
        analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
        if analysis_file.exists():
            df = pd.read_csv(analysis_file)
            st.subheader("🎯 Job Match Distribution")
            
            # Create match ranges
            match_ranges = pd.cut(df['match_percentage'], 
                                bins=[0, 30, 50, 70, 100],
                                labels=['0-30%', '31-50%', '51-70%', '71-100%'])
            match_dist = match_ranges.value_counts().sort_index()
            
            fig = go.Figure(data=[go.Bar(
                x=match_dist.index,
                y=match_dist.values,
                marker_color=['#ff7f0e', '#ffbb78', '#98df8a', '#2ca02c']
            )])
            fig.update_layout(
                xaxis_title="Match Range",
                yaxis_title="Number of Jobs",
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("🎯 No job analysis yet. Scrape jobs to see match distribution!")
    
    # Quick actions
    st.markdown("---")
    st.subheader("🚀 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔍 Search New Jobs", use_container_width=True, type="primary"):
            st.session_state.page = "🎯 Job Search"
            st.rerun()
    
    with col2:
        if st.button("📝 Add Application", use_container_width=True):
            st.session_state.page = "📝 Applications"
            st.rerun()
    
    with col3:
        if st.button("📄 View Documents", use_container_width=True):
            st.session_state.page = "📄 Documents"
            st.rerun()


def show_job_scraper():
    """New job scraping interface"""
    st.markdown('<h2 class="section-header">🔍 Scrape New Jobs</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info("💡 Scrape fresh job listings from LinkedIn and analyze them instantly!")
    
    with col2:
        analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
        if analysis_file.exists():
            df = pd.read_csv(analysis_file)
            st.metric("Current Jobs", len(df))
    
    # Scraping form
    with st.form("scrape_jobs_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            job_title = st.text_input("Job Title*", value="Data Analyst", 
                                     help="e.g., Data Analyst, Data Scientist")
            num_jobs = st.number_input("Number of Jobs", min_value=10, max_value=100, value=30)
        
        with col2:
            location = st.text_input("Location*", value="Bangalore",
                                    help="e.g., Bangalore, Mumbai, Remote")
            st.write("")  # Spacing
            st.write("")  # Spacing
        
        submitted = st.form_submit_button("🚀 Start Scraping", use_container_width=True, type="primary")
    
    # OUTSIDE THE FORM NOW
    if submitted:
        if job_title and location:
            with st.spinner(f"🔄 Scraping {num_jobs} jobs for '{job_title}' in {location}..."):
                try:
                    # Scrape jobs
                    scraper = LinkedInJobScraper(headless=True)
                    scraper.search_jobs(job_title, location, num_jobs)
                    scraper.remove_duplicates()
                    filename = scraper.save_to_csv()
                    scraper.close()
                    
                    st.success(f"✓ Successfully scraped {len(scraper.jobs_data)} jobs!")
                    
                    # Analyze jobs
                    with st.spinner("🤖 Analyzing skill gaps with AI..."):
                        analyzer = SkillGapAnalyzer()
                        results = analyzer.analyze_all_jobs(filename)
                        analyzer.save_results(results)
                        
                        st.success(f"✓ Analysis complete! Found {len(results)} jobs.")
                        st.session_state.refresh_data = True
                        
                        # Show quick stats
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Jobs Scraped", len(scraper.jobs_data))
                        with col2:
                            perfect_matches = len(results[results['match_percentage'] >= 70])
                            st.metric("Excellent Matches", perfect_matches)
                        with col3:
                            avg_match = results['match_percentage'].mean()
                            st.metric("Avg Match", f"{avg_match:.1f}%")
                        
                        # NOW OUTSIDE FORM - THIS WORKS
                        if st.button("📊 View Analysis Results", use_container_width=True, type="primary"):
                            st.session_state.page = "🎯 Job Search"
                            st.rerun()
                
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    import traceback
                    with st.expander("🐛 Debug Info"):
                        st.code(traceback.format_exc())
        else:
            st.error("⚠️ Please fill in all required fields!")

def show_skill_analysis():
    """Enhanced job search with professional UI"""
    st.markdown('<h2 class="section-header">🎯 Job Search & Analysis</h2>', unsafe_allow_html=True)
    
    analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
    
    if not analysis_file.exists():
        st.warning("📭 No jobs found. Please scrape jobs first!")
        if st.button("🔍 Go to Job Scraper", use_container_width=True, type="primary"):
            st.session_state.show_scraper = True
            st.rerun()
        return
    
    df = pd.read_csv(analysis_file)
    
    # Header with actions
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.success(f"✓ Analyzed {len(df)} jobs in database")
    with col2:
        if st.button("🔄 Refresh Analysis"):
            st.rerun()
    with col3:
        if st.button("🗑️ Clear All Jobs"):
            if st.session_state.get('confirm_delete', False):
                analysis_file.unlink()
                st.session_state.confirm_delete = False
                st.success("✓ All jobs cleared!")
                st.rerun()
            else:
                st.session_state.confirm_delete = True
                st.warning("⚠️ Click again to confirm")
    
    # Advanced filters
    with st.expander("🔧 Advanced Filters", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            min_match = st.slider("Min Match %", 0, 100, 0, 5)
        with col2:
            companies = ['All'] + sorted(df['company'].unique().tolist())
            selected_company = st.selectbox("Company", companies)
        with col3:
            locations = ['All'] + sorted(df['location'].unique().tolist())
            selected_location = st.selectbox("Location", locations)
        with col4:
            sort_by = st.selectbox("Sort by", ["Match % ⬇️", "Company A-Z", "Recent First"])
    
    # Apply filters
    filtered_df = df[df['match_percentage'] >= min_match].copy()
    if selected_company != 'All':
        filtered_df = filtered_df[filtered_df['company'] == selected_company]
    if selected_location != 'All':
        filtered_df = filtered_df[filtered_df['location'] == selected_location]
    
    # Sort
    if sort_by == "Match % ⬇️":
        filtered_df = filtered_df.sort_values('match_percentage', ascending=False)
    elif sort_by == "Company A-Z":
        filtered_df = filtered_df.sort_values('company')
    
    st.write(f"📋 Showing **{len(filtered_df)}** of {len(df)} jobs")
    
    # Job cards
    for idx, row in filtered_df.head(20).iterrows():  # Show top 20
        with st.container():
            col1, col2, col3, col4 = st.columns([4, 1, 1, 1])
            
            with col1:
                st.markdown(f"### 💼 {row['job_title']}")
                st.write(f"**{row['company']}** • 📍 {row['location']}")
                
                # Match badge
                match = row['match_percentage']
                if match >= 70:
                    st.markdown(f'<span class="success-badge">✓ {match}% Match - Excellent Fit!</span>', unsafe_allow_html=True)
                elif match >= 50:
                    st.markdown(f'<span class="info-badge">{match}% Match - Good Fit</span>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<span class="warning-badge">{match}% Match</span>', unsafe_allow_html=True)
            
            with col2:
                if st.button("📄 Generate", key=f"gen_{idx}", use_container_width=True):
                    st.session_state.selected_job = row
                    st.session_state.show_generator = True
                    st.rerun()
            
            with col3:
                if row.get('link') and row['link'] != 'N/A':
                    st.link_button("🔗 View Job", row['link'], use_container_width=True)
                else:
                    st.button("🔗 View Job", disabled=True, use_container_width=True)
            
            with col4:
                if st.button("❌", key=f"del_{idx}", help="Delete this job"):
                    # Remove from dataframe and save
                    df_updated = df.drop(idx)
                    df_updated.to_csv(analysis_file, index=False)
                    st.success("✓ Job removed!")
                    st.rerun()
            
            st.divider()
    
    # Skills analysis
    st.markdown("---")
    st.subheader("📊 Skills Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Top 10 Skills in Demand")
        all_missing = []
        for skills in filtered_df['missing_skills']:
            if pd.notna(skills) and skills != '[]':
                import ast
                try:
                    skill_list = ast.literal_eval(skills)
                    all_missing.extend(skill_list)
                except:
                    pass
        
        if all_missing:
            from collections import Counter
            skill_counts = Counter(all_missing).most_common(10)
            skills_df = pd.DataFrame(skill_counts, columns=['Skill', 'Count'])
            
            fig = px.bar(skills_df, x='Count', y='Skill', orientation='h',
                        color='Count', color_continuous_scale='Blues')
            fig.update_layout(showlegend=False, yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Match Score Distribution")
        fig = px.histogram(filtered_df, x='match_percentage', nbins=20,
                          color_discrete_sequence=['#1f77b4'])
        fig.update_layout(
            xaxis_title="Match Percentage",
            yaxis_title="Number of Jobs",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)


def show_document_generator():
    """ATS-optimized document generator"""
    if 'selected_job' not in st.session_state:
        st.warning("Please select a job first!")
        return
    
    job = st.session_state.selected_job
    
    st.markdown('<h2 class="section-header">📄 Generate ATS-Optimized Documents</h2>', unsafe_allow_html=True)
    
    # Job details card
    st.markdown(f"""
    <div class="job-card">
        <h3>💼 {job['job_title']}</h3>
        <p><strong>{job['company']}</strong> • {job['location']}</p>
        <p>Match Score: <strong>{job['match_percentage']}%</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
    from src.generators.resume_generator import ResumeGenerator
    from src.generators.cover_letter_generator import CoverLetterGenerator
    import ast
    
    # Prepare data
    job_data = {
        'title': job['job_title'],
        'company': job['company'],
        'location': job['location'],
        'link': job.get('link', '')
    }
    
    skill_analysis = {
        'matched_skills': ast.literal_eval(job['matched_skills']) if isinstance(job['matched_skills'], str) and job['matched_skills'] != '[]' else [],
        'missing_skills': ast.literal_eval(job['missing_skills']) if isinstance(job['missing_skills'], str) and job['missing_skills'] != '[]' else [],
        'match_percentage': job['match_percentage']
    }
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📝 ATS Resume", "✉️ Cover Letter", "📊 Preview & Download"])
    
    with tab1:
        st.markdown("#### Generate ATS-Optimized Resume")
        st.info("✨ **ATS-Friendly:** Optimized for Applicant Tracking Systems with keyword matching")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write("**Features:**")
            st.write("✓ Keyword optimization for ATS")
            st.write("✓ Clean, professional formatting")
            st.write("✓ Skill highlighting based on job requirements")
            st.write("✓ Achievement-focused content")
        
        with col2:
            if st.button("🎯 Generate Resume", use_container_width=True, type="primary"):
                with st.spinner("Generating ATS-optimized resume..."):
                    try:
                        resume_gen = ResumeGenerator()
                        resume_text = resume_gen.generate_resume(job_data, skill_analysis)
                        resume_path = resume_gen.save_resume(resume_text, job_data['title'], job_data['company'])
                        
                        st.session_state.generated_resume = resume_text
                        st.session_state.resume_path = resume_path
                        st.success("✓ ATS-optimized resume generated!")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    
    with tab2:
        st.markdown("#### Generate Professional Cover Letter")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            tone = st.selectbox(
                "Select Tone",
                ["professional", "enthusiastic", "creative"],
                help="Choose tone that matches company culture"
            )
            
            st.write("**Your cover letter will include:**")
            st.write("✓ Company-specific introduction")
            st.write("✓ Skills and experience alignment")
            st.write("✓ Achievement highlights")
            st.write("✓ Strong closing statement")
        
        with col2:
            if st.button(f"✉️ Generate Letter", use_container_width=True, type="primary"):
                with st.spinner(f"Generating {tone} cover letter..."):
                    try:
                        cover_gen = CoverLetterGenerator()
                        cover_text = cover_gen.generate_cover_letter(job_data, skill_analysis, tone=tone)
                        cover_path = cover_gen.save_cover_letter(cover_text, job_data['title'], job_data['company'], tone=tone)
                        
                        st.session_state.generated_cover_letter = cover_text
                        st.session_state.cover_letter_path = cover_path
                        st.success(f"✓ {tone.capitalize()} cover letter generated!")
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    
    with tab3:
        st.markdown("#### Preview & Download Documents")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'generated_resume' in st.session_state:
                st.markdown("##### 📝 Resume Preview")
                with st.expander("View Full Resume", expanded=False):
                    st.markdown(st.session_state.generated_resume)
                
                st.download_button(
                    "⬇️ Download Resume",
                    data=st.session_state.generated_resume,
                    file_name=f"Resume_{job_data['company']}_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                    type="primary"
                )
            else:
                st.info("Generate resume first to preview and download")
        
        with col2:
            if 'generated_cover_letter' in st.session_state:
                st.markdown("##### ✉️ Cover Letter Preview")
                with st.expander("View Full Cover Letter", expanded=False):
                    st.markdown(st.session_state.generated_cover_letter)
                
                st.download_button(
                    "⬇️ Download Cover Letter",
                    data=st.session_state.generated_cover_letter,
                    file_name=f"CoverLetter_{job_data['company']}_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                    type="primary"
                )
            else:
                st.info("Generate cover letter first to preview and download")
    
    # Action buttons
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("✓ Add to Applications", use_container_width=True, type="primary"):
            app_id = st.session_state.tracker.add_application(
                job_title=job_data['title'],
                company=job_data['company'],
                location=job_data['location'],
                job_link=job_data.get('link', ''),
                match_percentage=job['match_percentage'],
                resume_path=str(st.session_state.get('resume_path', '')),
                cover_letter_path=str(st.session_state.get('cover_letter_path', ''))
            )
            st.success(f"✓ Added to tracker (ID: {app_id})")
            st.balloons()
    
    with col2:
        if st.button("🔄 Generate New Versions", use_container_width=True):
            if 'generated_resume' in st.session_state:
                del st.session_state.generated_resume
            if 'generated_cover_letter' in st.session_state:
                del st.session_state.generated_cover_letter
            st.rerun()
    
    with col3:
        if st.button("⬅️ Back to Jobs", use_container_width=True):
            st.session_state.show_generator = False
            if 'selected_job' in st.session_state:
                del st.session_state.selected_job
            st.rerun()


def show_applications():
    """Enhanced application tracker"""
    st.markdown('<h2 class="section-header">📝 Application Tracker</h2>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📊 View & Manage", "➕ Add New"])
    
    with tab1:
        apps = st.session_state.tracker.get_all_applications()
        
        if len(apps) > 0:
            # Filters
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                status_filter = st.selectbox(
                    "Filter by Status",
                    ["All", "Applied", "Interview", "Offer", "Rejected"]
                )
            with col2:
                sort_order = st.selectbox("Sort by", ["Recent First", "Oldest First", "Match %"])
            with col3:
                st.metric("Total Apps", len(apps))
            
            # Apply filters
            display_apps = apps.copy()
            if status_filter != "All":
                display_apps = display_apps[display_apps['status'] == status_filter]
            
            # Sort
            if sort_order == "Recent First":
                display_apps = display_apps.sort_values('created_at', ascending=False)
            elif sort_order == "Oldest First":
                display_apps = display_apps.sort_values('created_at', ascending=True)
            elif sort_order == "Match %":
                display_apps = display_apps.sort_values('match_percentage', ascending=False)
            
            # Display applications as cards
            for idx, app in display_apps.iterrows():
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"### 💼 {app['job_title']}")
                        st.write(f"**{app['company']}** • {app['location']}")
                        st.write(f"Applied: {app['applied_date'][:10]} • Match: {app['match_percentage']}%")
                    
                    with col2:
                        # Status selector
                        new_status = st.selectbox(
                            "Status",
                            ["Applied", "Interview", "Offer", "Rejected"],
                            index=["Applied", "Interview", "Offer", "Rejected"].index(app['status']),
                            key=f"status_{app['id']}"
                        )
                        if new_status != app['status']:
                            st.session_state.tracker.update_status(app['id'], new_status)
                            st.success("✓ Updated!")
                            st.rerun()
                    
                    with col3:
                        if st.button("🗑️ Delete", key=f"del_app_{app['id']}", use_container_width=True):
                            st.session_state.tracker.delete_application(app['id'])
                            st.success("✓ Deleted!")
                            st.rerun()
                    
                    if app['notes']:
                        with st.expander("📝 Notes"):
                            st.write(app['notes'])
                    
                    st.divider()
            
        else:
            st.info("📭 No applications yet. Start applying to track your progress!")
    
    with tab2:
        st.markdown("#### Add New Application")
        
        with st.form("new_application", clear_on_submit=True):
            col1, col2 = st.columns(2)
            
            with col1:
                job_title = st.text_input("Job Title*", placeholder="e.g., Data Analyst")
                company = st.text_input("Company*", placeholder="e.g., Google")
                location = st.text_input("Location", placeholder="e.g., Bangalore")
            
            with col2:
                job_link = st.text_input("Job Link (URL)", placeholder="https://...")
                match_percentage = st.number_input("Match %", 0, 100, 0, help="Your skill match percentage")
                notes = st.text_area("Notes", placeholder="Add any notes...")
            
            submitted = st.form_submit_button("➕ Add Application", use_container_width=True, type="primary")
            
            if submitted:
                if job_title and company:
                    app_id = st.session_state.tracker.add_application(
                        job_title=job_title,
                        company=company,
                        location=location,
                        job_link=job_link,
                        match_percentage=match_percentage,
                        notes=notes
                    )
                    st.success(f"✓ Application added! (ID: {app_id})")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("⚠️ Job title and company are required!")


def show_documents():
    """Document management with enhanced features"""
    st.markdown('<h2 class="section-header">📄 Document Library</h2>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📝 Resumes", "✉️ Cover Letters"])
    
    with tab1:
        st.markdown("#### Generated Resumes")
        resume_dir = DATA_DIR / "generated" / "resumes"
        
        if resume_dir.exists():
            resumes = sorted(list(resume_dir.glob("*.md")), key=lambda x: x.stat().st_mtime, reverse=True)
            
            if resumes:
                st.success(f"✓ {len(resumes)} resumes in library")
                
                # Bulk actions
                col1, col2, col3 = st.columns([2, 1, 1])
                with col3:
                    if st.button("🗑️ Delete All Resumes"):
                        if st.session_state.get('confirm_delete_resumes', False):
                            for resume in resumes:
                                resume.unlink()
                            st.session_state.confirm_delete_resumes = False
                            st.success("✓ All resumes deleted!")
                            st.rerun()
                        else:
                            st.session_state.confirm_delete_resumes = True
                            st.warning("⚠️ Click again to confirm")
                
                # Display resumes
                for resume in resumes:
                    with st.container():
                        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                        
                        with col1:
                            st.write(f"📄 **{resume.name}**")
                            st.caption(f"Modified: {datetime.fromtimestamp(resume.stat().st_mtime).strftime('%Y-%m-%d %H:%M')}")
                        
                        with col2:
                            with st.expander("👁️ Preview"):
                                with open(resume, 'r') as f:
                                    st.markdown(f.read()[:500] + "...")
                        
                        with col3:
                            with open(resume, 'r') as f:
                                st.download_button(
                                    "⬇️ Download",
                                    data=f.read(),
                                    file_name=resume.name,
                                    mime="text/markdown",
                                    key=f"dl_resume_{resume.name}",
                                    use_container_width=True
                                )
                        
                        with col4:
                            if st.button("🗑️", key=f"del_resume_{resume.name}", help="Delete this resume"):
                                resume.unlink()
                                st.success("✓ Deleted!")
                                st.rerun()
                        
                        st.divider()
            else:
                st.info("📭 No resumes yet. Generate your first resume from the Job Search page!")
        else:
            st.info("📂 Resume folder not created yet. Generate documents first!")
    
    with tab2:
        st.markdown("#### Generated Cover Letters")
        cover_dir = DATA_DIR / "generated" / "cover_letters"
        
        if cover_dir.exists():
            covers = sorted(list(cover_dir.glob("*.md")), key=lambda x: x.stat().st_mtime, reverse=True)
            
            if covers:
                st.success(f"✓ {len(covers)} cover letters in library")
                
                # Bulk actions
                col1, col2, col3 = st.columns([2, 1, 1])
                with col3:
                    if st.button("🗑️ Delete All Cover Letters"):
                        if st.session_state.get('confirm_delete_covers', False):
                            for cover in covers:
                                cover.unlink()
                            st.session_state.confirm_delete_covers = False
                            st.success("✓ All cover letters deleted!")
                            st.rerun()
                        else:
                            st.session_state.confirm_delete_covers = True
                            st.warning("⚠️ Click again to confirm")
                
                # Display cover letters
                for cover in covers:
                    with st.container():
                        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                        
                        with col1:
                            st.write(f"✉️ **{cover.name}**")
                            st.caption(f"Modified: {datetime.fromtimestamp(cover.stat().st_mtime).strftime('%Y-%m-%d %H:%M')}")
                        
                        with col2:
                            with st.expander("👁️ Preview"):
                                with open(cover, 'r') as f:
                                    st.markdown(f.read()[:500] + "...")
                        
                        with col3:
                            with open(cover, 'r') as f:
                                st.download_button(
                                    "⬇️ Download",
                                    data=f.read(),
                                    file_name=cover.name,
                                    mime="text/markdown",
                                    key=f"dl_cover_{cover.name}",
                                    use_container_width=True
                                )
                        
                        with col4:
                            if st.button("🗑️", key=f"del_cover_{cover.name}", help="Delete this cover letter"):
                                cover.unlink()
                                st.success("✓ Deleted!")
                                st.rerun()
                        
                        st.divider()
            else:
                st.info("📭 No cover letters yet. Generate your first cover letter from the Job Search page!")
        else:
            st.info("📂 Cover letters folder not created yet. Generate documents first!")


def show_about():
    """Professional about page"""
    st.markdown('<h2 class="section-header">ℹ️ About This Project</h2>', unsafe_allow_html=True)
    
    # Hero section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 🤖 AI Job Application Assistant
        
        **Professional Version 2.0**
        
        A production-ready AI-powered system that automates the entire job application process:
        from scraping and analyzing jobs to generating ATS-optimized resumes and tracking applications.
        
        #### 🎯 Key Features:
        - **Intelligent Job Scraping** - Automated LinkedIn job collection
        - **AI-Powered Analysis** - Skill gap identification using Hugging Face Transformers
        - **ATS-Optimized Documents** - Resume & cover letter generation
        - **Smart Application Tracking** - SQLite database with real-time analytics
        - **Professional Dashboard** - Interactive Streamlit interface
        
        #### 💡 What Makes It Special:
        - 100% Free & Open Source
        - No API Costs (Local AI)
        - Production-Ready Code
        - Full-Stack Solution
        - Portfolio-Worthy Quality
        """)
    
    with col2:
        st.info("### 📊 Your Stats")
        
        # Load stats
        stats = st.session_state.tracker.get_statistics()
        analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
        
        metrics = {
            "Applications": stats['total_applications'],
            "Jobs Analyzed": len(pd.read_csv(analysis_file)) if analysis_file.exists() else 0,
            "Response Rate": f"{stats['response_rate']}%",
            "Avg Match": f"{stats['average_match']}%"
        }
        
        for label, value in metrics.items():
            st.metric(label, value)
    
    st.markdown("---")
    
    # Tech stack
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 🛠️ Technology Stack
        
        **Backend:**
        - Python 3.13+
        - Selenium (Web Scraping)
        - Hugging Face Transformers (AI)
        - SQLite (Database)
        - Pandas (Data Processing)
        
        **Frontend:**
        - Streamlit (Web Framework)
        - Plotly (Visualizations)
        - Custom CSS (Styling)
        
        **AI/ML:**
        - DistilGPT-2 (Text Generation)
        - Natural Language Processing
        - Skill Matching Algorithms
        """)
    
    with col2:
        st.markdown("""
        #### 👩‍💻 Developer Info
        
        **Priyanka Malavade**
        
        Data Analyst | Aspiring Data Scientist
        
        **Contact:**
        - 📧 priyasmalavade@gmail.com
        - 💼 [LinkedIn Profile](https://www.linkedin.com/in/priyanka-malavade-b34677298/)
        - 🐙 [GitHub](https://github.com/priyanka7411)
        - 📍 Mundgod, Karnataka, India
        
        **Education:**
        - BCA, Oxford College, Hubli
        - CGPA: 9.05/10 (2021-2024)
        
        **Certifications:**
        - Master Data Science - Guvi (2025)
        - Tableau Desktop - Guvi (2025)
        - Microsoft Power BI - Guvi (2024)
        - Oracle SQL - Guvi (2024)
        """)
    
    st.markdown("---")
    
    # Project highlights
    st.markdown("""
    #### 🏆 Project Highlights
    
    **What Makes This Portfolio-Worthy:**
    
    1. **Real Problem Solution** - Built to solve actual job search challenges
    2. **Production Quality** - Professional code structure, error handling, logging
    3. **AI Integration** - Cutting-edge NLP and content generation
    4. **Full-Stack** - Complete system from database to UI
    5. **Scalable Architecture** - Modular design for easy expansion
    6. **Zero Cost** - 100% free tools and local AI processing
    7. **Business Impact** - Quantifiable time savings and improved outcomes
    
    **Technical Achievements:**
    - 2,000+ lines of production code
    - 15+ modular components
    - Real-time data processing
    - Interactive visualizations
    - Professional UI/UX design
    - Database-driven application
    
    **Portfolio Presentation:**
    - Live demo ready
    - GitHub repository
    - Professional documentation
    - Measurable results
    """)
    
    st.success("💡 **Tip:** This project demonstrates skills in Python, AI/ML, Web Development, Database Design, and Full-Stack Engineering - perfect for data science and analyst roles!")


def main():
    """Main application controller"""
    init_session_state()
    
    # Check if showing specific views
    if st.session_state.get('show_generator', False):
        show_document_generator()
        return
    
    if st.session_state.get('show_scraper', False):
        show_job_scraper()
        if st.button("⬅️ Back to Dashboard"):
            st.session_state.show_scraper = False
            st.rerun()
        return
    
    # Sidebar navigation
    st.sidebar.markdown("## 🎯 Navigation")
    
    page = st.sidebar.radio(
        "Go to:",
        ["🏠 Dashboard", "🔍 Scrape Jobs", "🎯 Job Search", 
         "📝 Applications", "📄 Documents", "ℹ️ About"],
        key="main_nav"
    )
    
    # Route to pages
    if page == "🏠 Dashboard":
        show_home()
    elif page == "🔍 Scrape Jobs":
        show_job_scraper()
    elif page == "🎯 Job Search":
        show_skill_analysis()
    elif page == "📝 Applications":
        show_applications()
    elif page == "📄 Documents":
        show_documents()
    elif page == "ℹ️ About":
        show_about()
    
    # Sidebar footer
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"### 📊 Quick Stats")
    
    stats = st.session_state.tracker.get_statistics()
    st.sidebar.metric("Applications", stats['total_applications'])
    st.sidebar.metric("Response Rate", f"{stats['response_rate']}%")
    
    st.sidebar.markdown("---")
    st.sidebar.info(f"**{APP_CONFIG['app_name']}**\nv{APP_CONFIG['version']}\n\nBuilt by {APP_CONFIG['author']}")
    
    # Help section
    with st.sidebar.expander("❓ Help & Tips"):
        st.markdown("""
        **Quick Guide:**
        
        1. **Scrape Jobs** - Get fresh listings
        2. **Job Search** - Browse & analyze
        3. **Generate Docs** - Click on any job
        4. **Track Apps** - Monitor progress
        5. **View Docs** - Access all files
        
        **Pro Tips:**
        - Use filters for better results
        - Generate multiple versions
        - Track all applications
        - Monitor response rates
        """)


if __name__ == "__main__":
    main()