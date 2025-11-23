"""
Output formatter for search strategy results.
Supports JSON export and human-readable reports.
"""

import json
import logging
from typing import List, Dict
from datetime import datetime

logger = logging.getLogger(__name__)


def format_results(results: List[Dict]) -> Dict:
    """
    Format results into a structured output format.
    
    Args:
        results: List of analysis results
        
    Returns:
        Formatted results dictionary
    """
    total_urls = len(results)
    total_strategies = sum(len(r.get('strategies', [])) for r in results)
    urls_with_strategies = sum(1 for r in results if r.get('strategies'))
    
    formatted = {
        'metadata': {
            'generated_at': datetime.now().isoformat(),
            'total_urls': total_urls,
            'urls_with_strategies': urls_with_strategies,
            'total_strategies': total_strategies,
            'success_rate': f"{(urls_with_strategies / total_urls * 100):.2f}%" if total_urls > 0 else "0%"
        },
        'results': results
    }
    
    return formatted


def save_results(results: Dict, output_file: str):
    """
    Save results to a JSON file.
    
    Args:
        results: Formatted results dictionary
        output_file: Path to output file
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to {output_file}")
        
        # Also generate a human-readable report
        report_file = output_file.replace('.json', '_report.txt')
        generate_report(results, report_file)
        
    except Exception as e:
        logger.error(f"Error saving results to {output_file}: {str(e)}")
        raise


def generate_report(results: Dict, report_file: str):
    """
    Generate a human-readable text report.
    
    Args:
        results: Formatted results dictionary
        report_file: Path to report file
    """
    try:
        with open(report_file, 'w', encoding='utf-8') as f:
            metadata = results.get('metadata', {})
            
            # Header
            f.write("=" * 80 + "\n")
            f.write("SEARCH QUERY STRATEGY EXTRACTION REPORT\n")
            f.write("=" * 80 + "\n\n")
            
            # Metadata
            f.write("SUMMARY\n")
            f.write("-" * 80 + "\n")
            f.write(f"Generated at: {metadata.get('generated_at', 'N/A')}\n")
            f.write(f"Total URLs analyzed: {metadata.get('total_urls', 0)}\n")
            f.write(f"URLs with strategies found: {metadata.get('urls_with_strategies', 0)}\n")
            f.write(f"Total strategies found: {metadata.get('total_strategies', 0)}\n")
            f.write(f"Success rate: {metadata.get('success_rate', '0%')}\n")
            f.write("\n")
            
            # Results
            f.write("DETAILED RESULTS\n")
            f.write("=" * 80 + "\n\n")
            
            for i, result in enumerate(results.get('results', []), 1):
                url = result.get('url', 'Unknown URL')
                strategies = result.get('strategies', [])
                error = result.get('error')
                
                f.write(f"{i}. {url}\n")
                f.write("-" * 80 + "\n")
                
                if error:
                    f.write(f"   Error: {error}\n\n")
                elif strategies:
                    f.write(f"   Found {len(strategies)} search strategy(ies):\n\n")
                    for j, strategy in enumerate(strategies, 1):
                        f.write(f"   Strategy {j}:\n")
                        f.write(f"     Type: {strategy.get('type', 'N/A')}\n")
                        f.write(f"     Pattern: {strategy.get('pattern', 'N/A')}\n")
                        f.write(f"     Method: {strategy.get('method', 'N/A')}\n")
                        if strategy.get('input_name'):
                            f.write(f"     Input Name: {strategy.get('input_name')}\n")
                        f.write(f"     Confidence: {strategy.get('confidence', 'N/A')}\n")
                        f.write(f"     Source: {strategy.get('source', 'N/A')}\n")
                        f.write("\n")
                else:
                    f.write("   No search strategies found.\n\n")
                
                f.write("\n")
            
            f.write("=" * 80 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 80 + "\n")
        
        logger.info(f"Report saved to {report_file}")
        
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        # Don't raise - report generation is optional

