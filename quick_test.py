from llm_interview_coach import LLMInterviewCoach

API_KEY = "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"


def quick_test():

    print("Testing LLM-powered Interview Coach")
    print("=" * 70)
    print()

    coach = LLMInterviewCoach(
        openrouter_api_key=API_KEY,
        team_name="Team Alpha",
        use_llm_analysis=True,
        use_llm_questions=True,
        llm_model="meta-llama/llama-3.1-405b-instruct"
    )

    greeting = coach.start_interview(
        candidate_name="Мария",
        position="Backend Developer",
        grade="Middle",
        experience="Python, Django, PostgreSQL, 2 года опыта"
    )

    print(f"Интервьюер: {greeting}\n")

    answers = [
        "Привет! Я Мария, работаю с Python и Django уже 2 года. Делала REST API, работала с PostgreSQL.",

        "Django ORM - это слой абстракции над базой данных. Позволяет работать с БД через Python-объекты. Например, User.objects.filter(is_active=True) вместо написания SQL. Основные преимущества: безопасность от SQL-injection, портируемость между разными БД, и удобство работы.",

        "Хороший вопрос! Использую select_related для ForeignKey связей - делает JOIN и загружает данные сразу. А prefetch_related для ManyToMany - делает отдельные запросы но оптимизирует их. Это помогает избежать N+1 проблемы.",

        "Стоп игра. Давай фидбэк."
    ]

    print("=" * 70)
    print("СИМУЛЯЦИЯ ИНТЕРВЬЮ")
    print("=" * 70)
    print()

    for i, answer in enumerate(answers, 1):
        print(f"\n--- Ход {i} ---")
        print(f"Кандидат: {answer}\n")

        response, should_end = coach.process_response(answer)

        print(f"Интервьюер: {response}\n")

        # Show internal thoughts
        if coach.session.turns:
            last_turn = coach.session.turns[-1]
            print(f"Internal: {last_turn.internal_thoughts}\n")

        if should_end:
            break

    print("\n" + "=" * 70)
    print("ФИНАЛЬНЫЙ ФИДБЭК")
    print("=" * 70)
    print()

    feedback = coach.generate_final_feedback()
    print(feedback)

    log_file = coach.save_log("test_llm_interview.json")
    print(f"\nЛог сохранен: {log_file}")

    print("\n" + "=" * 70)
    print("LLM USAGE STATS")
    print("=" * 70)

    llm_calls = sum(1 for t in coach.session.turns if "" in t.internal_thoughts)
    print(f"Total LLM calls: {llm_calls}")
    print(f"Total turns: {len(coach.session.turns)}")
    print("=" * 70)


if __name__ == "__main__":
    print("ВНИМАНИЕ: Вставьте полный API ключ в переменную API_KEY!")
    print()

    quick_test()