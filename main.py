from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from playwright.sync_api import sync_playwright
import random
import time

app = FastAPI(title="Instagram Info API")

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

# Aapke Webshare Proxies
PROXIES = [
    {"server": "http://p.webshare.io:80", "username": "dtqypfmr-1", "password": "08w8hteqos2u"},
    {"server": "http://p.webshare.io:80", "username": "dtqypfmr-2", "password": "08w8hteqos2u"},
    {"server": "http://p.webshare.io:80", "username": "dtqypfmr-3", "password": "08w8hteqos2u"},
    {"server": "http://p.webshare.io:80", "username": "dtqypfmr-4", "password": "08w8hteqos2u"},
    {"server": "http://p.webshare.io:80", "username": "dtqypfmr-5", "password": "08w8hteqos2u"},
]

def clean_data(data):
    data.pop("avatarUrlDownloadable", None)
    data.pop("avatarUrlWrapped", None)
    if "bioLinks" in data and isinstance(data["bioLinks"], list):
        for link in data["bioLinks"]:
            link.pop("urlDownloadable", None)
            link.pop("urlWrapped", None)
    return data

def fetch_instagram_data(username: str):
    clean_username = username.strip().lstrip('@')
    chosen_agent = random.choice(USER_AGENTS)
    chosen_proxy = random.choice(PROXIES)
    
    start_time = time.time() 
    
    print(f"--- DEBUG: Starting fetch for @{clean_username} ---")
    print(f"--- DEBUG: Using Proxy {chosen_proxy['username']} ---")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True, 
            args=[
                "--no-sandbox", 
                "--disable-setuid-sandbox", 
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--disable-web-security",
                "--disable-gpu"
            ]
        )
        
        print("--- DEBUG: Browser Launched ---")

        context = browser.new_context(
            user_agent=chosen_agent,
            viewport={"width": 1280, "height": 800},
            proxy=chosen_proxy
        )
        
        page = context.new_page()

        # Cloudflare bypass script
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = { runtime: {} };
        """)

        try:
            print("--- DEBUG: Navigating to igram.world ---")
            page.goto("https://igram.world/", wait_until="domcontentloaded", timeout=60000)
            print("--- DEBUG: Page Loaded Successfully ---")
            
            input_selector = 'input[placeholder*="username" i], input[placeholder*="profile" i], input[type="text"]'
            print("--- DEBUG: Waiting for Input Box ---")
            page.wait_for_selector(input_selector, timeout=60000)
            print("--- DEBUG: Input Box Found ---")
            
            input_element = page.locator(input_selector).first
            input_element.fill(clean_username)
            print(f"--- DEBUG: Filled Username: {clean_username} ---")
            
            print("--- DEBUG: Waiting for API Response (Clicking Enter) ---")
            with page.expect_response(
                lambda r: "api/v2/instagram/userInfo" in r.url and r.status == 200,
                timeout=60000
            ) as response_info:
                input_element.press("Enter")
                
            response = response_info.value
            print("--- DEBUG: API Response Received! ---")
            data = response.json()
            
            browser.close()
            print("--- DEBUG: Browser Closed ---")
            
            end_time = time.time() 
            total_time = round(end_time - start_time, 2)
            
            if "result" in data:
                cleaned_result = clean_data(data["result"])
                print("--- DEBUG: Success! Data Cleaned & Ready ---")
                
                final_response = {
                    "credit": "made by AFT TEAM",
                    "time_taken": f"{total_time} seconds",
                    "data": cleaned_result
                }
                return final_response
            else:
                return {
                    "credit": "made by AFT TEAM",
                    "time_taken": f"{total_time} seconds",
                    "data": data
                }

        except Exception as e:
            print(f"--- DEBUG ERROR: {str(e)} ---")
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
    
    result = fetch_instagram_data(username)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result)
        
    return result
