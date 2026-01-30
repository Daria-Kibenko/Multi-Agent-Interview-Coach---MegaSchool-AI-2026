import requests
import json

API_KEY = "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"


def test_openrouter_connection():
    """Test basic API connectivity"""

    print("=" * 70)
    print("ТЕСТ ПОДКЛЮЧЕНИЯ К OPENROUTER API")
    print("=" * 70)
    print()

    if API_KEY == "sk-or-v1-afd...d42":
        print("ОШИБКА: Вы не вставили свой API ключ!")
        print()
        print("Откройте этот файл и замените:")
        print('API_KEY = "sk-or-v1-afd...d42"')
        print()
        print("На ваш полный ключ:")
        print('API_KEY = "sk-or-v1-afd[ВАШ_ПОЛНЫЙ_КЛЮЧ]d42"')
        return False

    print(f"API Key: {API_KEY[:20]}...{API_KEY[-6:]}")
    print()

    # Test 1: Llama 3.1 405B
    print("📡 Тест 1: Llama 3.1 405B Instruct (free tier)")
    print("-" * 70)

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/team-alpha/interview-coach",
                "X-Title": "Multi-Agent Interview Coach Test"
            },
            json={
                "model": "meta-llama/llama-3.1-405b-instruct",
                "messages": [
                    {"role": "user", "content": "Скажи 'Привет' на русском языке. Ответь одним словом."}
                ],
                "max_tokens": 50
            },
            timeout=30
        )

        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            print(f"УСПЕХ! Ответ модели: {answer}")
            print()
            return True
        else:
            print(f"ОШИБКА: {response.status_code}")
            print(f"Ответ: {response.text}")
            print()
            return False

    except requests.exceptions.Timeout:
        print("ОШИБКА: Превышено время ожидания (30 сек)")
        print("Попробуйте еще раз через минуту.")
        return False

    except requests.exceptions.RequestException as e:
        print(f"ОШИБКА СЕТИ: {e}")
        print()
        print("Возможные причины:")
        print("  1. Неправильный API ключ")
        print("  2. Нет интернет-соединения")
        print("  3. OpenRouter временно недоступен")
        return False


def test_deepseek():
    """Test DeepSeek model"""

    print("\nТест 2: DeepSeek R1 (alternative free model)")
    print("-" * 70)

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek/deepseek-r1-0528:free",
                "messages": [
                    {"role": "user", "content": "Say hello in Russian. One word only."}
                ],
                "max_tokens": 50
            },
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            print(f"УСПЕХ! Ответ: {answer}")
            print()
            return True
        else:
            print(f"Ошибка {response.status_code}: {response.text}")
            return False

    except Exception as e:
        print(f"Ошибка: {e}")
        return False


def show_usage_stats():
    """Show OpenRouter usage instructions"""

    print("\n" + "=" * 70)
    print("ИНФОРМАЦИЯ О ВАШЕМ АККАУНТЕ")
    print("=" * 70)
    print()
    print("Проверить статистику использования:")
    print("https://openrouter.ai/activity")
    print()
    print("Доступные бесплатные модели:")
    print(" meta-llama/llama-3.1-405b-instruct")
    print("deepseek/deepseek-r1-0528:free")
    print("=" * 70)


def main():
    """Run all tests"""

    success = test_openrouter_connection()

    if not success:
        print("\nИсправьте проблемы выше перед продолжением.")
        return

    test_deepseek()

    show_usage_stats()

    print("\nВСЁ РАБОТАЕТ!")
    print()
    print("Следующие шаги:")
    print("  1. Запустите: python quick_test.py")
    print("  2. Или: python llm_interview_coach.py")

if __name__ == "__main__":
    main()
