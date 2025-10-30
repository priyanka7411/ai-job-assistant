"""
Resume Generator - AI-Powered Resume Customization
Generates tailored resumes for specific job applications
"""

import json
import pandas as pd
from pathlib import Path
from datetime import datetime
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.analyzers.ai_helper import AIHelper
from src.utils.logger import setup_logger
from config import DATA_DIR, TEMPLATES_DIR

logger = setup_logger("resume_generator")


class ResumeGenerator:
    """Generate and customize resumes for job applications"""
    
    def __init__(self, profile_path=None, template_path=None):
        """
        Initialize resume generator
        
        Args:
            profile_path: Path to user profile JSON
            template_path: Path to resume template
        """
        logger.info("Initializing Resume Generator")
        
        if profile_path is None:
            profile_path = DATA_DIR / "my_profile.json"
        if template_path is None:
            template_path = TEMPLATES_DIR / "resume_base.md"
        
        self.profile = self._load_profile(profile_path)
        self.template = self._load_template(template_path)
        self.ai = AIHelper()
        
        logger.info("Resume Generator ready")
    
    def _load_profile(self, profile_path):
        """Load user profile"""
        with open(profile_path, 'r') as f:
            return json.load(f)
    
    def _load_template(self, template_path):
        """Load resume template"""
        with open(template_path, 'r') as f:
            return f.read()
    
    def generate_summary(self, target_role, matched_skills, years_experience=2):
        """
        Generate professional summary tailored to job
        
        Args:
            target_role: Target job role
            matched_skills: Skills that match the job
            years_experience: Years of experience
            
        Returns:
            str: Professional summary
        """
        skills_str = ', '.join(matched_skills[:5]) if matched_skills else "data analysis"
        
        summary = f"Results-driven {target_role} with {years_experience}+ years of experience in {skills_str}. "
        summary += f"Proven track record of delivering actionable insights from complex datasets, "
        summary += f"building predictive models, and creating data visualizations that drive business decisions. "
        summary += f"Strong analytical skills combined with technical expertise and business acumen."
        
        return summary
    
    def optimize_experience_for_ats(self, experience, job_keywords):
        """
        Optimize experience descriptions with job keywords for ATS
        
        Args:
            experience: List of experience dictionaries
            job_keywords: Keywords from job description
            
        Returns:
            str: Formatted experience section
        """
        experience_text = ""
        
        for exp in experience:
            title = exp.get('title', '')
            duration = exp.get('duration', '')
            description = exp.get('description', '')
            
            experience_text += f"### {title}\n"
            experience_text += f"*{duration}*\n\n"
            experience_text += f"{description}\n\n"
        
        return experience_text
    
    def format_projects_with_keywords(self, projects, job_keywords):
        """
        Format projects section with relevant keywords
        
        Args:
            projects: List of project dictionaries
            job_keywords: Keywords from job description
            
        Returns:
            str: Formatted projects section
        """
        projects_text = ""
        
        for project in projects:
            title = project.get('title', '')
            description = project.get('description', '')
            
            projects_text += f"### {title}\n"
            projects_text += f"{description}\n\n"
        
        return projects_text
    
    def generate_resume(self, job_data, skill_analysis):
        """
        Generate complete customized resume
        
        Args:
            job_data: Job information dictionary
            skill_analysis: Skill gap analysis results
            
        Returns:
            str: Formatted resume in Markdown
        """
        logger.info(f"Generating resume for {job_data.get('title', 'Unknown')}")
        
        # Extract profile data
        personal = self.profile['personal_info']
        skills = self.profile['skills']
        experience = self.profile.get('experience', [])
        projects = self.profile.get('projects', [])
        education = self.profile['education']
        certifications = self.profile.get('certifications', [])
        
        # Get matched skills
        matched_skills = skill_analysis.get('matched_skills', [])
        
        # Generate professional summary
        target_role = job_data.get('title', 'Data Analyst')
        summary = self.generate_summary(target_role, matched_skills)
        
        # Format skills sections
        programming_skills = ', '.join(skills.get('programming', []))
        visualization_skills = ', '.join(skills.get('visualization', []))
        ml_skills = ', '.join(skills.get('machine_learning', []))
        analytics_skills = ', '.join(skills.get('analytics', []))
        
        # Combine tools and frameworks
        tools_list = skills.get('tools', []) + skills.get('cloud_and_tools', [])
        tools_skills = ', '.join(tools_list)
        
        # Format experience section
        job_keywords = matched_skills
        experience_section = self.optimize_experience_for_ats(experience, job_keywords)
        
        # Format projects section
        projects_section = self.format_projects_with_keywords(projects, job_keywords)
        
        # Format certifications
        certifications_list = '\n'.join([f"- {cert}" for cert in certifications])
        
        # Fill template
        resume = self.template.format(
            name=personal['name'],
            title=personal['title'],
            email=personal['email'],
            phone=personal.get('phone', ''),
            linkedin=personal['linkedin'],
            linkedin_text='LinkedIn',
            github=personal['github'],
            github_text='GitHub',
            location=personal.get('location', ''),
            summary=summary,
            programming_skills=programming_skills,
            visualization_skills=visualization_skills,
            ml_skills=ml_skills,
            analytics_skills=analytics_skills,
            tools_skills=tools_skills,
            experience_section=experience_section,
            projects_section=projects_section,
            degree=education['degree'],
            institution=education['institution'],
            graduation_year=education['year'],
            cgpa=education.get('cgpa', 'N/A'),
            certifications_list=certifications_list,
            target_role=target_role,
            match_percentage=skill_analysis.get('match_percentage', 0)
        )
        
        logger.info("Resume generated successfully")
        return resume
    
    def save_resume(self, resume_text, job_title, company, output_dir=None):
        """
        Save resume to file
        
        Args:
            resume_text: Resume content
            job_title: Job title
            company: Company name
            output_dir: Output directory
            
        Returns:
            Path: Path to saved resume
        """
        if output_dir is None:
            output_dir = DATA_DIR / "generated" / "resumes"
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create safe filename
        safe_title = "".join(c for c in job_title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_company = "".join(c for c in company if c.isalnum() or c in (' ', '-', '_')).strip()
        timestamp = datetime.now().strftime('%Y%m%d')
        
        filename = f"Resume_{safe_company}_{safe_title}_{timestamp}.md"
        output_path = output_dir / filename
        
        with open(output_path, 'w') as f:
            f.write(resume_text)
        
        logger.info(f"Resume saved to {output_path}")
        return output_path


# Test the resume generator
if __name__ == "__main__":
    logger.info("Testing Resume Generator")
    
    # Initialize generator
    generator = ResumeGenerator()
    
    # Load skill analysis results
    analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
    
    if not analysis_file.exists():
        print("ERROR: Please run skill_analyzer.py first!")
        sys.exit(1)
    
    df = pd.read_csv(analysis_file)
    
    # Get top matching job
    top_job = df.iloc[0]
    
    print("\n" + "="*70)
    print("GENERATING RESUME")
    print("="*70)
    print(f"Job: {top_job['job_title']}")
    print(f"Company: {top_job['company']}")
    print(f"Match: {top_job['match_percentage']}%")
    
    # Prepare job data
    job_data = {
        'title': top_job['job_title'],
        'company': top_job['company'],
        'location': top_job['location']
    }
    
    # Prepare skill analysis
    import ast
    skill_analysis = {
        'matched_skills': ast.literal_eval(top_job['matched_skills']) if isinstance(top_job['matched_skills'], str) else top_job['matched_skills'],
        'missing_skills': ast.literal_eval(top_job['missing_skills']) if isinstance(top_job['missing_skills'], str) else top_job['missing_skills'],
        'match_percentage': top_job['match_percentage']
    }
    
    # Generate resume
    resume = generator.generate_resume(job_data, skill_analysis)
    
    # Save resume
    output_path = generator.save_resume(
        resume,
        job_data['title'],
        job_data['company']
    )
    
    print(f"\n✅ Resume generated and saved!")
    print(f"📄 Location: {output_path}")
    print("\n" + "="*70)
    print("PREVIEW (first 500 characters):")
    print("="*70)
    print(resume[:500] + "...")
    print("\n" + "="*70)