import logging
# pyrefly: ignore [missing-import]
from duckduckgo_search import DDGS

logger = logging.getLogger("smart_analyst.tools.web_search")

def search_web(query: str) -> str:
    """
    Searches the web using DuckDuckGo for the given query and returns a formatted text summary.
    Use this tool to find real-time information or search for topics online.
    """
    logger.info(f"Executing web search for: '{query}'")
    try:
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=5)
            if not results:
                return f"No search results found for: {query}"
            
            summary = []
            for i, r in enumerate(results, 1):
                summary.append(
                    f"{i}. Title: {r.get('title')}\n"
                    f"   URL: {r.get('href')}\n"
                    f"   Snippet: {r.get('body')}\n"
                )
            return "\n".join(summary)
    except Exception as e:
        error_msg = f"Error executing web search: {str(e)}"
        logger.error(error_msg)
        return error_msg
