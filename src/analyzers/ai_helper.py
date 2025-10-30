"""
AI Helper - Hugging Face Integration
Provides AI-powered text analysis and generation
"""

from transformers import pipeline
import warnings
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.utils.logger import setup_logger

warnings.filterwarnings('ignore')
logger = setup_logger("ai_helper")


class AIHelper:
    """Wrapper for Hugging Face AI models"""
    
    def __init__(self):
        """Initialize AI model"""
        logger.info("Initializing AI Helper")
        try:
            self.generator = pipeline(
                'text-generation',
                model='distilgpt2',
                device=-1  # Use CPU
            )
            logger.info("AI model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load AI model: {str(e)}")
            raise
    
    def generate_text(self, prompt, max_length=100):
        """
        Generate text using AI
        
        Args:
            prompt: Input text prompt
            max_length: Maximum length of generated text
            
        Returns:
            str: Generated text
        """
        try:
            result = self.generator(
                prompt,
                max_length=max_length,
                num_return_sequences=1,
                pad_token_id=50256,
                truncation=True
            )
            return result[0]['generated_text']
        except Exception as e:
            logger.error(f"Text generation failed: {str(e)}")
            return prompt
    
    def analyze_skill_match(self, user_skills, job_skills):
        """
        Analyze skill match between user and job
        
        Args:
            user_skills: List of user skills
            job_skills: List of required job skills
            
        Returns:
            dict: Match analysis
        """
        user_skills_set = set([s.lower() for s in user_skills])
        job_skills_set = set([s.lower() for s in job_skills])
        
        matched = user_skills_set.intersection(job_skills_set)
        missing = job_skills_set - user_skills_set
        extra = user_skills_set - job_skills_set
        
        match_percentage = (len(matched) / len(job_skills_set) * 100) if job_skills_set else 0
        
        return {
            'match_percentage': round(match_percentage, 1),
            'matched_skills': list(matched),
            'missing_skills': list(missing),
            'extra_skills': list(extra),
            'total_required': len(job_skills_set),
            'total_matched': len(matched)
        }
    
    def generate_learning_recommendation(self, missing_skills):
        """
        Generate learning recommendations for missing skills
        
        Args:
            missing_skills: List of skills to learn
            
        Returns:
            str: Learning recommendation
        """
        if not missing_skills:
            return "You have all the required skills!"
        
        skills_str = ", ".join(missing_skills[:3])  # Top 3 skills
        prompt = f"To improve your data analyst career, you should learn {skills_str}. Here are recommended resources:"
        
        # For now, return structured recommendation
        # In production, you could use AI to generate personalized recommendations
        recommendations = []
        for skill in missing_skills[:5]:
            rec = self._get_skill_resource(skill)
            recommendations.append(rec)
        
        return "\n".join(recommendations)
    
    def _get_skill_resource(self, skill):
        """Get learning resource for a skill"""
        resources = {
            'python': "- Python: Coursera Python for Data Science, DataCamp Python track",
            'sql': "- SQL: Mode Analytics SQL Tutorial, SQLBolt interactive lessons",
            'tableau': "- Tableau: Tableau Public gallery, Tableau Desktop Specialist certification",
            'power bi': "- Power BI: Microsoft Learn Power BI path, Power BI Desktop free version",
            'machine learning': "- Machine Learning: Andrew Ng Coursera ML, Fast.ai practical courses",
            'pandas': "- Pandas: Official pandas documentation, Real Python pandas tutorials",
            'excel': "- Excel: Excel Exposure free courses, Microsoft Excel certification",
            'statistics': "- Statistics: Khan Academy Statistics, StatQuest YouTube channel",
            'r': "- R: R for Data Science book, DataCamp R track"
        }
        
        skill_lower = skill.lower()
        return resources.get(skill_lower, f"- {skill}: Search Coursera, Udemy, or DataCamp for courses")


# Test the AI helper
if __name__ == "__main__":
    logger.info("Testing AI Helper")
    
    ai = AIHelper()
    
    # Test skill matching
    user_skills = ['Python', 'SQL', 'Excel', 'Pandas']
    job_skills = ['Python', 'SQL', 'Tableau', 'Power BI', 'Statistics']
    
    print("\n" + "="*60)
    print("Testing Skill Match Analysis")
    print("="*60)
    print(f"Your skills: {', '.join(user_skills)}")
    print(f"Job requires: {', '.join(job_skills)}")
    
    result = ai.analyze_skill_match(user_skills, job_skills)
    
    print(f"\nMatch: {result['match_percentage']}%")
    print(f"Matched skills: {', '.join(result['matched_skills'])}")
    print(f"Missing skills: {', '.join(result['missing_skills'])}")
    
    print("\n" + "="*60)
    print("Learning Recommendations")
    print("="*60)
    recommendations = ai.generate_learning_recommendation(result['missing_skills'])
    print(recommendations)
    
    print("\n" + "="*60)
    print("AI Helper Test Complete!")
    print("="*60)