import requests
import time
import json
import os

API_URL = "https://jobboard-api.fastwork.co/api/jobs?page=1&page_size=10&order_by[]=inserted_at&order_directions[]=desc&filters[0][field]=tag_id&filters[0][value]=4c7ee9da-5509-4ff1-b7c2-df81fb2ef06c"
TOKEN = "TOKEN"
PRODUCT_ID = "PRODUCT_ID"

OFFER_DESCRIPTION = """
    ----OFFER_MESSAGE----
"""
OFFER_BUDGET = 7500
OFFER_DAYS = 15

SEEN_FILE = "seen_jobs.json"

if os.path.exists(SEEN_FILE):
    with open(SEEN_FILE, "r", encoding="utf-8") as f:
        seen_jobs = set(json.load(f))
else:
    seen_jobs = set()

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

def submit_offer(job_id: str):
    url = f"https://jobboard-api.fastwork.co/api/jobs/{job_id}/offers"
    payload = {
        "job_freelance_offer": {
            "product_id": PRODUCT_ID,
            "description": OFFER_DESCRIPTION,
            "brief_url": "",
            "budget": OFFER_BUDGET,
            "working_days": OFFER_DAYS,
        }
    }
    res = requests.post(url, headers=HEADERS, json=payload)
    if res.status_code == 201:
        print(f"Success {job_id}")
        return True
    else:
        print(f"Error {res.status_code}: {res.text}")
        return False

def check_new_jobs():
    global seen_jobs
    try:
        res = requests.get(API_URL)
        res.raise_for_status()
        data = res.json().get("data", [])
    except Exception as e:
        print("Error fetching API:", e)
        return

    for job in data:
        job_id = job["id"]
        if job_id not in seen_jobs:
            print(f"New Job: {job['title']} (job_id={job_id})")

            success = submit_offer(job_id)
            if success:
                seen_jobs.add(job_id)

    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(list(seen_jobs), f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    print("Auto Submit Offer...")
    while True:
        check_new_jobs()
        time.sleep(3600)
