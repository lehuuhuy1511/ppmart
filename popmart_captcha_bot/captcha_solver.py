import requests
import os
import time

API_KEY = os.getenv("TWO_CAPTCHA_API_KEY")

def solve_hcaptcha(site_key, url):
    print("📤 Gửi yêu cầu giải hCaptcha đến 2captcha...")
    api_url = "http://2captcha.com/in.php"
    payload = {
        "key": API_KEY,
        "method": "hcaptcha",
        "sitekey": site_key,
        "pageurl": url,
        "json": 1
    }
    res = requests.post(api_url, data=payload).json()
    if res.get("status") != 1:
        raise Exception(f"Lỗi gửi CAPTCHA: {res}")

    captcha_id = res["request"]

    # Đợi 2captcha giải
    fetch_url = "http://2captcha.com/res.php"
    for _ in range(30):
        time.sleep(5)
        r = requests.get(fetch_url, params={"key": API_KEY, "action": "get", "id": captcha_id, "json": 1}).json()
        if r.get("status") == 1:
            print("✅ CAPTCHA solved.")
            return r["request"]

    raise Exception("❌ Timeout: Không giải được CAPTCHA kịp thời.")
