import os
import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from dotenv import load_dotenv
import tempfile
from detector import is_captcha_present
from captcha_solver import solve_hcaptcha  # cần API key nếu tự giải

# --- Load API key ---
load_dotenv()
API_KEY = os.getenv("TWO_CAPTCHA_API_KEY")

# --- URL login & sản phẩm ---
LOGIN_URL = "https://www.popmart.com/jp/user/login?redirect=%2Faccount"
PRODUCT_URLS = [
    "https://www.popmart.com/jp/products/5489/HIRONO-Echo-%E3%82%B7%E3%83%AA%E3%83%BC%E3%82%BA"
]

# --- Thông tin tài khoản ---
ACCOUNT = {
    "email": "americadreamboizz@gmail.com",
    "password": "Muoiadad123",
    "profile": "/tmp/chrome_profile_test"
}

chromedriver_autoinstaller.install()

def login_and_solve_captcha(driver, account):
    wait = WebDriverWait(driver, 20)
    print(f"🌐 [{account['email']}] Truy cập trang login...")
    driver.get(LOGIN_URL)
    time.sleep(2)

    # --- Kiểm tra CAPTCHA ---
    if is_captcha_present(driver):
        print(f"⚠️ [{account['email']}] CAPTCHA xuất hiện!")
        try:
            iframes = WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located((By.TAG_NAME, "iframe"))
            )
            captcha_iframe = None
            for frame in iframes:
                src = frame.get_attribute("src")
                if "hcaptcha" in src.lower():
                    captcha_iframe = frame
                    break

            if captcha_iframe and API_KEY:
                site_key = captcha_iframe.get_attribute("src").split("sitekey=")[1].split("&")[0]
                token = solve_hcaptcha(site_key, driver.current_url)

                driver.execute_script("""
                    let textarea = document.querySelector('textarea[name="h-captcha-response"]');
                    if (!textarea) {
                        textarea = document.createElement('textarea');
                        textarea.name = "h-captcha-response";
                        textarea.style.display = "none";
                        document.body.appendChild(textarea);
                    }
                    textarea.value = arguments[0];
                """, token)
                driver.execute_script("document.querySelector('form').submit()")
                time.sleep(3)
                print(f"✅ CAPTCHA đã được giải [{account['email']}].")
            else:
                print("⚠️ Không tìm thấy iframe hCaptcha hoặc không có API_KEY, bỏ qua.")
        except TimeoutException:
            print("⚠️ Không tìm thấy iframe CAPTCHA sau 10s, bỏ qua.")
    else:
        print(f"✅ [{account['email']}] Không có CAPTCHA.")

    # --- Điền email & password ---
    email_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "#email")))
    email_input.clear()
    email_input.send_keys(account["email"])

    pass_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='customer[password]']")))
    pass_input.clear()
    pass_input.send_keys(account["password"])

    # --- Click nút login ---
    continue_btn = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[contains(text(), '次へ') or contains(text(), 'Continue') or contains(text(), 'TIẾP TỤC')]")
    ))
    continue_btn.click()
    time.sleep(1)

    login_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
    login_btn.click()

    # --- Chờ login thành công ---
    wait.until(EC.url_contains("/account"))
    print(f"✅ Đăng nhập thành công [{account['email']}]!")

def check_and_buy(driver, product_url):
    wait = WebDriverWait(driver, 20)
    
    # --- Chuyển hướng sang sản phẩm ---
    driver.execute_script(f"window.location.assign('{product_url}');")
    
    # Chờ trang load xong
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    print(f"🌐 Đã mở trang sản phẩm: {product_url}")

    while True:
        try:
            buy_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '購入')]")))
            print("🛒 Có hàng! Mua ngay...")
            buy_button.click()

            wait.until(EC.url_contains("/cart"))
            print("✅ Đã thêm vào giỏ!")

            checkout_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), '購入手続き')]")))
            checkout_btn.click()
            print("💳 Đang thanh toán...")

            print("🎉 Mua thành công!")
            break
        except:
            print("⏳ Hết hàng, reload lại...")
            time.sleep(2)
            driver.execute_script("window.location.reload();")

if __name__ == "__main__":
    from selenium.webdriver.chrome.options import Options
    import tempfile
    
    from selenium import webdriver

import time
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

# --- Cài ChromeDriver nếu chưa có ---
chromedriver_autoinstaller.install()

# --- Khởi tạo Chrome ---
chrome_options = Options()
chrome_options.add_argument("--start-maximized")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("detach", True)

driver = webdriver.Chrome(service=Service(), options=chrome_options)

# --- Mở trang sản phẩm ---
product_url = "https://www.popmart.com/jp/user/login?redirect=%2Faccount"
driver.get(product_url)
time.sleep(10)

# --- Chuyển hướng sang trang login ---
login_url = "https://www.popmart.com/jp/products/5489/HIRONO-Echo-%E3%82%B7%E3%83%AA%E3%83%BC%E3%82%BA"
driver.get(login_url)
time.sleep(5)

print("Script kết thúc, Chrome vẫn mở.")
