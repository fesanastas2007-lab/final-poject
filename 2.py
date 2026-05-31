import re
import requests
from bs4 import BeautifulSoup


class Database:
    """Клас для керування базою даних (списком посилань)."""

    def __init__(self):
        # Як проста БД використовується список.
        # За бажанням його можна замінити на роботу з SQLite або файлом.
        self.urls = [
            "https://wikipedia.org",
            "https://wikipedia.org"
        ]

    def add_url(self, url: str) -> bool:
        """Додає нове посилання, якщо його ще немає в базі."""
        if url not in self.urls:
            self.urls.append(url)
            return True
        return False

    def clear_database(self):
        """Повністю очищає базу даних."""
        self.urls.clear()

    def get_all_urls(self) -> list:
        """Повертає всі збережені посилання."""
        return self.urls


class WebScraper:
    """Клас для завантаження сторінок та підрахунку слів."""

    @staticmethod
    def count_word_on_page(url: str, keyword: str) -> int:
        """Завантажує сторінку, очищає від тегів і рахує кількість згадувань слова."""
        try:
            # Додаємо Header, щоб сайти не блокували запит програми
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            response = requests.get(url, headers=headers, timeout=5)

            if response.status_code != 200:
                return 0

            # Витягуємо лише чистий текст із HTML-коду сторінки
            soup = BeautifulSoup(response.text, 'html.parser')
            page_text = soup.get_text().lower()

            # Рахуємо точні входження слова за допомогою регулярних виразів
            keyword = keyword.lower()
            matches = re.findall(rf'\b{re.escape(keyword)}\b', page_text)
            return len(matches)

        except Exception:
            # Якщо сайт недоступний або сталася помилка — повертаємо 0
            return 0


class SearchEngine:
    """Клас для пошуку та ранжування результатів."""

    def __init__(self, db: Database):
        self.db = db
        self.scraper = WebScraper()

    def search(self, keyword: str) -> list:
        """Шукає слово по всіх сайтах із БД та сортує результати за спаданням."""
        results = []
        urls = self.db.get_all_urls()

        if not urls:
            return []

        print("\n[Пошук...] Будь ласка, зачекайте, триває сканування сторінок...")

        for url in urls:
            count = self.scraper.count_word_on_page(url, keyword)
            if count > 0:
                results.append({"url": url, "count": count})

        # Сортування: сайти з більшою кількістю згадувань будуть першими (Вимога зі слайда)
        results.sort(key=lambda x: x["count"], reverse=True)
        return results


class AppInterface:
    """Клас для взаємодії з користувачем через консольне меню."""

    def __init__(self):
        self.db = Database()
        self.engine = SearchEngine(self.db)

    def run(self):
        """Головний цикл програми."""
        while True:
            print("\n" + "=" * 40)
            print("         МЕНЮ КЕРУВАННЯ ПРОЄКТОМ        ")
            print("=" * 40)
            print("1. Переглянути всі сайти в БД")
            print("2. Додати новий сайт до БД")
            print("3. Очистити базу даних")
            print("4. Виконати пошук та ранжування")
            print("5. Вийти з програми")
            print("=" * 40)

            choice = input("Оберіть дію (1-5): ").strip()

            if choice == "1":
                urls = self.db.get_all_urls()
                print("\n📋 Сайти в базі даних:")
                if not urls:
                    print("База даних порожня.")
                for i, url in enumerate(urls, 1):
                    print(f"{i}. {url}")

            elif choice == "2":
                new_url = input("\nВведіть URL-адресу сайту (наприклад, https://example.com): ").strip()
                if new_url.startswith("http://") or new_url.startswith("https://"):
                    if self.db.add_url(new_url):
                        print("✅ Сайт успішно додано!")
                    else:
                        print("⚠ Цей сайт вже є в базі даних.")
                else:
                    print("❌ Помилка: Некоректний формат посилання. Має починатися з http:// або https://")

            elif choice == "3":
                confirm = input("\nВи впевнені, що хочете очистити БД? (так/ні): ").strip().lower()
                if confirm == "так":
                    self.db.clear_database()
                    print("🗑 Базу даних повністю очищено.")
                else:
                    print("Скасовано.")

            elif choice == "4":
                keyword = input("\nВведіть слово для пошуку: ").strip()
                if not keyword:
                    print("❌ Пошуковий запит не може бути порожнім.")
                    continue

                results = self.engine.search(keyword)

                print(f"\n📊 Результати пошуку для слова '{keyword}':")
                if not results:
                    print("Збігів не знайдено або база даних порожня.")
                else:
                    for rank, res in enumerate(results, 1):
                        print(f"{rank}. {res['url']} — знайдено разів: {res['count']}")

            elif choice == "5":
                print("\nПрограма завершує роботу. Успіхів на презентації проєкту! 👍")
                break
            else:
                print("❌ Некоректний вибір. Спробуйте ще раз.")


# Точка входу в програму
if __name__ == "__main__":
    app = AppInterface()
    app.run()
