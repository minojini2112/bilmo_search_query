"""
HTML analyzer module for extracting search query strategies.
"""

import logging
from typing import List, Dict
from strategy_detector import StrategyDetector

logger = logging.getLogger(__name__)


def analyze_html_for_search_strategies(url: str, html_content: str) -> List[Dict]:
    """
    Analyze HTML content to extract search query strategies.
    
    Args:
        url: The original URL
        html_content: The HTML content to analyze
        
    Returns:
        List of detected search strategies
    """
    try:
        detector = StrategyDetector(url, html_content)
        strategies = detector.detect_all()
        
        logger.debug(f"Found {len(strategies)} strategies for {url}")
        return strategies
        
    except Exception as e:
        logger.error(f"Error analyzing HTML for {url}: {str(e)}")
        return []

