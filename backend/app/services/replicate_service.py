import replicate
from typing import List, Dict
from loguru import logger

from app.utils.config import settings

class ReplicateService:
    """Service for interacting with Replicate AI models"""
    
    def __init__(self):
        self.client = replicate.Client(api_token=settings.REPLICATE_API_TOKEN)
    
    async def analyze_post_content(self, content: str) -> Dict:
        """
        Analyze a post's content using Llama 2 or similar model
        Extract themes, sentiment, and key statements
        """
        try:
            prompt = f"""Analyze this social media post and provide:
1. Main themes or topics (comma-separated list)
2. Sentiment (positive/negative/neutral with score 0-1)
3. Key statements or claims made
4. Overall tone

Post: {content}

Respond in JSON format:
{{
    "themes": ["theme1", "theme2"],
    "sentiment": {{"label": "positive", "score": 0.85}},
    "statements": ["statement1", "statement2"],
    "tone": "professional/casual/emotional"
}}
"""
            
            output = self.client.run(
                "meta/llama-2-70b-chat:02e509c789964a7ea8736978a43525956ef40397be9033abf9fd2badfe68c9e3",
                input={
                    "prompt": prompt,
                    "max_new_tokens": 500,
                    "temperature": 0.3,
                }
            )
            
            # Parse the output
            result = "".join(output)
            logger.info(f"Replicate analysis result: {result}")
            
            return self._parse_analysis_result(result)
            
        except Exception as e:
            logger.error(f"Error analyzing post with Replicate: {e}")
            return {
                "themes": [],
                "sentiment": {"label": "neutral", "score": 0.5},
                "statements": [],
                "tone": "unknown"
            }
    
    async def extract_recurring_statements(self, posts: List[str]) -> Dict:
        """
        Analyze multiple posts to find recurring statements or themes
        """
        try:
            combined_posts = "\n\n---\n\n".join(posts[:20])  # Limit to prevent token overflow
            
            prompt = f"""Analyze these social media posts and identify:
1. Recurring themes or topics
2. Common statements or phrases
3. Frequency patterns
4. Evolution of messaging over time

Posts:
{combined_posts}

Provide analysis in JSON format:
{{
    "recurring_themes": [{{"theme": "...", "frequency": 5}}],
    "common_statements": ["statement1", "statement2"],
    "patterns": "description of patterns"
}}
"""
            
            output = self.client.run(
                "meta/llama-2-70b-chat:02e509c789964a7ea8736978a43525956ef40397be9033abf9fd2badfe68c9e3",
                input={
                    "prompt": prompt,
                    "max_new_tokens": 800,
                    "temperature": 0.3,
                }
            )
            
            result = "".join(output)
            return self._parse_recurring_analysis(result)
            
        except Exception as e:
            logger.error(f"Error extracting recurring statements: {e}")
            return {
                "recurring_themes": [],
                "common_statements": [],
                "patterns": ""
            }
    
    async def generate_insights(self, analysis_data: Dict) -> str:
        """
        Generate human-readable insights from analysis data
        """
        try:
            prompt = f"""Based on this social media analysis data, generate insights:

Data: {analysis_data}

Provide 3-5 key insights about:
- Posting patterns
- Message consistency
- Engagement trends
- Notable changes or events
"""
            
            output = self.client.run(
                "meta/llama-2-70b-chat:02e509c789964a7ea8736978a43525956ef40397be9033abf9fd2badfe68c9e3",
                input={
                    "prompt": prompt,
                    "max_new_tokens": 400,
                    "temperature": 0.5,
                }
            )
            
            return "".join(output)
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return "Unable to generate insights at this time."
    
    def _parse_analysis_result(self, result: str) -> Dict:
        """Parse the AI analysis result"""
        import json
        import re
        
        # Try to extract JSON from the result
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        
        # Fallback to default structure
        return {
            "themes": [],
            "sentiment": {"label": "neutral", "score": 0.5},
            "statements": [],
            "tone": "unknown"
        }
    
    def _parse_recurring_analysis(self, result: str) -> Dict:
        """Parse recurring statement analysis"""
        import json
        import re
        
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        
        return {
            "recurring_themes": [],
            "common_statements": [],
            "patterns": result
        }

# Singleton instance
replicate_service = ReplicateService()
