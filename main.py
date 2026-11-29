from fastapi import FastAPI, Query, HTTPException
from fastAPI.middleware.cors import CORSMiddleware
from playwright.sync_api import sync_playwright
import random
import uvicorn
import os

app = FastAPI(title="Instagram Info API")

# CORS enable karo taaki kisi bhi website se access ho sake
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
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0"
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
    
    with sync_playwright() as p:
        # Vercel par headless hona zaroori hai
        browser = p.chromium.launch(
            headless=True, 
            args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
        )
        
        context = browser.new_context(
            user_agent=chosen_agent,
            viewport={"width": 1280, "height": 800}
        )
        page = context.new_page()

        try:
            page.goto("https://igram.world/", wait_until="networkidle", timeout=60000)
            
            input_selector = 'input[placeholder*="username" i], input[placeholder*="profile" i], input[type="text"]'
            page.wait_for_selector(input_selector, timeout=20000)
            
            input_element = page.locator(input_selector).first
            input_element.fill(clean_username)
            
            with page.expect_response(
                lambda r: "api/v2/instagram/userInfo" in r.url and r.status == 200,
                timeout=30000
            ) as response_info:
                input_element.press("Enter")
                
            response = response_info.value
            data = response.json()
            
            browser.close()
            
            if "result" in data:
                return clean_data(data["result"])
            else:
                return data

        except Exception as e:
            browser.close()
            return {"error": str(e)}

@app.get("/")
def root():
    return {"status": "API is running", "usage": "/api?key=ANSH_PAPA_HAI_SAB_KA&username=instagram"}

@app.get("/api")
def get_instagram_info(
    key: str = Query(..., description="API Key"),
    username: str = Query(..., description="Instagram Username")
):
    if key != SECRET_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid API Key")
    
    result = fetch_instagram_data(username)
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
        
    return result

# Vercel ke liye handler
def handler(request):
    # Ye Vercel ke serverless function ke liye wrapper hai
    return app(request)
