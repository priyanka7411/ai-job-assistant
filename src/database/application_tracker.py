"""
Application Tracker - SQLite Database for Job Applications
"""

import sqlite3
from pathlib import Path
from datetime import datetime
import pandas as pd
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.utils.logger import setup_logger
from config import DATA_DIR

logger = setup_logger("application_tracker")


class ApplicationTracker:
    """Track job applications in SQLite database"""
    
    def __init__(self, db_path=None):
        """
        Initialize application tracker
        
        Args:
            db_path: Path to SQLite database file
        """
        if db_path is None:
            db_path = DATA_DIR / "applications.db"
        
        self.db_path = db_path
        self._create_tables()
        logger.info(f"Application tracker initialized: {db_path}")
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Applications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT NOT NULL,
                company TEXT NOT NULL,
                location TEXT,
                job_link TEXT,
                applied_date TEXT,
                status TEXT DEFAULT 'Applied',
                match_percentage REAL,
                notes TEXT,
                resume_path TEXT,
                cover_letter_path TEXT,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # Status history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS status_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id INTEGER,
                old_status TEXT,
                new_status TEXT,
                changed_at TEXT,
                notes TEXT,
                FOREIGN KEY (application_id) REFERENCES applications (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database tables created/verified")
    
    def add_application(self, job_title, company, location=None, job_link=None,
                       match_percentage=None, notes=None, resume_path=None,
                       cover_letter_path=None):
        """
        Add new job application
        
        Args:
            job_title: Job title
            company: Company name
            location: Job location
            job_link: URL to job posting
            match_percentage: Skill match percentage
            notes: Additional notes
            resume_path: Path to resume file
            cover_letter_path: Path to cover letter file
            
        Returns:
            int: Application ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO applications 
            (job_title, company, location, job_link, applied_date, status,
             match_percentage, notes, resume_path, cover_letter_path,
             created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (job_title, company, location, job_link, now, 'Applied',
              match_percentage, notes, resume_path, cover_letter_path, now, now))
        
        app_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Added application: {job_title} at {company} (ID: {app_id})")
        return app_id
    
    def update_status(self, app_id, new_status, notes=None):
        """
        Update application status
        
        Args:
            app_id: Application ID
            new_status: New status (Applied, Interview, Offer, Rejected)
            notes: Optional notes
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get current status
        cursor.execute('SELECT status FROM applications WHERE id = ?', (app_id,))
        result = cursor.fetchone()
        
        if not result:
            logger.error(f"Application {app_id} not found")
            conn.close()
            return
        
        old_status = result[0]
        
        # Update application
        now = datetime.now().isoformat()
        cursor.execute('''
            UPDATE applications 
            SET status = ?, updated_at = ?
            WHERE id = ?
        ''', (new_status, now, app_id))
        
        # Add to status history
        cursor.execute('''
            INSERT INTO status_history 
            (application_id, old_status, new_status, changed_at, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (app_id, old_status, new_status, now, notes))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Updated application {app_id}: {old_status} -> {new_status}")
    
    def get_all_applications(self):
        """Get all applications as DataFrame"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('SELECT * FROM applications ORDER BY created_at DESC', conn)
        conn.close()
        return df
    
    def get_applications_by_status(self, status):
        """Get applications by status"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query(
            'SELECT * FROM applications WHERE status = ? ORDER BY created_at DESC',
            conn, params=(status,)
        )
        conn.close()
        return df
    
    def get_statistics(self):
        """Get application statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total applications
        cursor.execute('SELECT COUNT(*) FROM applications')
        total = cursor.fetchone()[0]
        
        # By status
        cursor.execute('SELECT status, COUNT(*) FROM applications GROUP BY status')
        status_counts = dict(cursor.fetchall())
        
        # Average match
        cursor.execute('SELECT AVG(match_percentage) FROM applications WHERE match_percentage IS NOT NULL')
        avg_match = cursor.fetchone()[0] or 0
        
        # Recent applications (last 7 days)
        cursor.execute('''
            SELECT COUNT(*) FROM applications 
            WHERE date(applied_date) >= date('now', '-7 days')
        ''')
        recent = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_applications': total,
            'status_breakdown': status_counts,
            'average_match': round(avg_match, 1),
            'recent_applications': recent,
            'response_rate': round((status_counts.get('Interview', 0) + status_counts.get('Offer', 0)) / max(total, 1) * 100, 1)
        }
    
    def delete_application(self, app_id):
        """Delete an application"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM status_history WHERE application_id = ?', (app_id,))
        cursor.execute('DELETE FROM applications WHERE id = ?', (app_id,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"Deleted application {app_id}")


# Test the tracker
if __name__ == "__main__":
    logger.info("Testing Application Tracker")
    
    tracker = ApplicationTracker()
    
    print("\n" + "="*70)
    print("APPLICATION TRACKER TEST")
    print("="*70)
    
    # Add sample applications
    print("\nAdding sample applications...")
    
    app1 = tracker.add_application(
        job_title="Data Analyst",
        company="Google",
        location="Bangalore",
        match_percentage=85.0,
        notes="Perfect match for my skills"
    )
    
    app2 = tracker.add_application(
        job_title="Data Scientist",
        company="Microsoft",
        location="Hyderabad",
        match_percentage=70.0,
        notes="Need to learn more ML"
    )
    
    app3 = tracker.add_application(
        job_title="BI Analyst",
        company="Amazon",
        location="Bangalore",
        match_percentage=90.0,
        notes="Strong Power BI requirement"
    )
    
    print(f"✓ Added {app1}, {app2}, {app3}")
    
    # Update status
    print("\nUpdating application statuses...")
    tracker.update_status(app1, "Interview", "Phone screen scheduled")
    tracker.update_status(app2, "Rejected", "Moved forward with other candidates")
    print("✓ Statuses updated")
    
    # Get all applications
    print("\n" + "="*70)
    print("ALL APPLICATIONS")
    print("="*70)
    apps = tracker.get_all_applications()
    print(apps[['id', 'job_title', 'company', 'status', 'match_percentage']])
    
    # Get statistics
    print("\n" + "="*70)
    print("STATISTICS")
    print("="*70)
    stats = tracker.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    print("\n" + "="*70)
    print("✓ Application Tracker Working!")
    print("="*70)