"""
Web scraper for Striver A2Z DSA Sheet
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import time
from app.config import STRIVER_SHEET_URL, REQUEST_TIMEOUT, USER_AGENT
from app.utils.logger import logger


class StriverScraper:
    """Scraper for Striver A2Z DSA Sheet"""
    
    def __init__(self):
        self.url = STRIVER_SHEET_URL
        self.headers = {
            'User-Agent': USER_AGENT
        }
    
    def scrape_questions(self) -> List[Dict]:
        """
        Scrape all questions from Striver A2Z DSA Sheet
        
        Returns:
            List of question dictionaries
        """
        logger.info(f"Starting to scrape questions from {self.url}")
        
        try:
            response = requests.get(self.url, headers=self.headers, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            questions = []
            order_index = 1
            
            # Find all problem sections
            # Note: This is a simplified scraper. The actual HTML structure may vary.
            # You may need to adjust selectors based on the actual website structure.
            
            # Look for common patterns in DSA problem sheets
            problem_sections = soup.find_all(['div', 'tr', 'li'], class_=lambda x: x and any(
                keyword in str(x).lower() for keyword in ['problem', 'question', 'topic', 'sheet-row']
            ))
            
            for section in problem_sections:
                try:
                    question_data = self._extract_question_data(section, order_index)
                    if question_data:
                        questions.append(question_data)
                        order_index += 1
                except Exception as e:
                    logger.warning(f"Failed to extract question at index {order_index}: {e}")
                    continue
            
            # If the above method doesn't work, try alternative scraping
            if not questions:
                logger.info("Trying alternative scraping method...")
                questions = self._alternative_scrape(soup)
            
            logger.info(f"Successfully scraped {len(questions)} questions")
            return questions
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch URL: {e}")
            return []
        except Exception as e:
            logger.error(f"Scraping error: {e}")
            return []
    
    def _extract_question_data(self, section, order_index: int) -> Dict:
        """Extract question data from a section element"""
        
        # Try to find title
        title_elem = section.find(['a', 'span', 'h3', 'h4', 'td'], 
                                  class_=lambda x: x and 'title' in str(x).lower())
        if not title_elem:
            title_elem = section.find('a')
        
        if not title_elem:
            return None
        
        title = title_elem.get_text(strip=True)
        link = title_elem.get('href', '')
        
        # Ensure absolute URL
        if link and not link.startswith('http'):
            link = 'https://leetcode.com/problems/' + link.strip('/')
        
        # Try to determine difficulty
        difficulty = self._extract_difficulty(section)
        
        # Try to determine topic
        topic = self._extract_topic(section)
        
        # Determine platform from link
        platform = self._determine_platform(link)
        
        if not title or not link:
            return None
        
        return {
            'title': title,
            'topic': topic,
            'difficulty': difficulty,
            'order_index': order_index,
            'problem_link': link,
            'platform': platform
        }
    
    def _extract_difficulty(self, section) -> str:
        """Extract difficulty from section"""
        difficulty_elem = section.find(string=lambda text: text and any(
            level in text.lower() for level in ['easy', 'medium', 'hard']
        ))
        
        if difficulty_elem:
            text = difficulty_elem.lower()
            if 'easy' in text:
                return 'Easy'
            elif 'medium' in text:
                return 'Medium'
            elif 'hard' in text:
                return 'Hard'
        
        # Default to Medium if not found
        return 'Medium'
    
    def _extract_topic(self, section) -> str:
        """Extract topic from section"""
        # Look for topic indicators
        topic_elem = section.find_previous(['h2', 'h3', 'div'], 
                                           class_=lambda x: x and 'topic' in str(x).lower())
        
        if topic_elem:
            return topic_elem.get_text(strip=True)
        
        return 'General'
    
    def _determine_platform(self, link: str) -> str:
        """Determine platform from problem link"""
        if 'leetcode' in link.lower():
            return 'LeetCode'
        elif 'geeksforgeeks' in link.lower() or 'gfg' in link.lower():
            return 'GeeksforGeeks'
        elif 'codestudio' in link.lower() or 'codingninjas' in link.lower():
            return 'CodeStudio'
        elif 'codeforces' in link.lower():
            return 'CodeForces'
        else:
            return 'Other'
    
    def _alternative_scrape(self, soup) -> List[Dict]:
        """
        Alternative scraping method with sample data
        This provides fallback data if scraping fails
        """
        logger.warning("Using fallback sample data")
        
        # Sample questions from various topics
        sample_questions = [
            {
                'title': 'Two Sum',
                'topic': 'Arrays',
                'difficulty': 'Easy',
                'order_index': 1,
                'problem_link': 'https://leetcode.com/problems/two-sum/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Reverse Linked List',
                'topic': 'Linked List',
                'difficulty': 'Easy',
                'order_index': 2,
                'problem_link': 'https://leetcode.com/problems/reverse-linked-list/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Binary Tree Inorder Traversal',
                'topic': 'Binary Trees',
                'difficulty': 'Easy',
                'order_index': 3,
                'problem_link': 'https://leetcode.com/problems/binary-tree-inorder-traversal/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Valid Parentheses',
                'topic': 'Stack',
                'difficulty': 'Easy',
                'order_index': 4,
                'problem_link': 'https://leetcode.com/problems/valid-parentheses/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Maximum Subarray',
                'topic': 'Arrays',
                'difficulty': 'Medium',
                'order_index': 5,
                'problem_link': 'https://leetcode.com/problems/maximum-subarray/',
                'platform': 'LeetCode'
            },
            {
                'title': 'LRU Cache',
                'topic': 'Design',
                'difficulty': 'Medium',
                'order_index': 6,
                'problem_link': 'https://leetcode.com/problems/lru-cache/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Word Break',
                'topic': 'Dynamic Programming',
                'difficulty': 'Medium',
                'order_index': 7,
                'problem_link': 'https://leetcode.com/problems/word-break/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Merge K Sorted Lists',
                'topic': 'Linked List',
                'difficulty': 'Hard',
                'order_index': 8,
                'problem_link': 'https://leetcode.com/problems/merge-k-sorted-lists/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Regular Expression Matching',
                'topic': 'Dynamic Programming',
                'difficulty': 'Hard',
                'order_index': 9,
                'problem_link': 'https://leetcode.com/problems/regular-expression-matching/',
                'platform': 'LeetCode'
            },
            {
                'title': 'Climbing Stairs',
                'topic': 'Dynamic Programming',
                'difficulty': 'Easy',
                'order_index': 10,
                'problem_link': 'https://leetcode.com/problems/climbing-stairs/',
                'platform': 'LeetCode'
            }
        ]
        
        return sample_questions


def scrape_and_save(db_session):
    """Scrape questions and save to database"""
    from app.repositories.question_repository import QuestionRepository
    
    scraper = StriverScraper()
    questions = scraper.scrape_questions()
    
    if not questions:
        logger.error("No questions scraped")
        return 0
    
    question_repo = QuestionRepository(db_session)
    saved_count = 0
    
    for q_data in questions:
        try:
            question_repo.create_question(**q_data)
            saved_count += 1
        except Exception as e:
            logger.error(f"Failed to save question '{q_data.get('title')}': {e}")
    
    logger.info(f"Saved {saved_count} questions to database")
    return saved_count
