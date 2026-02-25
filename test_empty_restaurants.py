from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def setup_driver():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--lang=ru-RU')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    return webdriver.Chrome(options=options)

# Тестируем 3 ресторана с "пустым" меню
test_urls = [
    "https://wolt.com/ru/kaz/almaty/restaurant/sushibox-almaty",
    "https://wolt.com/ru/kaz/almaty/restaurant/dve-palochki",
    "https://wolt.com/ru/kaz/almaty/restaurant/kervan"
]

driver = setup_driver()

for url in test_urls:
    print(f"\n{'='*60}")
    print(f"Проверяю: {url}")
    print('='*60)
    
    driver.get(url)
    time.sleep(5)  # Ждем загрузку
    
    # Проверяем, доступен ли ресторан
    try:
        closed_msg = driver.find_elements(By.XPATH, "//*[contains(text(), 'закрыт') or contains(text(), 'недоступен') or contains(text(), 'closed') or contains(text(), 'unavailable')]")
        if closed_msg:
            print("❌ Ресторан ЗАКРЫТ или НЕДОСТУПЕН")
            print(f"Сообщение: {closed_msg[0].text}")
            continue
    except:
        pass
    
    # Скроллим и ищем блюда
    for scroll_attempt in range(5):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)
    
    # Ищем блюда разными селекторами
    dishes = driver.find_elements(By.CSS_SELECTOR, "[data-test-id*='horizontal-item'], [data-test-id*='menu-item'], .sc-bczRLJ, .sc-gsnTZi")
    
    print(f"✅ Найдено блюд: {len(dishes)}")
    
    if dishes:
        print("\nПервые 3 блюда:")
        for i, dish in enumerate(dishes[:3]):
            try:
                name = dish.find_element(By.TAG_NAME, "h3").text
                print(f"  {i+1}. {name}")
            except:
                print(f"  {i+1}. (не удалось прочитать)")

driver.quit()
print("\n" + "="*60)
print("ТЕСТ ЗАВЕРШЕН")
