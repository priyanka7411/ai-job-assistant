"""
Cover Letter Generator - AI-Powered Personalized Cover Letters
Generates tailored cover letters for job applications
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

logger = setup_logger("cover_letter_generator")


class CoverLetterGenerator:
    """Generate personalized cover letters for job applications"""
    
    def __init__(self, profile_path=None, template_path=None):
        """
        Initialize cover letter generator
        
        Args:
            profile_path: Path to user profile JSON
            template_path: Path to cover letter template
        """
        logger.info("Initializing Cover Letter Generator")
        
        if profile_path is None:
            profile_path = DATA_DIR / "my_profile.json"
        if template_path is None:
            template_path = TEMPLATES_DIR / "cover_letter_base.md"
        
        self.profile = self._load_profile(profile_path)
        self.template = self._load_template(template_path)
        self.ai = AIHelper()
        
        logger.info("Cover Letter Generator ready")
    
    def _load_profile(self, profile_path):
        """Load user profile"""
        with open(profile_path, 'r') as f:
            return json.load(f)
    
    def _load_template(self, template_path):
        """Load cover letter template"""
        with open(template_path, 'r') as f:
            return f.read()
    
    def generate_opening(self, job_title, company, tone='professional'):
        """
        Generate opening paragraph
        
        Args:
            job_title: Target job title
            company: Company name
            tone: Tone of the letter (professional, enthusiastic, creative)
            
        Returns:
            str: Opening paragraph
        """
        if tone == 'enthusiastic':
            opening = f"I am thrilled to apply for the {job_title} position at {company}. "
            opening += f"As a passionate data professional with a proven track record in analytics and visualization, "
            opening += f"I am excited about the opportunity to contribute to {company}'s data-driven initiatives."
        
        elif tone == 'creative':
            opening = f"Data tells stories, and I've spent my career learning to listen. "
            opening += f"When I discovered the {job_title} opening at {company}, "
            opening += f"I knew this was the perfect opportunity to bring my analytical storytelling skills to your team."
        
        else:  # professional
            opening = f"I am writing to express my strong interest in the {job_title} position at {company}. "
            opening += f"With my background in data analysis, statistical modeling, and business intelligence, "
            opening += f"I am confident in my ability to contribute effectively to your team."
        
        return opening
    
    def generate_skills_paragraph(self, matched_skills, missing_skills):
        """
        Generate paragraph highlighting relevant skills
        
        Args:
            matched_skills: Skills that match the job
            missing_skills: Skills to learn/develop
            
        Returns:
            str: Skills paragraph
        """
        if not matched_skills:
            matched_skills = ['Python', 'SQL', 'Data Analysis']
        
        skills_text = f"My technical skillset aligns well with your requirements, particularly in {', '.join(matched_skills[:4])}. "
        skills_text += f"I have successfully leveraged these skills to deliver impactful results in my previous projects. "
        
        if matched_skills:
            skills_text += f"Specifically, I have extensive experience with {matched_skills[0]} and {matched_skills[1] if len(matched_skills) > 1 else 'data visualization'}, "
            skills_text += f"which I understand are critical for this role. "
        
        # Mention learning attitude for missing skills
        if missing_skills and len(missing_skills) > 0:
            skills_text += f"I am also actively expanding my expertise in {missing_skills[0]}, "
            skills_text += f"demonstrating my commitment to continuous learning and professional growth."
        
        return skills_text
    
    def generate_achievements_paragraph(self, projects):
        """
        Generate paragraph highlighting achievements
        
        Args:
            projects: List of project dictionaries
            
        Returns:
            str: Achievements paragraph
        """
        if not projects:
            return "Through my professional experience, I have consistently delivered data-driven solutions that create business value."
        
        achievements = "In my recent work, I have achieved measurable results that demonstrate my analytical capabilities. "
        
        # Highlight key projects
        for i, project in enumerate(projects[:2], 1):
            title = project.get('title', '')
            description = project.get('description', '')
            
            # Extract key metrics from description
            if 'processed' in description.lower() or 'analyzed' in description.lower():
                achievements += f"For example, in my {title} project, I {description[:100]}... "
        
        achievements += "These experiences have equipped me with the ability to translate complex data into actionable business insights."
        
        return achievements
    
    def generate_closing(self, company, job_title, tone='professional'):
        """
        Generate closing paragraph
        
        Args:
            company: Company name
            job_title: Job title
            tone: Tone of the letter
            
        Returns:
            str: Closing paragraph
        """
        if tone == 'enthusiastic':
            closing = f"I am genuinely excited about the possibility of joining {company} and contributing to your data initiatives. "
            closing += f"I would welcome the opportunity to discuss how my skills and passion for data analytics "
            closing += f"can help drive {company}'s success. Thank you for considering my application!"
        
        elif tone == 'creative':
            closing = f"I believe that great data analysis is about asking the right questions and telling compelling stories with numbers. "
            closing += f"I would love to bring this approach to {company}. "
            closing += f"I look forward to the possibility of discussing this opportunity with you."
        
        else:  # professional
            closing = f"I am confident that my analytical skills, technical expertise, and proven track record "
            closing += f"make me a strong candidate for the {job_title} position at {company}. "
            closing += f"I would appreciate the opportunity to discuss how I can contribute to your team. "
            closing += f"Thank you for your time and consideration."
        
        return closing
    
    def generate_cover_letter(self, job_data, skill_analysis, tone='professional'):
        """
        Generate complete cover letter
        
        Args:
            job_data: Job information dictionary
            skill_analysis: Skill gap analysis results
            tone: Tone of the letter (professional, enthusiastic, creative)
            
        Returns:
            str: Formatted cover letter
        """
        logger.info(f"Generating cover letter for {job_data.get('title', 'Unknown')} with tone: {tone}")
        
        # Extract data
        personal = self.profile['personal_info']
        projects = self.profile.get('projects', [])
        job_title = job_data.get('title', 'Data Analyst')
        company = job_data.get('company', 'the Company')
        job_location = job_data.get('location', '')
        
        # Get skills from analysis
        matched_skills = skill_analysis.get('matched_skills', [])
        missing_skills = skill_analysis.get('missing_skills', [])
        match_percentage = skill_analysis.get('match_percentage', 0)
        
        # Generate each section
        opening = self.generate_opening(job_title, company, tone)
        body_skills = self.generate_skills_paragraph(matched_skills, missing_skills)
        body_achievements = self.generate_achievements_paragraph(projects)
        closing = self.generate_closing(company, job_title, tone)
        
        # Fill template
        cover_letter = self.template.format(
            name=personal['name'],
            email=personal['email'],
            phone=personal.get('phone', ''),
            location=personal.get('location', ''),
            date=datetime.now().strftime('%B %d, %Y'),
            company=company,
            job_location=job_location,
            opening=opening,
            body_skills=body_skills,
            body_achievements=body_achievements,
            closing=closing,
            job_title=job_title,
            match_percentage=match_percentage
        )
        
        logger.info("Cover letter generated successfully")
        return cover_letter
    
    def save_cover_letter(self, letter_text, job_title, company, tone='professional', output_dir=None):
        """
        Save cover letter to file
        
        Args:
            letter_text: Cover letter content
            job_title: Job title
            company: Company name
            tone: Tone used
            output_dir: Output directory
            
        Returns:
            Path: Path to saved cover letter
        """
        if output_dir is None:
            output_dir = DATA_DIR / "generated" / "cover_letters"
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Create safe filename
        safe_title = "".join(c for c in job_title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_company = "".join(c for c in company if c.isalnum() or c in (' ', '-', '_')).strip()
        timestamp = datetime.now().strftime('%Y%m%d')
        
        filename = f"CoverLetter_{safe_company}_{safe_title}_{tone}_{timestamp}.md"
        output_path = output_dir / filename
        
        with open(output_path, 'w') as f:
            f.write(letter_text)
        
        logger.info(f"Cover letter saved to {output_path}")
        return output_path


# Test the cover letter generator
if __name__ == "__main__":
    logger.info("Testing Cover Letter Generator")
    
    # Initialize generator
    generator = CoverLetterGenerator()
    
    # Load skill analysis results
    analysis_file = DATA_DIR / "processed" / "skill_gap_analysis.csv"
    
    if not analysis_file.exists():
        print("ERROR: Please run skill_analyzer.py first!")
        sys.exit(1)
    
    df = pd.read_csv(analysis_file)
    
    # Get top matching job
    top_job = df.iloc[0]
    
    print("\n" + "="*70)
    print("GENERATING COVER LETTERS (3 TONES)")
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
    
    # Generate cover letters in different tones
    tones = ['professional', 'enthusiastic', 'creative']
    
    for tone in tones:
        print(f"\n{'='*70}")
        print(f"Generating {tone.upper()} tone cover letter...")
        print(f"{'='*70}")
        
        letter = generator.generate_cover_letter(job_data, skill_analysis, tone)
        output_path = generator.save_cover_letter(
            letter,
            job_data['title'],
            job_data['company'],
            tone
        )
        
        print(f"✅ {tone.capitalize()} cover letter saved!")
        print(f"📄 Location: {output_path}")
        
        print(f"\nPREVIEW ({tone} tone):")
        print("-" * 70)
        print(letter[:300] + "...\n")
    
    print("\n" + "="*70)
    print("✅ All 3 cover letters generated successfully!")
    print("="*70)