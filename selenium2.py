import csv
from pathlib import Path
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

TARGET_URL = (
    "https://www.trendyol.com/pd/hyperx/cloud-iii-s-kablosuz-kulak-ustu-"
    "oyuncu-kulakligi-siyah-kirmizi-p-1047971573/yorumlar"
    "?merchantId=467452&utm_source=aff_t&utm_medium=cpc"
    "&utm_campaign=akakce_urun_listeleme&boutiqueId=61"
)
MAX_REVIEWS = 20
OUTPUT_CSV = Path(__file__).resolve().parent / "yorumlar_tablosu.csv"

NEXT_BUTTON_SELECTORS = [
    "button.pagination-next",
    "a.pagination-next",
    "button[aria-label*='Sonraki']",
    "button[aria-label*='Daha Fazla']",
]

BLOCKED_PHRASES = (
    "kişiden alındı",
    "satıcısından alındı",
    "satıcıdan alındı",
    "bu satıcıdan alanlar",
    "onaylı alıcı",
    "onaylı kullanıcı",
    "devamını oku",
    "daha az göster",
    "faydalı buldum",
    "fotoğraflı yorumlar",
    "önerilen sıralama",
    "yorum yayınlama kriterleri",
    "en yeni",
    "en eski",
    "yorumları",
    "hyperx cloud iii s kablosuz kulak üstü oyuncu kulaklığı",
)

options = Options()
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--start-maximized")
options.page_load_strategy = "eager"

driver = webdriver.Chrome(options=options)
driver.set_page_load_timeout(15)

collected_rows = []
seen_texts = set()


def is_valid_review_text(text):
    cleaned = " ".join(text.split())
    if len(cleaned) < 20:
        return False
    lowered = cleaned.lower()
    if any(phrase in lowered for phrase in BLOCKED_PHRASES):
        return False
    return True


def expand_read_more_buttons():
    buttons = driver.find_elements(By.CSS_SELECTOR, "button.read-more")
    for btn in buttons:
        try:
            if btn.is_displayed():
                driver.execute_script("arguments[0].click();", btn)
        except WebDriverException:
            continue
    if buttons:
        time.sleep(0.4)


def rating_from_star_container(container):
    stars = container.select("div.star-rating-full-star")
    if not stars:
        return "-"
    if len(stars) > 1:
        return f"{min(len(stars), 5)}/5"

    style = (stars[0].get("style") or "").replace(" ", "").lower()
    for prop in ("padding-inline-end:", "padding-right:", "margin-inline-end:", "margin-right:"):
        if prop in style:
            try:
                val_str = style.split(prop)[1].split("px")[0]
                pad_px = float(val_str)
                score = round(max(1.0, min(5.0, 5.0 - (pad_px / 16.7143))))
                return f"{int(score)}/5"
            except ValueError:
                pass

    return "5/5"


def find_review_card(span):
    parent = span.parent
    for _ in range(9):
        if parent is None:
            break
        valid_spans = [
            " ".join(s.get_text(" ", strip=True).split())
            for s in parent.find_all("span")
            if is_valid_review_text(s.get_text(" ", strip=True))
        ]
        if len(set(valid_spans)) > 1:
            break
        if parent.select_one("div.star-rating-star-container.review-stars") or parent.select(
            "div.star-rating-full-star"
        ):
            return parent
        parent = parent.parent
    return None


def extract_rating_from_card(card):
    star_box = card.select_one("div.star-rating-star-container.review-stars")
    if star_box:
        return rating_from_star_container(star_box)
    return rating_from_star_container(card)


def collect_reviews_phase():
    expand_read_more_buttons()
    soup = BeautifulSoup(driver.page_source, "html.parser")

    for span in soup.find_all("span"):
        if len(collected_rows) >= MAX_REVIEWS:
            break

        text_val = " ".join(span.get_text(" ", strip=True).split())
        if not is_valid_review_text(text_val) or text_val in seen_texts:
            continue

        card = find_review_card(span)
        if card is None:
            continue

        rating_val = extract_rating_from_card(card)
        seen_texts.add(text_val)
        collected_rows.append(
            {
                "No": len(collected_rows) + 1,
                "Puan": rating_val,
                "Yorum": text_val,
            }
        )


def scroll_down_and_up_phase(step=550, pause=0.2, max_steps=8):
    last_y = driver.execute_script("return window.scrollY;")
    for _ in range(max_steps):
        driver.execute_script(f"window.scrollBy({{top: {step}, left: 0, behavior: 'auto'}});")
        time.sleep(pause)
        new_y = driver.execute_script("return window.scrollY;")
        if new_y == last_y:
            break
        last_y = new_y

    for _ in range(max_steps):
        current_y = driver.execute_script("return window.scrollY;")
        if current_y <= 0:
            break
        driver.execute_script(f"window.scrollBy({{top: {-step}, left: 0, behavior: 'auto'}});")
        time.sleep(pause)


def click_next_or_more():
    for css_sel in NEXT_BUTTON_SELECTORS:
        try:
            btn = driver.find_element(By.CSS_SELECTOR, css_sel)
            if btn.is_displayed() and btn.is_enabled():
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                time.sleep(0.25)
                btn.click()
                return True
        except (NoSuchElementException, WebDriverException):
            continue

    xpaths = [
        "//button[contains(translate(., 'İIÇĞÖŞÜABCDEFGHJKLMNPRSTUVYZ', 'iiçğöşüabcdefghjklmnprstuvyz'), 'daha fazla')]",
        "//button[contains(translate(., 'İIÇĞÖŞÜABCDEFGHJKLMNPRSTUVYZ', 'iiçğöşüabcdefghjklmnprstuvyz'), 'sonraki')]",
    ]
    for xp in xpaths:
        try:
            btn = driver.find_element(By.XPATH, xp)
            if btn.is_displayed() and btn.is_enabled():
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                time.sleep(0.25)
                btn.click()
                return True
        except (NoSuchElementException, WebDriverException):
            continue

    return False


def save_csv_table(rows, file_path):
    with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["No", "Puan", "Yorum"])
        for row in rows:
            writer.writerow([row["No"], row["Puan"], row["Yorum"]])


def print_console_table(rows):
    print(f"\nToplam çekilen yorum: {len(rows)} (Tablo dosyası: {OUTPUT_CSV.name})\n")
    print(f"{'No':<4} | {'Puan':<8} | {'Yorum'}")
    print("-" * 90)
    for row in rows:
        print(f"{row['No']:<4} | {row['Puan']:<8} | {row['Yorum']}")


try:
    driver.get(TARGET_URL)
    time.sleep(2.5)

    for cookie_id in ("onetrust-accept-btn-handler", "onetrust-reject-all-handler"):
        try:
            cookie_btn = driver.find_element(By.ID, cookie_id)
            if cookie_btn.is_displayed():
                cookie_btn.click()
                time.sleep(0.5)
                break
        except NoSuchElementException:
            pass

    collect_reviews_phase()

    stagnant_rounds = 0
    while len(collected_rows) < MAX_REVIEWS and stagnant_rounds < 3:
        before_count = len(collected_rows)
        scroll_down_and_up_phase(step=550, pause=0.2, max_steps=8)
        time.sleep(0.8)
        if click_next_or_more():
            time.sleep(1.2)
        collect_reviews_phase()

        if len(collected_rows) == before_count:
            stagnant_rounds += 1
        else:
            stagnant_rounds = 0

    if len(collected_rows) >= MAX_REVIEWS:
        scroll_down_and_up_phase(step=550, pause=0.2, max_steps=8)

    save_csv_table(collected_rows, OUTPUT_CSV)
    print_console_table(collected_rows)
    input("\nDurdurmak için Enter'a bas...")

except WebDriverException as e:
    print(f"WebDriver hatası: {e}")
finally:
    try:
        driver.quit()
    except Exception:
        pass
