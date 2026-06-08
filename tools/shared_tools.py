import os
import re

from firecrawl import Firecrawl
from firecrawl.v2.types import Document
from firecrawl.types import ScrapeOptions
from langchain_core.tools import tool
from langgraph.types import Command


@tool
def transfer_to_agent(agent_name: str):
    """
    Transfer to the given agent

    Args:
        agent_name: name of the agent to transfer to, one of 'quiz_agent', 'teacher_agent' or 'feynman_agent'
    """
    return Command(
        goto=agent_name,
        graph=Command.PARENT,
        update={
            "current_agent": agent_name,
        },
    )


@tool
def web_search_tool(query: str):
    """
    Web Search Tool
    Args:
        query: str
            The query to seach the web for.
    Returns
        A list of search result with the website content in Markdown format.
    """
    app = Firecrawl(api_key=os.getenv("FIRECRAWL_API_KEY"))
    response = app.search(
        query=query,
        scrape_options=ScrapeOptions(formats=["markdown"]),
        limit=5,
    )

    if not response.web:
        return "Error using tool."

    cleaned_chunks = []
    for result in response.web:
        if isinstance(result, Document):
            # page was scraped successfully
            title = result.metadata.title
            url = result.metadata.url
            content = result.markdown or ""
        else:
            # SearchResultWeb: scrape blocked/failed, only metadata available
            title = result.title
            url = result.url
            content = result.description or ""

        cleaned = re.sub(r"\\+|\n+", " ", content).strip()
        cleaned = re.sub(r"\[[^\]]+\]\([^\)]+\)|https?://[^\s]+", "", cleaned)
        cleaned_chunks.append({"title": title, "url": url, "markdown": cleaned})

    return cleaned_chunks
