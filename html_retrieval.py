"""
HTML retrieval module using the URL-to-HTML converter API.
Supports batch processing with error handling and retry logic.
"""

import json
import logging
import time
import requests
from typing import List, Tuple

from config import API_URL, API_TIMEOUT, BATCH_SIZE, MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger(__name__)


def fetch_html_batch(urls: List[str]) -> List[Tuple[str, str]]:
    """
    Fetch HTML content for a batch of URLs using the API.
    
    Args:
        urls: List of URLs to fetch
        
    Returns:
        List of tuples (url, html_content) for successfully fetched URLs
    """
    results = []
    
    # Process URLs in batches
    for i in range(0, len(urls), BATCH_SIZE):
        batch = urls[i:i + BATCH_SIZE]
        logger.info(f"Processing batch {i // BATCH_SIZE + 1} ({len(batch)} URLs)")
        
        batch_results = _fetch_batch_with_retry(batch)
        results.extend(batch_results)
    
    return results


def _fetch_batch_with_retry(urls: List[str]) -> List[Tuple[str, str]]:
    """Fetch a batch of URLs with retry logic."""
    for attempt in range(MAX_RETRIES):
        try:
            return _fetch_batch(urls)
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                logger.warning(f"Batch fetch attempt {attempt + 1} failed: {str(e)}. Retrying...")
                time.sleep(RETRY_DELAY * (attempt + 1))  # Exponential backoff
            else:
                logger.error(f"Batch fetch failed after {MAX_RETRIES} attempts: {str(e)}")
                # Return empty results for this batch
                return []


def _fetch_batch(urls: List[str]) -> List[Tuple[str, str]]:
    """
    Make API request to fetch HTML for a batch of URLs.
    
    Args:
        urls: List of URLs to fetch
        
    Returns:
        List of tuples (url, html_content) for successfully fetched URLs
    """
    logger.info(f"Sending {len(urls)} URLs to API: {API_URL}")
    
    try:
        response = requests.post(
            API_URL,
            json={"urls": urls},
            timeout=API_TIMEOUT
        )
        
        if response.status_code != 200:
            raise Exception(f"API returned status {response.status_code}: {response.text}")
        
        data = response.json()
        
        # Extract successful results
        results = []
        for result in data.get("results", []):
            if result.get("status") == "success":
                url = result.get("url")
                html = result.get("html", "")
                if url and html:
                    results.append((url, html))
                    logger.debug(f"Successfully fetched HTML for {url} ({len(html)} bytes)")
                else:
                    logger.warning(f"Missing URL or HTML in result: {result}")
            else:
                error = result.get("error", "Unknown error")
                logger.warning(f"Failed to fetch {result.get('url', 'unknown')}: {error}")
        
        # Log summary
        summary = data.get("summary", {})
        logger.info(
            f"Batch complete: {summary.get('success', 0)}/{summary.get('total', 0)} "
            f"successful ({summary.get('success_rate', 0):.2f}%)"
        )
        
        return results
        
    except requests.exceptions.Timeout:
        raise Exception(f"API request timed out after {API_TIMEOUT} seconds")
    except requests.exceptions.RequestException as e:
        raise Exception(f"API request failed: {str(e)}")
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse API response: {str(e)}")
    except Exception as e:
        raise Exception(f"Unexpected error during API request: {str(e)}")

