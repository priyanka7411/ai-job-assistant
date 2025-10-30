"""
Skill Gap Analyzer - Main Module
Analyzes skill gaps between user profile and job requirements
"""

import json
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.analyzers.ai_helper import AIHelper
from src.utils.logger import setup_logger
from config import DATA_DIR

logger = setup_logger("skill_analyzer")


class SkillGapAnalyzer:
    """Analyze skill gaps between user profile and jobs"""
    
    def __init__(self, profile_path=None):
        """
        Initialize analyzer
        
        Args:
            profile_path: Path to user profile JSON
        """
        logger.info("Initializing Skill Gap Analyzer")
        
        if profile_path is None:
            profile_path = DATA_DIR / "my_profile.json"
        
        self.profile = self._load_profile(profile_path)
        self.user_skills = self._extract_user_skills()
        self.ai = AIHelper()
        
        logger.info(f"Loaded profile for {self.profile['personal_info']['name']}")
        logger.info(f"User has {len(self.user_skills)} skills")
    
    def _load_profile(self, profile_path):
        """Load user profile from JSON"""
        try:
            with open(profile_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load profile: {str(e)}")
            raise
    
    def _extract_user_skills(self):
        """Extract all skills from user profile"""
        skills = []
        skills_dict = self.profile.get('skills', {})
        
        for category, skill_list in skills_dict.items():
            if isinstance(skill_list, list):
                skills.extend(skill_list)
        
        return [s.lower() for s in skills]
    
    def analyze_job(self, job_data):
        """
        Analyze a single job
        
        Args:
            job_data: Dictionary with job information
            
        Returns:
            dict: Analysis results
        """
        job_title = job_data.get('title', 'Unknown')
        skills_required = job_data.get('skills_required', '')
        
        # Parse required skills
        if pd.notna(skills_required) and skills_required and skills_required != 'N/A':
            required_skills = [s.strip().lower() for s in str(skills_required).split(',')]
        else:
            required_skills = []
        
        # Perform skill match analysis
        if required_skills:
            analysis = self.ai.analyze_skill_match(self.user_skills, required_skills)
        else:
            analysis = {
                'match_percentage': 0,
                'matched_skills': [],
                'missing_skills': [],
                'extra_skills': self.user_skills,
                'total_required': 0,
                'total_matched': 0
            }
        
        # Add job info to analysis
        analysis['job_title'] = job_title
        analysis['company'] = job_data.get('company', 'Unknown')
        analysis['location'] = job_data.get('location', 'Unknown')
        analysis['link'] = job_data.get('link', '')
        
        return analysis
    
    def analyze_all_jobs(self, jobs_csv_path):
        """
        Analyze all jobs from CSV
        
        Args:
            jobs_csv_path: Path to jobs CSV file
            
        Returns:
            pandas.DataFrame: Analysis results
        """
        logger.info(f"Analyzing jobs from {jobs_csv_path}")
        
        try:
            # Load jobs
            df = pd.read_csv(jobs_csv_path)
            logger.info(f"Loaded {len(df)} jobs")
            
            # Analyze each job
            results = []
            for idx, row in df.iterrows():
                job_data = row.to_dict()
                analysis = self.analyze_job(job_data)
                results.append(analysis)
                
                if (idx + 1) % 10 == 0:
                    logger.info(f"Analyzed {idx + 1}/{len(df)} jobs")
            
            # Create results DataFrame
            results_df = pd.DataFrame(results)
            
            # Sort by match percentage
            results_df = results_df.sort_values('match_percentage', ascending=False)
            
            logger.info("Analysis complete")
            return results_df
            
        except Exception as e:
            logger.error(f"Error analyzing jobs: {str(e)}")
            raise
    
    def get_top_matches(self, results_df, top_n=10):
        """Get top N matching jobs"""
        return results_df.head(top_n)
    
    def get_skills_to_learn(self, results_df):
        """
        Identify most important skills to learn
        
        Args:
            results_df: Analysis results DataFrame
            
        Returns:
            dict: Skills ranked by frequency
        """
        all_missing_skills = []
        
        for missing in results_df['missing_skills']:
            if isinstance(missing, list):
                all_missing_skills.extend(missing)
        
        # Count frequency
        from collections import Counter
        skill_counts = Counter(all_missing_skills)
        
        return dict(skill_counts.most_common(15))
    
    def generate_report(self, results_df):
        """Generate analysis report"""
        report = {
            'total_jobs_analyzed': len(results_df),
            'average_match': round(results_df['match_percentage'].mean(), 1),
            'best_match': round(results_df['match_percentage'].max(), 1),
            'jobs_above_50_percent': len(results_df[results_df['match_percentage'] >= 50]),
            'jobs_above_70_percent': len(results_df[results_df['match_percentage'] >= 70]),
            'top_missing_skills': self.get_skills_to_learn(results_df)
        }
        
        return report
    
    def save_results(self, results_df, output_path=None):
        """Save analysis results to CSV"""
        if output_path is None:
            output_path = DATA_DIR / "processed" / "skill_gap_analysis.csv"
        
        results_df.to_csv(output_path, index=False)
        logger.info(f"Results saved to {output_path}")
        return output_path


# Test with real data
if __name__ == "__main__":
    logger.info("Starting Skill Gap Analysis Test")
    
    # Initialize analyzer
    analyzer = SkillGapAnalyzer()
    
    # Find the most recent jobs CSV
    raw_data_dir = DATA_DIR / "raw"
    csv_files = list(raw_data_dir.glob("jobs_*.csv"))
    
    if not csv_files:
        print("ERROR: No job data found!")
        print(f"Please run the scraper first to collect jobs in {raw_data_dir}")
        sys.exit(1)
    
    # Use most recent file
    latest_csv = max(csv_files, key=lambda p: p.stat().st_mtime)
    print(f"\nAnalyzing jobs from: {latest_csv.name}")
    
    # Analyze all jobs
    results = analyzer.analyze_all_jobs(latest_csv)
    
    # Generate report
    report = analyzer.generate_report(results)
    
    print("\n" + "="*70)
    print("SKILL GAP ANALYSIS REPORT")
    print("="*70)
    print(f"Total jobs analyzed: {report['total_jobs_analyzed']}")
    print(f"Average match: {report['average_match']}%")
    print(f"Best match: {report['best_match']}%")
    print(f"Jobs with >50% match: {report['jobs_above_50_percent']}")
    print(f"Jobs with >70% match: {report['jobs_above_70_percent']}")
    
    print("\n" + "="*70)
    print("TOP 10 SKILLS TO LEARN (by demand)")
    print("="*70)
    for idx, (skill, count) in enumerate(list(report['top_missing_skills'].items())[:10], 1):
        print(f"{idx:2}. {skill.title():<25} (required in {count} jobs)")
    
    print("\n" + "="*70)
    print("YOUR TOP 5 MATCHING JOBS")
    print("="*70)
    top_jobs = analyzer.get_top_matches(results, 5)
    for idx, row in top_jobs.iterrows():
        print(f"\n{row['match_percentage']}% Match - {row['job_title']}")
        print(f"   Company: {row['company']}")
        print(f"   Matched: {', '.join(row['matched_skills'][:5]) if row['matched_skills'] else 'None'}")
        print(f"   Missing: {', '.join(row['missing_skills'][:3]) if row['missing_skills'] else 'None'}")
    
    # Save results
    output_file = analyzer.save_results(results)
    
    print("\n" + "="*70)
    print(f"Full analysis saved to: {output_file}")
    print("="*70)