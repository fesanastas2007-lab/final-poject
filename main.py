import urllib.request

# Створюємо об'єкт-обробник
opener = urllib.request.build_opener()

# Відкриваємо URL (За замовчуванням - GET запит)
response = opener.open("https://httpbin.org/get")

# Читаємо відповідь
print(response.read())
