import os
from apify_client import ApifyClient

# This looks for the token on your computer, NOT in the code itself
apify_token = os.getenv("APIFY_API_TOKEN")

if not apify_token:
    print("Error: APIFY_API_TOKEN not found! Run 'export APIFY_API_TOKEN=your_token_here' in terminal.")
    exit()

client = ApifyClient(apify_token)

from apify_client import ApifyClient
from pydantic import BaseModel, Field
from typing import List, Optional

# 1. Define what a "CVS Deal" must look like
class CVSDeal(BaseModel):
    title: str
    price: Optional[str] = "Check Store"
    details: Optional[str] = None
    category: Optional[str] = "General"

# 2. Setup your connection
# PASTE YOUR TOKEN BETWEEN THE QUOTES BELOW
MY_APIFY_TOKEN = "APIFY_TOKEN_HERE"
client = ApifyClient(MY_APIFY_TOKEN)

def fetch_cvs_deals():
    print("Connecting to Apify...")
    
    # This calls the CVS Scraper actor
    # Note: 'getdataforme/cvs-scraper' is the specific tool name
    # We provide the starting URL for the CVS Weekly Ad
    # Simplified format: just a list of strings
    run_input = {
        "urls": ["https://www.cvs.com/weeklyad/"],
        "searchLimit": 10
    } # Just get 10 to test
    
    run = client.actor("getdataforme/cvs-scraper").call(run_input=run_input)

    print("Scraping complete! Organizing data...")
    
    # 3. Pull the results and "clean" them with Pydantic
    deals: List[CVSDeal] = []
    for item in client.dataset(run["defaultDatasetId"]).iterate_items():
        # This line turns messy web data into a clean CVSDeal object
        clean_item = CVSDeal(
            title=item.get("title", "Unknown Item"),
            price=item.get("price"),
            details=item.get("description"),
            category=item.get("category")
        )
        deals.append(clean_item)
    
    return deals

if __name__ == "__main__":
    results = fetch_cvs_deals()
    for deal in results:
        print(f"✅ {deal.title} - {deal.price}")
