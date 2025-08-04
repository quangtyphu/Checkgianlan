# login_only.py

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import time

def login():
    print("✅ Mở trang đăng nhập")
    options = Options()
    options.add_experimental_option("detach", True)
    driver = webdriver.Chrome(options=options)

    driver.get("https://cmsdaigia.tele68.com/authentication/login")
    time.sleep(2)

    try:
        # ✅ Dùng selector formcontrolname vì giao diện Angular
        username = driver.find_element(By.CSS_SELECTOR, 'input[formcontrolname="username"]')
        password = driver.find_element(By.CSS_SELECTOR, 'input[formcontrolname="password"]')
        username.send_keys("daigiagia")
        password.send_keys("Iloveyou@12345")

        # ✅ Nút đăng nhập là button có class "login-form-button"
        driver.find_element(By.CSS_SELECTOR, ".login-form-button").click()
        time.sleep(3)

        if "dashboard" in driver.current_url or "profile" in driver.current_url:
            print("✅ Đăng nhập thành công!")
            return driver
        else:
            print("❌ Đăng nhập thất bại!")
            return None
    except Exception as e:
        print("❌ Lỗi khi đăng nhập:", e)
        return None
