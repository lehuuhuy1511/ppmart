import os
import time
import threading
import chromedriver_autoinstaller
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from dotenv import load_dotenv

from detector import is_captcha_present
from captcha_solver import solve_hcaptcha  # cần API key nếu muốn auto solve

# --- Load API key ---
load_dotenv()
API_KEY = os.getenv("TWO_CAPTCHA_API_KEY")

# Link sản phẩm
PRODUCT_URL = "https://www.popmart.com/jp/products/5489/HIRONO-Echo-%E3%82%B7%E3%83%AA%E3%83%BC%E3%82%BA"
LOGIN_URL = f"https://www.popmart.com/jp/user/login?redirect=/products/5489/HIRONO-Echo-%E3%82%B7%E3%83%AA%E3%83%BC%E3%82%BA"

chromedriver_autoinstaller.install()

accounts = [
    {"email": "americadreamboizz@gmail.com", "password": "Muoiadad123", "profile": "/tmp/chrome_profile_1"},
    {"email": "pinkmanala@gmail.com", "password": "Muoiadad123", "profile": "/tmp/chrome_profile_2"},
    {"email": "nguyendiephoang912000@gmail.com", "password": "Muoiadad123", "profile": "/tmp/chrome_profile_3"}
]

def ensure_and_buy_product(driver, account, product_url, retries=5):
    """Vào trang sản phẩm và click nút mua hàng ngay lập tức."""
    wait = WebDriverWait(driver, 20)
    attempt = 0

    while attempt < retries:
        try:
            if product_url not in driver.current_url:
                print(f"⚠️ [{account['email']}] Không ở trang sản phẩm, truy cập lại...")
                driver.get(product_url)
                time.sleep(2)

            # Chờ nút Add to Cart xuất hiện
            buy_btn = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.add-to-cart"))
            )
            buy_btn.click()
            print(f"✅ [{account['email']}] Đã click Mua hàng!")

            # Nếu có checkout, click luôn (nếu cần)
            try:
                checkout_btn = wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button.checkout"))
                )
                checkout_btn.click()
                print(f"✅ [{account['email']}] Đã vào trang Checkout!")
            except TimeoutException:
                print(f"⚠️ [{account['email']}] Không cần checkout hoặc timeout.")

            break  # thành công, thoát vòng lặp

        except TimeoutException:
            attempt += 1
            print(f"⚠️ [{account['email']}] Nút mua hàng chưa xuất hiện, thử lại ({attempt}/{retries})...")
            time.sleep(2)
            driver.refresh()
        except Exception as e:
            print(f"❌ Lỗi khi mua hàng [{account['email']}]: {e}")
            break

def open_chrome_instance(account):
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument(f"--user-data-dir={account['profile']}")
    chrome_options.add_experimental_option("detach", True)

    driver = webdriver.Chrome(service=Service(), options=chrome_options)
    wait = WebDriverWait(driver, 20)

    try:
        print(f"🌐 [{account['email']}] Truy cập trang login...")
        driver.get(LOGIN_URL)
        time.sleep(2)

        # --- Kiểm tra CAPTCHA ---
        if is_captcha_present(driver):
            print(f"⚠️ [{account['email']}] CAPTCHA xuất hiện!")
            try:
                iframes = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "iframe")))
                captcha_iframe = None
                for frame in iframes:
                    src = frame.get_attribute("src")
                    if src and "hcaptcha" in src.lower():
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
                    print("⚠️ Không có API_KEY hoặc không tìm thấy iframe hCaptcha, bỏ qua.")
            except TimeoutException:
                print("⚠️ Không tìm thấy iframe CAPTCHA sau 10s, bỏ qua.")
        else:
            print(f"✅ [{account['email']}] Không có CAPTCHA.")

        # --- Nhập email ---
        email_input = wait.until(EC.presence_of_element_located((By.NAME, "customer[email]")))
        email_input.clear()
        email_input.send_keys(account["email"])

        # --- Click Tiếp tục ---
        continue_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
        continue_btn.click()

        # --- Nhập password ---
        pass_input = wait.until(EC.presence_of_element_located((By.NAME, "customer[password]")))
        pass_input.clear()
        pass_input.send_keys(account["password"])

        # --- Click Login ---
        login_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
        login_btn.click()

        # --- Vào trang sản phẩm và mua luôn ---
        ensure_and_buy_product(driver, account, PRODUCT_URL)

    except TimeoutException as e:
        print(f"❌ Lỗi Timeout khi đăng nhập [{account['email']}]: {e}")
    except Exception as e:
        print(f"❌ Lỗi khác [{account['email']}]: {e}")

    return driver

if __name__ == "__main__":
    drivers = []
    threads = []

    # Mở từng Chrome trong thread riêng
    for acc in accounts:
        t = threading.Thread(target=lambda a=acc: drivers.append(open_chrome_instance(a)))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    print("✅ Tất cả tài khoản đã login và mua hàng xong.")
    input("Nhấn Enter để đóng tất cả trình duyệt...")
    for d in drivers:
        d.quit()
