from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from playwright.sync_api import sync_playwright
import random
import time

app = FastAPI(title="Instagram Story API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SECRET_KEY = "ANSH_PAPA_HAI_SAB_KA"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
]

def fetch_story_data(username: str):
    clean_username = username.strip().lstrip('@')
    chosen_agent = random.choice(USER_AGENTS)
    
    start_time = time.time()
    
    print(f"--- DEBUG: Starting STORY fetch for @{clean_username} ---")

    with sync_playwright() as p:
        # Headless=False taaki browser dikhe, par API me isko True kar sakte hain
        browser = p.chromium.launch(
            headless=True, # API ke liye True rakha hai
            args=[
                "--no-sandbox", 
                "--disable-setuid-sandbox", 
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage"
            ]
        )
        
        context = browser.new_context(
            user_agent=chosen_agent,
            viewport={"width": 1280, "height": 800}
        )
        
        page = context.new_page()

        # Cloudflare bot bypass
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = { runtime: {} };
        """)

        try:
            print("--- DEBUG: Navigating to Story Downloader page ---")
            page.goto("https://igram.world/instagram-story-downloader", wait_until="networkidle", timeout=60000)
            print("--- DEBUG: Page Loaded Successfully ---")
            
            input_selector = 'input[placeholder*="Story or profile link" i]'
            page.wait_for_selector(input_selector, timeout=60000)
            
            input_element = page.locator(input_selector).first
            input_element.fill(clean_username)
            time.sleep(2)
            
            with page.expect_response(
                lambda r: "api/v2/instagram/userInfo" in r.url and r.status == 200,
                timeout=60000
            ) as response_info:
                page.get_by_role("button", name="Download", exact=True).click()
                
            response = response_info.value
            data = response.json()
            
            browser.close()
            
            end_time = time.time()
            total_time = round(end_time - start_time, 2)
            
            if "result" in data:
                cleaned_result = data["result"]
                
                cleaned_result.pop("avatarUrlDownloadable", None)
                cleaned_result.pop("avatarUrlWrapped", None)
                if "bioLinks" in cleaned_result:
                    for link in cleaned_result["bioLinks"]:
                        link.pop("urlDownloadable", None)
                        link.pop("urlWrapped", None)
                
                return {
                    "credit": "made by AFT TEAM",
                    "time_taken": f"{total_time} seconds",
                    "data": cleaned_result
                }
            else:
                return {
                    "credit": "made by AFT TEAM",
                    "error": "Unexpected response format",
                    "time_taken": f"{total_time} seconds"
                }

        except Exception as e:
            browser.close()
            end_time = time.time()
            total_time = round(end_time - start_time, 2)
            return {
                "credit": "made by AFT TEAM",
                "error": str(e),
                "time_taken": f"{total_time} seconds (Failed)"
            }

@app.get("/")
def root():
    return {
        "credit": "made by AFT TEAM",
        "status": "API is running", 
        "usage": "/api?key=ANSH_PAPA_HAI_SAB_KA&username=instagram"
    }

@app.get("/api")
def get_instagram_info(
    key: str = Query(..., description="API Key"),
    username: str = Query(..., description="Instagram Username")
):
    if key != SECRET_KEY:
        raise HTTPException(
            status_code=401, 
            detail={
                "credit": "made by AFT TEAM",
                "error": "Unauthorized: Invalid API Key"
            }
        )
    
    result = fetch_story_data(username)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result)
        
    return result
