"""
LinkedIn Job Scraper - Professional Edition
Scrapes job listings from LinkedIn with robust error handling
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import pandas as pd
import time
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))
from config import SCRAPING_CONFIG, RAW_DATA_DIR, SKILLS_TAXONOMY
from src.utils.logger import setup_logger

logger = setup_logger("scraper")


class LinkedInJobScraper:
    """Professional LinkedIn job scraper with error handling and logging"""
    
    def __init__(self, headless=True):
        """
        Initialize scraper with Chrome WebDriver
        
        Args:
            headless: Run browser in headless mode (default: True)
        """
        logger.info("Initializing LinkedIn Job Scraper")
        self.jobs_data = []
        self.driver = self._setup_driver(headless)
        logger.info("Scraper initialized successfully")
    
    def _setup_driver(self, headless):
        """Configure and return Chrome WebDriver"""
        try:
            chrome_options = Options()
            
            if headless:
                chrome_options.add_argument('--headless')
            
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # Disable unnecessary features for better performance
            chrome_options.add_argument('--disable-images')
            chrome_options.add_argument('--disable-javascript')
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
            
            driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=chrome_options
            )
            
            driver.set_page_load_timeout(30)
            return driver
            
        except Exception as e:
            logger.error(f"Failed to setup WebDriver: {str(e)}")
            raise
    
    def search_jobs(self, job_title, location, num_jobs=50):
        """
        Search for jobs on LinkedIn
        
        Args:
            job_title: Job title to search for
            location: Location to search in
            num_jobs: Maximum number of jobs to scrape
        """
        logger.info(f"Starting job search: '{job_title}' in '{location}'")
        
        try:
            # Build search URL
            search_url = self._build_search_url(job_title, location)
            logger.info(f"Navigating to: {search_url}")
            
            # Load page
            self.driver.get(search_url)
            time.sleep(SCRAPING_CONFIG['wait_time'])
            
            # Scroll to load more jobs
            self._scroll_page(num_jobs)
            
            # Extract job data
            jobs_found = self._extract_all_jobs(num_jobs)
            
            logger.info(f"Successfully scraped {jobs_found} jobs for '{job_title}'")
            
        except TimeoutException:
            logger.error(f"Timeout while loading page for '{job_title}'")
        except Exception as e:
            logger.error(f"Error during search for '{job_title}': {str(e)}")
    
    def _build_search_url(self, job_title, location):
        """Build LinkedIn job search URL"""
        base_url = "https://www.linkedin.com/jobs/search/"
        params = f"?keywords={job_title.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
        return base_url + params
    
    def _scroll_page(self, num_jobs):
        """Scroll page to load more job listings"""
        scroll_count = max(6, num_jobs // 8)
        logger.info(f"Scrolling page {scroll_count} times to load jobs")
        
        for i in range(scroll_count):
            try:
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(SCRAPING_CONFIG['scroll_pause'])
                
                # Try to click "See more jobs" button
                try:
                    see_more = self.driver.find_element(By.XPATH, "//button[contains(text(), 'See more')]")
                    see_more.click()
                    time.sleep(2)
                    logger.info("Clicked 'See more jobs' button")
                except NoSuchElementException:
                    pass
                    
            except Exception as e:
                logger.warning(f"Error during scroll {i+1}: {str(e)}")
    
    def _extract_all_jobs(self, max_jobs):
        """Extract job data from page"""
        soup = BeautifulSoup(self.driver.page_source, 'html.parser')
        job_cards = soup.find_all('div', class_='base-card')
        job_cards = job_cards[:min(max_jobs, len(job_cards))]
        
        logger.info(f"Found {len(job_cards)} job cards on page")
        
        jobs_extracted = 0
        for idx, card in enumerate(job_cards, 1):
            try:
                job_data = self._extract_job_data(card)
                if job_data:
                    self.jobs_data.append(job_data)
                    jobs_extracted += 1
                    logger.debug(f"[{idx}/{len(job_cards)}] Extracted: {job_data['title']}")
            except Exception as e:
                logger.warning(f"[{idx}/{len(job_cards)}] Failed to extract job: {str(e)}")
        
        return jobs_extracted
    
    def _extract_job_data(self, card):
        """
        Extract job details from a job card
        
        Args:
            card: BeautifulSoup job card element
            
        Returns:
            dict: Job data or None if extraction fails
        """
        try:
            # Extract title
            title_elem = card.find('h3', class_='base-search-card__title')
            title = title_elem.text.strip() if title_elem else None
            
            if not title:
                return None
            
            # Extract company
            company_elem = card.find('h4', class_='base-search-card__subtitle')
            company = company_elem.text.strip() if company_elem else "N/A"
            
            # Extract location
            location_elem = card.find('span', class_='job-search-card__location')
            location = location_elem.text.strip() if location_elem else "N/A"
            
            # Extract link
            link_elem = card.find('a', class_='base-card__full-link')
            link = link_elem['href'] if link_elem and 'href' in link_elem.attrs else "N/A"
            
            # Extract description
            desc_elem = card.find('p', class_='base-search-card__snippet')
            description = desc_elem.text.strip() if desc_elem else ""
            
            # Extract date posted
            date_elem = card.find('time', class_='job-search-card__listdate')
            if not date_elem:
                date_elem = card.find('time')
            date_posted = date_elem.text.strip() if date_elem else "N/A"
            
            # Extract skills
            skills = self._extract_skills(title + " " + description)
            
            # Create job data dict
            job_data = {
                'title': title,
                'company': company,
                'location': location,
                'date_posted': date_posted,
                'link': link,
                'description': description,
                'skills_required': skills,
                'scraped_at': datetime.now().isoformat()
            }
            
            return job_data
            
        except Exception as e:
            logger.debug(f"Error extracting job data: {str(e)}")
            return None
    
    def _extract_skills(self, text):
        """Extract skills from text using skills taxonomy"""
        if not text:
            return "N/A"
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in SKILLS_TAXONOMY:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        
        return ', '.join(found_skills) if found_skills else 'N/A'
    
    def remove_duplicates(self):
        """Remove duplicate jobs based on job link"""
        if not self.jobs_data:
            logger.warning("No jobs to deduplicate")
            return
        
        df = pd.DataFrame(self.jobs_data)
        initial_count = len(df)
        df = df.drop_duplicates(subset=['link'], keep='first')
        self.jobs_data = df.to_dict('records')
        removed = initial_count - len(self.jobs_data)
        
        if removed > 0:
            logger.info(f"Removed {removed} duplicates. {len(self.jobs_data)} unique jobs remaining")
    
    def save_to_csv(self, filename=None):
        """
        Save scraped jobs to CSV
        
        Args:
            filename: Output filename (default: auto-generated)
        """
        if not self.jobs_data:
            logger.warning("No jobs to save!")
            return
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = RAW_DATA_DIR / f"jobs_{timestamp}.csv"
        else:
            filename = RAW_DATA_DIR / filename
        
        df = pd.DataFrame(self.jobs_data)
        df.to_csv(filename, index=False)
        logger.info(f"Saved {len(self.jobs_data)} jobs to {filename}")
        
        return filename
    
    def get_statistics(self):
        """Display statistics about scraped jobs"""
        if not self.jobs_data:
            logger.warning("No jobs to analyze!")
            return
        
        df = pd.DataFrame(self.jobs_data)
        
        stats = {
            'total_jobs': len(df),
            'unique_companies': df['company'].nunique(),
            'unique_locations': df['location'].nunique(),
            'top_companies': df['company'].value_counts().head(5).to_dict(),
            'top_locations': df['location'].value_counts().head(5).to_dict()
        }
        
        logger.info(f"Statistics: {stats['total_jobs']} jobs, {stats['unique_companies']} companies")
        return stats
    
    def close(self):
        """Close the browser"""
        try:
            self.driver.quit()
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {str(e)}")


# Test the scraper
if __name__ == "__main__":
    logger.info("Starting scraper test")
    
    scraper = LinkedInJobScraper(headless=True)
    
    try:
        # Test with one search
        scraper.search_jobs(
            job_title="Data Analyst",
            location="Bangalore",
            num_jobs=30
        )
        
        scraper.remove_duplicates()
        stats = scraper.get_statistics()
        
        print(f"\nScraping Complete!")
        print(f"Total jobs: {stats['total_jobs']}")
        print(f"Unique companies: {stats['unique_companies']}")
        
        filename = scraper.save_to_csv()
        print(f"Saved to: {filename}")
        
    except Exception as e:
        logger.error(f"Test failed: {str(e)}")
    finally:
        scraper.close()