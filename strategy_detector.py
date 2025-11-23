"""
Core detection algorithms for finding search query strategies in HTML.
"""

import re
import logging
from urllib.parse import urljoin, urlparse, parse_qs, urlencode
from bs4 import BeautifulSoup
from typing import List, Dict, Optional

from config import SEARCH_KEYWORDS, CONFIDENCE_HIGH, CONFIDENCE_MEDIUM, CONFIDENCE_LOW

logger = logging.getLogger(__name__)


class StrategyDetector:
    """Detects search query strategies from HTML content."""
    
    def __init__(self, base_url: str, html_content: str):
        self.base_url = base_url
        self.html_content = html_content
        # Try lxml first, fallback to html.parser
        try:
            self.soup = BeautifulSoup(html_content, 'lxml')
        except Exception:
            logger.warning("lxml parser not available, using html.parser")
            self.soup = BeautifulSoup(html_content, 'html.parser')
        self.strategies = []
    
    def detect_all(self) -> List[Dict]:
        """Run all detection methods and return normalized strategies."""
        # Form-based detection (highest confidence)
        self._detect_form_based()
        
        # Query parameter pattern analysis
        self._detect_query_patterns()
        
        # Advanced detection strategies
        self._detect_advanced_patterns()
        
        # Normalize and deduplicate
        return self._normalize_strategies()
    
    def _detect_form_based(self):
        """Detect search strategies from HTML forms."""
        forms = self.soup.find_all('form')
        
        for form in forms:
            action = form.get('action', '')
            method = form.get('method', 'GET').upper()
            
            # Find search input fields
            search_inputs = self._find_search_inputs(form)
            
            if not search_inputs:
                continue
            
            # Build strategy for each search input
            for input_field in search_inputs:
                input_name = input_field.get('name', '')
                input_type = input_field.get('type', 'text')
                
                if not input_name:
                    continue
                
                # Build query URL pattern
                if method == 'GET':
                    # For GET forms, use action URL with query parameter
                    pattern = self._build_query_pattern(action, input_name)
                else:
                    # For POST forms, we can't easily determine the result URL
                    # But we can still note the form action
                    pattern = self._build_query_pattern(action, input_name)
                
                strategy = {
                    'type': 'form_action',
                    'pattern': pattern,
                    'method': method,
                    'input_name': input_name,
                    'input_type': input_type,
                    'confidence': CONFIDENCE_HIGH,
                    'source': 'form_detection'
                }
                
                self.strategies.append(strategy)
                logger.debug(f"Found form-based strategy: {pattern}")
    
    def _find_search_inputs(self, form) -> List:
        """Find search-related input fields within a form."""
        search_inputs = []
        
        # Direct search for input fields
        inputs = form.find_all('input')
        
        for input_field in inputs:
            input_type = input_field.get('type', '').lower()
            input_name = input_field.get('name', '').lower()
            input_id = input_field.get('id', '').lower()
            input_class = ' '.join(input_field.get('class', [])).lower()
            placeholder = input_field.get('placeholder', '').lower()
            
            # Check if it's a search input
            is_search = False
            
            # Type-based detection
            if input_type in ['search', 'text']:
                # Check name, id, class, or placeholder for search keywords
                search_text = f"{input_name} {input_id} {input_class} {placeholder}"
                if any(keyword in search_text for keyword in SEARCH_KEYWORDS):
                    is_search = True
            
            if is_search:
                search_inputs.append(input_field)
        
        return search_inputs
    
    def _detect_query_patterns(self):
        """Analyze URLs and links for query parameter patterns."""
        # Find all links that might be search-related
        links = self.soup.find_all('a', href=True)
        
        for link in links:
            href = link.get('href', '')
            if not href:
                continue
            
            # Check if link text or href contains search keywords
            link_text = link.get_text().lower()
            href_lower = href.lower()
            
            if any(keyword in href_lower or keyword in link_text for keyword in SEARCH_KEYWORDS):
                # Try to extract query pattern
                pattern = self._extract_query_pattern_from_url(href)
                if pattern:
                    strategy = {
                        'type': 'link_pattern',
                        'pattern': pattern,
                        'method': 'GET',
                        'input_name': self._extract_query_param_name(href),
                        'confidence': CONFIDENCE_MEDIUM,
                        'source': 'link_analysis'
                    }
                    self.strategies.append(strategy)
                    logger.debug(f"Found link-based pattern: {pattern}")
    
    def _detect_advanced_patterns(self):
        """Advanced detection: JavaScript, meta tags, common patterns."""
        # Meta tag analysis (OpenSearch)
        self._detect_opensearch_meta()
        
        # JavaScript analysis
        self._detect_javascript_patterns()
        
        # Common pattern library matching
        self._detect_common_patterns()
    
    def _detect_opensearch_meta(self):
        """Detect OpenSearch descriptors in meta tags."""
        # Look for OpenSearch description
        opensearch_link = self.soup.find('link', {'type': 'application/opensearchdescription+xml'})
        if opensearch_link:
            href = opensearch_link.get('href', '')
            if href:
                pattern = self._build_absolute_url(href)
                strategy = {
                    'type': 'opensearch',
                    'pattern': pattern,
                    'method': 'GET',
                    'confidence': CONFIDENCE_HIGH,
                    'source': 'opensearch_meta'
                }
                self.strategies.append(strategy)
                logger.debug(f"Found OpenSearch descriptor: {pattern}")
    
    def _detect_javascript_patterns(self):
        """Extract search URLs from inline JavaScript."""
        scripts = self.soup.find_all('script')
        
        for script in scripts:
            if not script.string:
                continue
            
            script_text = script.string
            
            # Look for common search URL patterns in JavaScript
            patterns = [
                r'["\']([^"\']*search[^"\']*\?[^"\']*q[^"\']*={[^}]*})["\']',
                r'["\']([^"\']*search[^"\']*\?[^"\']*query[^"\']*={[^}]*})["\']',
                r'["\']([^"\']*\/s\?[^"\']*k[^"\']*={[^}]*})["\']',
                r'url\s*[:=]\s*["\']([^"\']*search[^"\']*)["\']',
            ]
            
            for pattern in patterns:
                matches = re.finditer(pattern, script_text, re.IGNORECASE)
                for match in matches:
                    url_pattern = match.group(1)
                    # Try to normalize it
                    normalized = self._normalize_js_url_pattern(url_pattern)
                    if normalized:
                        strategy = {
                            'type': 'javascript_pattern',
                            'pattern': normalized,
                            'method': 'GET',
                            'confidence': CONFIDENCE_LOW,
                            'source': 'javascript_analysis'
                        }
                        self.strategies.append(strategy)
                        logger.debug(f"Found JavaScript pattern: {normalized}")
    
    def _detect_common_patterns(self):
        """Match against known common search patterns."""
        base_domain = urlparse(self.base_url).netloc.lower()
        
        # Known patterns for popular sites
        common_patterns = {
            'google.com': '/search?q={query}',
            'amazon.': '/s?k={query}',
            'youtube.com': '/results?search_query={query}',
            'github.com': '/search?q={query}',
            'stackoverflow.com': '/search?q={query}',
        }
        
        for domain_key, pattern in common_patterns.items():
            if domain_key in base_domain:
                full_pattern = self._build_absolute_url(pattern)
                strategy = {
                    'type': 'common_pattern',
                    'pattern': full_pattern,
                    'method': 'GET',
                    'confidence': CONFIDENCE_MEDIUM,
                    'source': 'common_pattern_library'
                }
                self.strategies.append(strategy)
                logger.debug(f"Found common pattern: {full_pattern}")
    
    def _build_query_pattern(self, action_url: str, param_name: str) -> str:
        """Build a query URL pattern from form action and parameter name."""
        # Make URL absolute
        absolute_url = self._build_absolute_url(action_url)
        
        # Parse URL to add query parameter
        parsed = urlparse(absolute_url)
        query_params = parse_qs(parsed.query)
        
        # Add or replace the query parameter with placeholder
        query_params[param_name] = ['{query}']
        
        # Rebuild URL
        new_query = urlencode(query_params, doseq=True)
        pattern = f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{new_query}"
        
        return pattern
    
    def _extract_query_pattern_from_url(self, url: str) -> Optional[str]:
        """Extract query pattern from a URL."""
        absolute_url = self._build_absolute_url(url)
        parsed = urlparse(absolute_url)
        
        if not parsed.query:
            return None
        
        # Check if query contains search-related parameters
        query_params = parse_qs(parsed.query)
        search_params = [k for k in query_params.keys() if any(kw in k.lower() for kw in SEARCH_KEYWORDS)]
        
        if search_params:
            # Replace first search param with placeholder
            param_name = search_params[0]
            query_params[param_name] = ['{query}']
            new_query = urlencode(query_params, doseq=True)
            return f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{new_query}"
        
        return None
    
    def _extract_query_param_name(self, url: str) -> str:
        """Extract the query parameter name from a URL."""
        parsed = urlparse(url)
        query_params = parse_qs(parsed.query)
        search_params = [k for k in query_params.keys() if any(kw in k.lower() for kw in SEARCH_KEYWORDS)]
        return search_params[0] if search_params else ''
    
    def _normalize_js_url_pattern(self, pattern: str) -> Optional[str]:
        """Normalize a JavaScript URL pattern."""
        # Remove JavaScript template syntax and normalize
        pattern = pattern.replace('${', '{').replace('}', '}')
        pattern = re.sub(r'\{[^}]*\}', '{query}', pattern)
        
        # Make absolute if relative
        return self._build_absolute_url(pattern)
    
    def _build_absolute_url(self, url: str) -> str:
        """Convert relative URL to absolute URL."""
        if not url:
            return self.base_url
        
        # If already absolute, return as is
        if url.startswith(('http://', 'https://')):
            return url
        
        # Join with base URL
        return urljoin(self.base_url, url)
    
    def _normalize_strategies(self) -> List[Dict]:
        """Normalize, deduplicate, and rank strategies."""
        if not self.strategies:
            return []
        
        # Deduplicate by pattern
        seen_patterns = set()
        unique_strategies = []
        
        for strategy in self.strategies:
            pattern = strategy.get('pattern', '')
            if pattern and pattern not in seen_patterns:
                seen_patterns.add(pattern)
                unique_strategies.append(strategy)
        
        # Sort by confidence (high > medium > low)
        confidence_order = {CONFIDENCE_HIGH: 3, CONFIDENCE_MEDIUM: 2, CONFIDENCE_LOW: 1}
        unique_strategies.sort(
            key=lambda x: confidence_order.get(x.get('confidence', CONFIDENCE_LOW), 0),
            reverse=True
        )
        
        return unique_strategies

