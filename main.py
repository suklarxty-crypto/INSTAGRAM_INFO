from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError, Error as PlaywrightError
import random
import time
import traceback
import os
import base64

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

def clean_data(data):
    data.pop("avatarUrlDownloadable", None)
    data.pop("avatarUrlWrapped", None)
    if "bioLinks" in data and isinstance(data["bioLinks"], list):
        for link in data["bioLinks"]:
            link.pop("urlDownloadable", None)
            link.pop("urlWrapped", None)
    return data

def fetch_story_data(username: str):
    clean_username = username.strip().lstrip('@')
    chosen_agent = random.choice(USER_AGENTS)
    
    start_time = time.time()
    current_stage = "Initialization"
    browser = None
    
    print(f"--- DEBUG: Starting STORY fetch for @{clean_username} ---")

    with sync_playwright() as p:
        try:
            # Stage 1: Browser Launch
            current_stage = "Browser Launch"
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox", 
                    "--disable-setuid-sandbox", 
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage"
                ]
            )
            
            # Stage 2: Context Creation
            current_stage = "Context Creation"
            context = browser.new_context(
                user_agent=chosen_agent,
                viewport={"width": 1280, "height": 800}
            )
            
            # Stage 3: Page Creation
            current_stage = "Page Creation"
            page = context.new_page()

            page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                window.chrome = { runtime: {} };
            """)

            # Stage 4: Navigation
            current_stage = "Page Navigation"
            print("--- DEBUG: Navigating to Story Downloader page ---")
            page.goto("https://igram.world/instagram-story-downloader", wait_until="networkidle", timeout=60000)
            print("--- DEBUG: Page Loaded Successfully ---")
            
            # Stage 5: Input Box Wait
            current_stage = "Input Box Wait"
            input_selector = 'input[placeholder*="Story or profile link" i]'
            page.wait_for_selector(input_selector, timeout=60000)
            
            # Stage 6: Fill Username
            current_stage = "Filling Username"
            input_element = page.locator(input_selector).first
            input_element.fill(clean_username)
            time.sleep(2) # Thoda wait taaki site register kare
            
            # Stage 7: Click Download & Wait for API
            current_stage = "Clicking Download & Waiting for API"
            with page.expect_response(
                lambda r: "api/v2/instagram/userInfo" in r.url and r.status == 200,
                timeout=60000
            ) as response_info:
                page.get_by_role("button", name="Download", exact=True).click()
                
            # Stage 8: Parse Response
            current_stage = "Parsing API Response"
            response = response_info.value
            data = response.json()
            
            # Agar sab sahi chala, toh browser band karo
            browser.close()
            browser = None
            
            end_time = time.time()
            total_time = round(end_time - start_time, 2)
            
            if "result" in data:
                cleaned_result = clean_data(data["result"])
                return {
                    "credit": "made by AFT TEAM",
                    "time_taken": f"{total_time} seconds",
                    "data": cleaned_result
                }
            else:
                return {
                    "credit": "made by AFT TEAM",
                    "error": "Unexpected response format from igram.world",
                    "time_taken": f"{total_time} seconds",
                    "raw_data": data
                }

        except PlaywrightTimeoutError as e:
            # Timeout Error Handle karo
            end_time = time.time()
            total_time = round(end_time - start_time, 2)
            
            # Screenshot lo error ke waqt
            screenshot_b64 = ""
            if browser:
                try:
                    page = browser.contexts[0].pages[0] if browser.contexts else None
                    if page:
                        screenshot_bytes = page.screenshot()
                        screenshot_b64 = base64.b64encode(screenshot_bytes).decode('utf-8')
                except:
                    pass
            
            return {
                "credit": "made by AFT TEAM",
                "error": f"Timeout at stage: {current_stage}",
                "details": str(e),
                "screenshot_base64": screenshot_b64 if screenshot_b64 else "Screenshot nahi le paye",
                "time_taken": f"{total_time} seconds (Failed)"
            }
            
        except PlaywrightError as e:
            # Playwright Error Handle karo
            end_time = time.time()
            total_time = round(end_time - start_time, 2)
            return {
                "credit": "made by AFT TEAM",
                "error": f"Playwright Error at stage: {current_stage}",
                "details": str(e),
                "traceback": traceback.format_exc(),
                "time_taken": f"{total_time} seconds (Failed)"
            }
            
        except Exception as e:
            # General Error Handle karo
            end_time = time.time()
            total_time = round(end_time - start_time, 2)
            return {
                "credit": "made by AFT TEAM",
                "error": f"General Error at stage: {current_stage}",
                "details": str(e),
                "traceback": traceback.format_exc(),
                "time_taken": f"{total_time} seconds (Failed)"
            }
            
        finally:
            # Browser close karo agar abhi tak open hai
            if browser:
                try:
                    browser.close()
                except:
                    pass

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
