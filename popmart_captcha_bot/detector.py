from selenium.webdriver.common.by import By
import time

def is_captcha_present(driver):
    """
    Kiểm tra xem trang có CAPTCHA không.
    Hỗ trợ phát hiện text, iframe của hCaptcha / Cloudflare Turnstile.
    """
    time.sleep(2)  # đợi CAPTCHA render
    page_source = driver.page_source.lower()

    # Kiểm tra theo text
    captcha_keywords = ["verify you are human", "captcha", "i am not a robot"]
    if any(keyword in page_source for keyword in captcha_keywords):
        print("⚠️ CAPTCHA text detected in page.")
        return True

    # Kiểm tra theo iframe
    iframes = driver.find_elements(By.TAG_NAME, "iframe")
    for iframe in iframes:
        src = iframe.get_attribute("src") or ""
        if any(keyword in src.lower() for keyword in ["captcha", "turnstile", "hcaptcha"]):
            print(f"[DEBUG] Found captcha iframe: {src}")
            return True

    print("✅ No CAPTCHA detected.")
    return False
