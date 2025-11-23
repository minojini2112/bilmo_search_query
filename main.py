"""
Main orchestration script for Search Query Strategy Extractor.
"""

import sys
import logging
from pathlib import Path

from config import DEFAULT_URLS_FILE, DEFAULT_OUTPUT_FILE
from url_reader import read_urls_from_file
from html_retrieval import fetch_html_batch
from html_analyzer import analyze_html_for_search_strategies
from output_formatter import format_results, save_results

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('extraction.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def main():
    """Main execution function with comprehensive error handling."""
    try:
        logger.info("=" * 80)
        logger.info("Starting Search Query Strategy Extraction")
        logger.info("=" * 80)
        
        # Read URLs from file
        logger.info(f"Step 1: Reading URLs from {DEFAULT_URLS_FILE}")
        try:
            urls = read_urls_from_file(DEFAULT_URLS_FILE)
            logger.info(f"✓ Successfully read {len(urls)} URLs from file")
        except FileNotFoundError as e:
            logger.error(f"✗ File not found: {e}")
            logger.error("Please ensure the URLs file exists and try again.")
            sys.exit(1)
        except ValueError as e:
            logger.error(f"✗ No valid URLs found: {e}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"✗ Error reading URLs file: {e}")
            sys.exit(1)
        
        if not urls:
            logger.error("No URLs to process. Exiting.")
            sys.exit(1)
        
        # Fetch HTML content
        logger.info(f"Step 2: Fetching HTML content for {len(urls)} URLs")
        try:
            html_results = fetch_html_batch(urls)
            logger.info(f"✓ Successfully fetched {len(html_results)} HTML pages")
            
            if not html_results:
                logger.warning("No HTML content was retrieved. Cannot proceed with analysis.")
                sys.exit(1)
                
        except Exception as e:
            logger.error(f"✗ Error fetching HTML content: {e}")
            logger.error("Please check your internet connection and API availability.")
            sys.exit(1)
        
        # Analyze HTML for search strategies
        logger.info(f"Step 3: Analyzing HTML for search strategies")
        all_results = []
        successful_analyses = 0
        failed_analyses = 0
        
        for idx, (url, html_content) in enumerate(html_results, 1):
            try:
                logger.debug(f"Analyzing {idx}/{len(html_results)}: {url}")
                strategies = analyze_html_for_search_strategies(url, html_content)
                all_results.append({
                    "url": url,
                    "strategies": strategies
                })
                successful_analyses += 1
                if strategies:
                    logger.info(f"✓ [{idx}/{len(html_results)}] Found {len(strategies)} strategy(ies) for {url}")
                else:
                    logger.debug(f"  [{idx}/{len(html_results)}] No strategies found for {url}")
            except Exception as e:
                failed_analyses += 1
                logger.error(f"✗ [{idx}/{len(html_results)}] Error analyzing {url}: {str(e)}")
                all_results.append({
                    "url": url,
                    "strategies": [],
                    "error": str(e)
                })
        
        logger.info(f"Analysis complete: {successful_analyses} successful, {failed_analyses} failed")
        
        # Format and save results
        logger.info("Step 4: Formatting and saving results")
        try:
            formatted_results = format_results(all_results)
            save_results(formatted_results, DEFAULT_OUTPUT_FILE)
            logger.info(f"✓ Results saved successfully")
        except Exception as e:
            logger.error(f"✗ Error saving results: {e}")
            sys.exit(1)
        
        # Print final summary
        total_strategies = sum(len(r.get("strategies", [])) for r in all_results)
        urls_with_strategies = sum(1 for r in all_results if r.get("strategies"))
        
        logger.info("=" * 80)
        logger.info("PROCESSING COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Total URLs analyzed: {len(all_results)}")
        logger.info(f"URLs with strategies found: {urls_with_strategies}")
        logger.info(f"Total strategies found: {total_strategies}")
        logger.info(f"Results saved to: {DEFAULT_OUTPUT_FILE}")
        logger.info(f"Log file: extraction.log")
        logger.info("=" * 80)
        
    except KeyboardInterrupt:
        logger.warning("\nProcess interrupted by user. Exiting gracefully.")
        sys.exit(130)
    except Exception as e:
        logger.critical(f"Unexpected error in main execution: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

