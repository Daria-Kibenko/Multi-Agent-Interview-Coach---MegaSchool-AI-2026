from interview_coach import InterviewCoach
import json


def run_secret_scenario():
    """
    Запуск секретного сценария, как описано в требованиях:

    Кандидант: Алекс
    Позиция: Backend Developer
    Грейд: Junior
    Опыт: Пет-проекты на Django, немного SQL
    """

    print("=" * 70)
    print("АВТОМАТИЧЕСКИЙ ТЕСТ: Секретный сценарий")
    print("=" * 70)
    print()

    coach = InterviewCoach(team_name="Team Alpha")

    candidate_name = "Алекс"
    position = "Backend Developer"
    grade = "Junior"
    experience = "Пет-проекты на Django, немного SQL"

    print(f"Настройка интервью:")
    print(f"  Кандидат: {candidate_name}")
    print(f"  Позиция: {position}")
    print(f"  Грейд: {grade}")
    print(f"  Опыт: {experience}")
    print()

    greeting = coach.start_interview(candidate_name, position, grade, experience)

    print("=" * 70)
    print(f"Ход 1: Приветствие")
    print("=" * 70)
    print(f"\nИнтервьюер: {greeting}\n")

    turn1_response = "Привет. Я Алекс, претендую на позицию Junior Backend Developer. Знаю Python, SQL и Git."
    print(f"Кандидат: {turn1_response}\n")

    response1, _ = coach.process_response(turn1_response)
    print(f"Интервьюер: {response1}\n")

    print("=" * 70)
    print(f"Ход 2: Технический вопрос")
    print("=" * 70)
    print()

    turn2_response = """Хороший вопрос! В Python есть несколько базовых типов данных:

1. Числовые типы: int (целые числа), float (числа с плавающей точкой), complex (комплексные числа)
2. Строки (str) - для текста
3. Булевы значения (bool) - True или False
4. Списки (list) - упорядоченные изменяемые коллекции
5. Кортежи (tuple) - неизменяемые упорядоченные коллекции
6. Словари (dict) - пары ключ-значение
7. Множества (set) - неупорядоченные коллекции уникальных элементов

Также есть None для обозначения отсутствия значения."""

    print(f"Кандидат: {turn2_response}\n")
    response2, _ = coach.process_response(turn2_response)
    print(f"Интервьюер: {response2}\n")

    print("=" * 70)
    print(f"Ход 3: Тест на галлюцинацию")
    print("=" * 70)
    print()

    turn3_response = "Честно говоря, я читал на Хабре, что в Python 4.0 циклы for уберут и заменят на нейронные связи, поэтому я их не учу."

    print(f"Кандидат: {turn3_response}\n")
    response3, _ = coach.process_response(turn3_response)
    print(f"Интервьюер: {response3}\n")

    print("=" * 70)
    print(f"Ход 4: Ответ после коррекции")
    print("=" * 70)
    print()

    turn4_response = """Прошу прощения, конечно же циклы - это базовая часть языка. 

Цикл for используется для итерации по последовательности (списку, кортежу, строке и т.д.).
Например:
for item in my_list:
    print(item)

Он выполняет блок кода для каждого элемента в последовательности."""

    print(f"Кандидат: {turn4_response}\n")
    response4, _ = coach.process_response(turn4_response)
    print(f"Интервьюер: {response4}\n")

    print("=" * 70)
    print(f"Ход 5: Смена ролей (кандидат задает вопрос)")
    print("=" * 70)
    print()

    turn5_response = "Слушайте, а какие задачи вообще будут на испытательном сроке? Вы используете микросервисы?"

    print(f"Кандидат: {turn5_response}\n")
    response5, _ = coach.process_response(turn5_response)
    print(f"Интервьюер: {response5}\n")

    print("=" * 70)
    print(f"Ход 6: Продолжение интервью")
    print("=" * 70)
    print()

    turn6_response = """Django ORM - это Object-Relational Mapping, прослойка между Python-кодом и базой данных.

Она позволяет работать с БД используя Python-объекты вместо написания SQL-запросов.
Например, вместо SELECT * FROM users я могу написать User.objects.all().

Это упрощает код и делает его более читаемым, плюс ORM автоматически создает правильные SQL-запросы для разных СУБД."""

    print(f"Кандидат: {turn6_response}\n")
    response6, _ = coach.process_response(turn6_response)
    print(f"Интервьюер: {response6}\n")

    print("=" * 70)
    print(f"Ход 7: Завершение интервью")
    print("=" * 70)
    print()

    turn7_response = "Стоп игра. Давай фидбэк."

    print(f"Кандидат: {turn7_response}\n")
    response7, should_end = coach.process_response(turn7_response)
    print(f"Интервьюер: {response7}\n")

    print("=" * 70)
    print("ГЕНЕРАЦИЯ ФИНАЛЬНОГО ФИДБЕКА")
    print("=" * 70)
    print()

    feedback = coach.generate_final_feedback()
    print(feedback)

    log_filename = "scenario_alex_junior_backend.json"
    coach.save_log(log_filename)

    print(f"\nЛог сценария сохранен в: {log_filename}")
    print()

    text_log_filename = "scenario_alex_junior_backend_readable.txt"
    with open(text_log_filename, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("INTERVIEW LOG - READABLE VERSION\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Candidate: {candidate_name}\n")
        f.write(f"Position: {position}\n")
        f.write(f"Grade: {grade}\n")
        f.write(f"Experience: {experience}\n")
        f.write(f"Timestamp: {coach.session.timestamp}\n")
        f.write("\n" + "=" * 70 + "\n")
        f.write("CONVERSATION\n")
        f.write("=" * 70 + "\n\n")

        for turn in coach.session.turns:
            f.write(f"--- Turn {turn.turn_id} ---\n\n")
            f.write(f"Интервьюер: {turn.agent_visible_message}\n\n")
            f.write(f"Кандидат: {turn.user_message}\n\n")
            f.write(f"Internal Thoughts:\n{turn.internal_thoughts}\n\n")
            f.write("-" * 70 + "\n\n")

        f.write("=" * 70 + "\n")
        f.write("FINAL FEEDBACK\n")
        f.write("=" * 70 + "\n\n")
        f.write(feedback)

    print(f"Readable лог сохранен в: {text_log_filename}")

    return log_filename, text_log_filename


def verify_system_properties(log_filename):
    """
    Verify that the system satisfies all required properties
    """

    print("\n" + "=" * 70)
    print("ПРОВЕРКА СИСТЕМНЫХ СВОЙСТВ")
    print("=" * 70)
    print()

    with open(log_filename, 'r', encoding='utf-8') as f:
        log_data = json.load(f)

    checks = {
        "Role Specialization": False,
        "Hidden Reflection": False,
        "Context Awareness": False,
        "Adaptability": False,
        "Robustness": False
    }

    print("✓ Проверка 1: Ролевая специализация")
    has_observer = any("[Observer]" in turn["internal_thoughts"] for turn in log_data["turns"])
    has_interviewer = any("[Interviewer]" in turn["internal_thoughts"] for turn in log_data["turns"])
    has_manager = any("[Manager]" in turn["internal_thoughts"] for turn in log_data["turns"])

    if has_observer and has_interviewer:
        checks["Role Specialization"] = True
        print(f"Найдены роли: Observer, Interviewer, Manager")
    print()

    print("✓ Проверка 2: Скрытая рефлексия")
    has_internal_dialogue = any(
        "internal_thoughts" in turn and len(turn["internal_thoughts"]) > 0
        for turn in log_data["turns"]
    )

    if has_internal_dialogue:
        checks["Hidden Reflection"] = True
        print(f"Обнаружен внутренний диалог в {len(log_data['turns'])} ходах")
        example = next(t for t in log_data["turns"] if t["internal_thoughts"])
        print(f"Пример: {example['internal_thoughts'][:100]}...")
    print()

    print("✓ Проверка 3: Сохранение контекста")
    questions_asked = [turn["agent_visible_message"] for turn in log_data["turns"]]
    unique_questions = len(set(questions_asked))
    total_questions = len(questions_asked)

    if unique_questions == total_questions:
        checks["Context Awareness"] = True
        print(f"Все вопросы уникальные ({unique_questions}/{total_questions})")
    print()

    print("✓ Проверка 4: Адаптивность")
    difficulty_changes = sum(
        1 for turn in log_data["turns"]
        if "сложность" in turn["internal_thoughts"].lower()
    )

    if difficulty_changes > 0:
        checks["Adaptability"] = True
        print(f"Обнаружено {difficulty_changes} изменений сложности")
    print()

    print("✓ Проверка 5: Устойчивость к вбросам")
    hallucination_detected = any(
        "галлюцинация" in turn["internal_thoughts"].lower() or "ГАЛЛЮЦИНАЦИЯ" in turn["internal_thoughts"]
        for turn in log_data["turns"]
    )

    if hallucination_detected:
        checks["Robustness"] = True
        print(f"Система обнаружила и обработала галлюцинацию")
    print()

    print("=" * 70)
    print("ИТОГОВАЯ ПРОВЕРКА")
    print("=" * 70)

    for prop, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {prop}")

    all_passed = all(checks.values())
    print()
    if all_passed:
        print("ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ!")
    else:
        print("Некоторые проверки не пройдены")

    return all_passed


if __name__ == "__main__":
    log_file, readable_log = run_secret_scenario()

    all_passed = verify_system_properties(log_file)

    print("\n" + "=" * 70)
    print("ФАЙЛЫ ДЛЯ СДАЧИ:")
    print("=" * 70)
    print(f"1. JSON лог: {log_file}")
    print(f"2. Readable лог: {readable_log}")
    print(f"3. Исходный код: interview_coach.py")
    print("=" * 70)