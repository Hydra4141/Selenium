import time
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

login_url = "https://the-internet.herokuapp.com/login"
dynamic_url = "https://the-internet.herokuapp.com/dynamic_controls"

username = "tomsmith"
password = "SuperSecretPassword!"

options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--disable-features=PasswordLeakDetection,SafetyTipUI")
options.add_experimental_option(
    "prefs",
    {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    },
)

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 20)

try:
    driver.get(login_url)
    username_input = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#username")))
    password_input = driver.find_element(By.CSS_SELECTOR, "#password")
    login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")

    username_input.clear()
    username_input.send_keys(username)
    password_input.clear()
    password_input.send_keys(password)
    login_button.click()

    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "#flash")))
    time.sleep(1)

    driver.get(dynamic_url)

    checkbox = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#checkbox-example input[type='checkbox']")))
    if not checkbox.is_selected():
        checkbox.click()

    remove_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#checkbox-example button")))
    remove_button.click()
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "#checkbox-example input[type='checkbox']")))

    enable_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#input-example button")))
    enable_button.click()

    input_box = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#input-example input[type='text']")))
    input_box.clear()
    input_box.send_keys("Selenium pratik")

    input("Çıkmak için Enter'a bas...")
except (NoSuchElementException, TimeoutException, WebDriverException):
    pass
finally:
    try:
        driver.quit()
    except Exception:
        pass
