"""
Python-based job scraper using BeautifulSoup
Scrapes static job listings from various sources
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from app import app, db, Job, ScraperLog
import re
import time

class JobScraperPython:
    """Python scraper for static job sites"""

    def __init__(self, source_name):
        self.source_name = source_name
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.jobs_found = 0
        self.jobs_saved = 0

    def scrape_generic_jobs(self, url, keywords=['python', 'javascript', 'developer']):
        """
        Generic scraper template - customize for specific sites
        This is a demonstration of scraping techniques
        """
        print(f"Scraping {self.source_name}: {url}")

        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'lxml')

            # Example: Generic job card scraping
            # In production, customize selectors for each site
            job_cards = soup.find_all(['div', 'article'], class_=re.compile(r'job|listing|card'))

            for card in job_cards[:20]:  # Limit to avoid overload
                try:
                    job_data = self._parse_job_card(card, url)
                    if job_data:
                        self._save_job(job_data)
                        self.jobs_found += 1
                except Exception as e:
                    print(f"Error parsing job card: {e}")
                    continue

        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            return False

        return True

    def _parse_job_card(self, card, base_url):
        """Parse individual job card - customize per site"""
        try:
            # Example parsing - adjust selectors for real sites
            title_elem = card.find(['h2', 'h3', 'a'], class_=re.compile(r'title|job'))
            company_elem = card.find(['div', 'span'], class_=re.compile(r'company'))
            location_elem = card.find(['div', 'span'], class_=re.compile(r'location'))

            if not title_elem:
                return None

            title = title_elem.get_text(strip=True)
            company = company_elem.get_text(strip=True) if company_elem else 'Unknown'
            location = location_elem.get_text(strip=True) if location_elem else 'Remote'

            # Extract link
            link = title_elem.get('href') if title_elem.name == 'a' else None
            if link:
                if not link.startswith('http'):
                    link = base_url.rstrip('/') + '/' + link.lstrip('/')
            else:
                link = base_url

            # Detect remote
            text_content = card.get_text().lower()
            is_remote = any(keyword in text_content for keyword in ['remote', 'remoto', 'home'])

            # Extract technologies
            technologies = self._extract_technologies(card.get_text())

            return {
                'title': title,
                'company': company,
                'location': location,
                'url': link,
                'source': self.source_name,
                'technologies': ','.join(technologies),
                'remote': is_remote,
                'posted_date': datetime.utcnow()
            }

        except Exception as e:
            print(f"Parse error: {e}")
            return None

    def _extract_technologies(self, text):
        """Extract technology keywords from text"""
        tech_keywords = [
            'python', 'javascript', 'java', 'react', 'node.js', 'nodejs',
            'vue', 'angular', 'typescript', 'docker', 'kubernetes', 'aws',
            'azure', 'gcp', 'sql', 'mongodb', 'postgresql', 'flask',
            'django', 'fastapi', 'express', 'spring', 'git', 'ci/cd'
        ]

        text_lower = text.lower()
        found_techs = [tech for tech in tech_keywords if tech in text_lower]
        return list(set(found_techs))[:10]  # Limit to 10 unique techs

    def _save_job(self, job_data):
        """Save job to database"""
        with app.app_context():
            # Check if job already exists by URL
            existing = Job.query.filter_by(url=job_data['url']).first()
            if existing:
                print(f"Job already exists: {job_data['title']}")
                return

            job = Job(**job_data)
            db.session.add(job)
            db.session.commit()
            self.jobs_saved += 1
            print(f"✓ Saved: {job_data['title']} at {job_data['company']}")

    def scrape_sample_data(self):
        """
        Create sample job data for demonstration
        In production, replace with actual scraping
        """
        sample_jobs = [
            {
                'title': 'Senior Python Developer',
                'company': 'TechCorp Solutions',
                'location': 'Madrid, Spain',
                'salary': '50.000€ - 70.000€',
                'description': 'We are looking for a Senior Python Developer with experience in Flask, Django, and cloud technologies.',
                'url': f'https://example.com/jobs/python-dev-{int(time.time())}',
                'source': self.source_name,
                'technologies': 'python,flask,django,aws,docker',
                'remote': True,
                'posted_date': datetime.utcnow()
            },
            {
                'title': 'Full Stack JavaScript Developer',
                'company': 'Innovation Labs',
                'location': 'Barcelona, Spain',
                'salary': '45.000€ - 65.000€',
                'description': 'Join our team as a Full Stack Developer working with Node.js, React, and modern technologies.',
                'url': f'https://example.com/jobs/fullstack-js-{int(time.time())}',
                'source': self.source_name,
                'technologies': 'javascript,nodejs,react,mongodb,typescript',
                'remote': True,
                'posted_date': datetime.utcnow()
            },
            {
                'title': 'DevOps Engineer',
                'company': 'CloudTech Inc',
                'location': 'Remote',
                'salary': '55.000€ - 75.000€',
                'description': 'DevOps Engineer needed for managing cloud infrastructure and CI/CD pipelines.',
                'url': f'https://example.com/jobs/devops-{int(time.time())}',
                'source': self.source_name,
                'technologies': 'docker,kubernetes,aws,terraform,python,ci/cd',
                'remote': True,
                'posted_date': datetime.utcnow()
            }
        ]

        for job_data in sample_jobs:
            self._save_job(job_data)
            self.jobs_found += 1
            time.sleep(0.5)  # Small delay

def run_scraper(source='demo', mode='sample'):
    """Run the Python scraper"""
    print(f"🚀 Starting Python scraper for: {source}")

    with app.app_context():
        log = ScraperLog(source=source, status='running')
        db.session.add(log)
        db.session.commit()
        log_id = log.id

    scraper = JobScraperPython(source)

    try:
        if mode == 'sample':
            # Create sample data for demonstration
            scraper.scrape_sample_data()
        else:
            # In production, scrape real sites
            # Example: scraper.scrape_generic_jobs('https://example-jobs.com')
            pass

        with app.app_context():
            log = ScraperLog.query.get(log_id)
            log.status = 'success'
            log.jobs_found = scraper.jobs_found
            log.jobs_saved = scraper.jobs_saved
            log.completed_at = datetime.utcnow()
            db.session.commit()

        print(f"✅ Scraping completed: {scraper.jobs_saved} jobs saved")

    except Exception as e:
        print(f"❌ Scraping failed: {e}")
        with app.app_context():
            log = ScraperLog.query.get(log_id)
            log.status = 'error'
            log.error_message = str(e)
            log.completed_at = datetime.utcnow()
            db.session.commit()

if __name__ == '__main__':
    run_scraper('python-demo', 'sample')
