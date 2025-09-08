import webbrowser
import platform
import subprocess
import os

def search_web(query: str):
    """
    Perform a web search by opening the default browser to a search URL.
    """
    query = query.strip()
    if not query:
        return "Please provide a search query."
    # Use Google search URL
    search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    try:
        webbrowser.open(search_url)
        return f"Opened browser to search for: {query}"
    except Exception as e:
        return f"Failed to open browser: {e}"

def open_website(url: str):
    """
    Open a website in the default browser.
    """
    url = url.strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return f"Opened website: {url}"
    except Exception as e:
        return f"Failed to open website: {e}"

def take_screenshot(url: str):
    """
    Take a screenshot of a webpage. (Simplified - just open the URL for now)
    Note: Full screenshot requires selenium and webdriver, which may need additional setup.
    """
    # For now, just open the URL
    return open_website(url)
