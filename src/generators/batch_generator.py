"""
Batch Generator - Generate resumes and cover letters for multiple jobs
"""

import pandas as pd
from pathlib import Path
import sys
import ast

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.generators.resume_generator import ResumeGenerator
from src.generators.cover_letter_generator import CoverLetterGenerator
from src.utils.logger import setup_logger
from config import DATA_DIR

logger = setup_logger("batch_generator")


class BatchApplicationGenerator:
    """Generate application materials for multiple jobs"""
    
    def __init__(self):
        """Initialize batch generator"""
        logger.info("Initializing Batch Application Generator")
        self.resume_gen = ResumeGenerator()
        self.cover_letter_gen = CoverLetterGenerator()
        logger.info("Batch generator ready")
    
    def generate_for_job(self, job_row, cover_letter_tone='professional'):
        """
        Generate resume and cover letter for a single job
        
        Args:
            job_row: Pandas Series with job data
            cover_letter_tone: Tone for cover letter
            
        Returns:
            dict: Paths to generated files
        """
        try:
            # Prepare job data
            job_data = {
                'title': job_row['job_title'],
                'company': job_row['company'],
                'location': job_row['location'],
                'link': job_row.get('link', '')
            }
            
            # Prepare skill analysis
            skill_analysis = {
                'matched_skills': ast.literal_eval(job_row['matched_skills']) if isinstance(job_row['matched_skills'], str) else job_row['matched_skills'],
                'missing_skills': ast.literal_eval(job_row['missing_skills']) if isinstance(job_row['missing_skills'], str) else job_row['missing_skills'],
                'match_percentage': job_row['match_percentage']
            }
            
            # Generate resume
            logger.info(f"Generating materials for {job_data['title']} at {job_data['company']}")
            resume = self.resume_gen.generate_resume(job_data, skill_analysis)
            resume_path = self.resume_gen.save_resume(
                resume,
                job_data['title'],
                job_data['company']
            )
            
            # Generate cover letter
            cover_letter = self.cover_letter_gen.generate_cover_letter(
                job_data,
                skill_analysis,
                tone=cover_letter_tone
            )
            cover_letter_path = self.cover_letter_gen.save_cover_letter(
                cover_letter,
                job_data['title'],
                job_data['company'],
                tone=cover_letter_tone
            )
            
            return {
                'job_title': job_data['title'],
                'company': job_data['company'],
                'match_percentage': job_row['match_percentage'],
                'resume_path': str(resume_path),
                'cover_letter_path': str(cover_letter_path),
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"Error generating for {job_row.get('job_title', 'Unknown')}: {str(e)}")
            return {
                'job_title': job_row.get('job_title', 'Unknown'),
                'company': job_row.get('company', 'Unknown'),
                'match_percentage': job_row.get('match_percentage', 0),
                'resume_path': None,
                'cover_letter_path': None,
                'status': 'failed',
                'error': str(e)
            }
    
    def generate_for_top_matches(self, analysis_csv, top_n=5, min_match=50, tone='professional'):
        """
        Generate materials for top matching jobs
        
        Args:
            analysis_csv: Path to skill gap analysis CSV
            top_n: Number of top jobs to generate for
            min_match: Minimum match percentage
            tone: Cover letter tone
            
        Returns:
            pandas.DataFrame: Results summary
        """
        logger.info(f"Generating materials for top {top_n} jobs (min match: {min_match}%)")
        
        # Load analysis
        df = pd.read_csv(analysis_csv)
        
        # Filter by minimum match
        df_filtered = df[df['match_percentage'] >= min_match]
        
        if len(df_filtered) == 0:
            logger.warning(f"No jobs found with match >= {min_match}%")
            df_filtered = df.head(top_n)
            logger.info(f"Using top {top_n} jobs regardless of match percentage")
        
        # Get top N
        top_jobs = df_filtered.head(top_n)
        
        logger.info(f"Generating for {len(top_jobs)} jobs")
        
        # Generate for each job
        results = []
        for idx, row in top_jobs.iterrows():
            result = self.generate_for_job(row, cover_letter_tone=tone)
            results.append(result)
            
            status_emoji = "✅" if result['status'] == 'success' else "❌"
            logger.info(f"{status_emoji} {result['job_title']} at {result['company']} ({result['match_percentage']}%)")
        
        # Create results DataFrame
        results_df = pd.DataFrame(results)
        
        # Save summary
        summary_path = DATA_DIR / "generated" / "batch_summary.csv"
        results_df.to_csv(summary_path, index=False)
        logger.info(f"Summary saved to {summary_path}")
        
        return results_df


# Test batch generator
if __name__ == "__main__":
    logger.info("Testing Batch Application Generator")
    
    # Initialize
    batch_gen = BatchApplicationGenerator()
    
    # Find analysis file
    analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
    
    if not analysis_file.exists():
        print("ERROR: Please run skill_analyzer.py first!")
        sys.exit(1)
    
    print("\n" + "="*70)
    print("BATCH APPLICATION GENERATOR")
    print("="*70)
    print("\nGenerating resumes and cover letters for top 5 matching jobs...")
    print("This may take 1-2 minutes...\n")
    
    # Generate for top 5 jobs
    results = batch_gen.generate_for_top_matches(
        analysis_file,
        top_n=5,
        min_match=0,  # Include all jobs
        tone='professional'
    )
    
    # Display results
    print("\n" + "="*70)
    print("GENERATION COMPLETE")
    print("="*70)
    print(f"Total jobs processed: {len(results)}")
    print(f"Successful: {len(results[results['status'] == 'success'])}")
    print(f"Failed: {len(results[results['status'] == 'failed'])}")
    
    print("\n" + "="*70)
    print("GENERATED MATERIALS SUMMARY")
    print("="*70)
    for idx, row in results.iterrows():
        status_emoji = "✅" if row['status'] == 'success' else "❌"
        print(f"\n{status_emoji} {row['job_title']}")
        print(f"   Company: {row['company']}")
        print(f"   Match: {row['match_percentage']}%")
        if row['status'] == 'success':
            print(f"   Resume: ✓")
            print(f"   Cover Letter: ✓")
    
    print("\n" + "="*70)
    print("All materials saved in data/generated/ folder")
    print("Summary saved in data/generated/batch_summary.csv")
    print("="*70)