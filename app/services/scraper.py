import httpx
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright
import json

def clean_html(html_content: str) -> tuple[str, bool]:
    """Removes scripts, styles, navs, footers, etc. Returns (cleaned_text, has_json_ld)."""
    soup = BeautifulSoup(html_content, "html.parser")
    
    embedded_json_states = []
    
    # 1. Check for JSON-LD and application/json
    has_json_ld = False
    for script in soup.find_all("script"):
        script_type = script.get("type", "").lower()
        if script_type == "application/ld+json":
            has_json_ld = True
            if script.string and len(script.string) > 200:
                embedded_json_states.append(script.string.strip())
        elif script_type == "application/json" or script.get("id") == "__NEXT_DATA__":
            if script.string and len(script.string) > 500:
                embedded_json_states.append(script.string.strip())
        elif script.string and ("__NEXT_DATA__" in script.string or "window.__INITIAL_STATE__" in script.string):
            if len(script.string) > 500:
                embedded_json_states.append(script.string.strip())
                
    # Remove irrelevant tags
    for element in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
        element.decompose()
        
    # Get visible text
    text = soup.get_text(separator="\n")
    
    # Compress whitespace
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = '\n'.join(chunk for chunk in chunks if chunk)
    
    # Append embedded states at the end
    if embedded_json_states:
        embedded_json_states.sort(key=len, reverse=True)
        # Only take the largest state object to save tokens
        text += "\n\n--- EMBEDDED STRUCTURED DATA ---\n" + embedded_json_states[0]
            
    return text, has_json_ld

async def fetch_menu_content(url: str) -> tuple[str, str, dict]:
    """
    Fetches the menu content. Returns (cleaned_text, method, debug_info).
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    debug_info = {}
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True, headers=headers) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            raw_html = response.text
            debug_info['http_raw_chars'] = len(raw_html)
            
            text, has_json_ld = clean_html(raw_html)
            debug_info['http_cleaned_chars'] = len(text)
            debug_info['has_json_ld'] = has_json_ld
            
            # Simple heuristic
            if len(text) < 500 or "Please enable JavaScript" in text:
                return await fetch_with_playwright(url, debug_info)
            return text, "http", debug_info
    except Exception as e:
        try:
            return await fetch_with_playwright(url, debug_info)
        except Exception as pw_e:
            raise Exception(f"HTTP Error: {str(e)} | Playwright Error: {str(pw_e)}")

async def fetch_with_playwright(url: str, debug_info: dict = None) -> tuple[str, str, dict]:
    if debug_info is None:
        debug_info = {}
        
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--disable-http2"])
        try:
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await page.wait_for_timeout(3000)
            
            raw_html = await page.content()
            debug_info['playwright_raw_chars'] = len(raw_html)
            
            text, has_json_ld = clean_html(raw_html)
            debug_info['playwright_cleaned_chars'] = len(text)
            debug_info['has_json_ld'] = debug_info.get('has_json_ld', False) or has_json_ld
            
            return text, "playwright", debug_info
        finally:
            await browser.close()
