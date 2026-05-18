import pytest
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

LOGIN = "Test001@mail.ru"
PASSWORD = "test1234"


@pytest.fixture
def driver():
    driver = webdriver.Chrome()

    # ========== НЕЯВНОЕ ОЖИДАНИЕ ==========
    driver.implicitly_wait(10)

    driver.get("https://petfriends.skillfactory.ru/login")

    # Явные ожидания для формы логина
    wait = WebDriverWait(driver, 10)

    email_input = wait.until(EC.presence_of_element_located((By.ID, "email")))
    email_input.send_keys(LOGIN)

    password_input = driver.find_element(By.ID, "pass")
    password_input.send_keys(PASSWORD)

    submit_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
    submit_btn.click()

    import time
    time.sleep(2)

    # Переходим на страницу с моими питомцами
    driver.get("https://petfriends.skillfactory.ru/my_pets")

    yield driver
    driver.quit()


def test_my_pets_complete(driver):
    # ========== ЯВНЫЕ ОЖИДАНИЯ ==========
    wait = WebDriverWait(driver, 10)

    # 1. Явное ожидание загрузки таблицы питомцев
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "table.table tbody tr")))

    # 2. Явное ожидание появления статистики пользователя
    wait.until(EC.presence_of_element_located((By.XPATH, "//div[contains(@class, 'left')]")))

    # 1. Количество питомцев из статистики
    stat_text = driver.find_element(By.XPATH, "//div[contains(@class, 'left')]").text
    expected_count = int(re.search(r'Питомцев:\s*(\d+)', stat_text).group(1))

    pet_rows = driver.find_elements(By.CSS_SELECTOR, "table.table tbody tr")
    assert len(pet_rows) == expected_count, \
        f"В таблице {len(pet_rows)} питомцев, в статистике {expected_count}"

    # 2. Фото хотя бы у половины
    pets_with_photo = 0
    for i, row in enumerate(pet_rows, 1):
        # Ищем изображение ВНУТРИ текущей строки
        img = row.find_element(By.CSS_SELECTOR, "th img")
        src = img.get_attribute("src")
        if src and src.strip() != "":
            pets_with_photo += 1

    min_required = expected_count / 2
    assert pets_with_photo >= min_required, \
        f"Фото только у {pets_with_photo} из {expected_count} (нужно ≥ {min_required})"

    # 3. У всех есть имя, порода, возраст
    names = []
    pets_full = []

    for i, row in enumerate(pet_rows, 1):
        cols = row.find_elements(By.TAG_NAME, "td")
        name = cols[0].text.strip()
        breed = cols[1].text.strip()
        age = cols[2].text.strip()

        assert name, f"Питомец {i}: отсутствует имя"
        assert breed, f"Питомец {i}: отсутствует порода"
        assert age, f"Питомец {i}: отсутствует возраст"

        names.append(name)
        pets_full.append((name, breed, age))

    # 4. Все имена уникальны
    assert len(names) == len(set(names)), \
        f"Повторяются имена: {[n for n in names if names.count(n) > 1]}"

    # 5. Нет полных дубликатов
    assert len(pets_full) == len(set(pets_full)), \
        "Есть полностью идентичные питомцы"

    print("\n Все проверки пройдены успешно!")