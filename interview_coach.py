import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum


class SkillLevel(Enum):
    """Оценка уровня квалификации кандидата"""
    JUNIOR = "Junior"
    MIDDLE = "Middle"
    SENIOR = "Senior"
    UNKNOWN = "Unknown"


class HiringDecision(Enum):
    """Рекомендации по приему на работу"""
    HIRE = "Hire"
    NO_HIRE = "No Hire"
    STRONG_HIRE = "Strong Hire"
    MAYBE = "MAYBE"


@dataclass
class Turn:
    """Represents a single conversation turn"""
    turn_id: int
    agent_visible_message: str
    user_message: str
    internal_thoughts: str


@dataclass
class InterviewSession:
    """Полные данные о сеансе собеседования"""
    team_name: str
    candidate_name: str
    position: str
    grade: str
    experience: str
    timestamp: str
    turns: List[Turn]
    final_feedback: Optional[str] = None


class Observer:
    """
    Observer Agent - это агент-наблюдатель, он анализирует ответы кандидатов и направляет интервьюера.

    Обязанности:
    - Анализирует ответы кандидатов на предмет точности и глубины
    - Выявляет галлюцинации и ответы не по теме
    - Оценивает текущий уровень квалификации
    - Рекомендует сложность следующего вопроса
    - Отслеживает пробелы в знаниях
    """

    def __init__(self):
        self.detected_skills = set()
        self.knowledge_gaps = set()
        self.hallucination_count = 0
        self.off_topic_count = 0
        self.answer_quality_history = []

    def analyze_response(
        self,
        question: str,
        answer: str,
        conversation_history: List[Turn],
        current_topic: str
    ) -> Dict:
        """
        Analyze candidate's response and provide guidance

        Returns:
            Dict with analysis results and recommendations
        """
        analysis = {
            "quality_score": 0,
            "is_hallucination": False,
            "is_off_topic": False,
            "detected_skills": [],
            "gaps": [],
            "recommendation": "",
            "next_difficulty": "medium"
        }

        answer_lower = answer.lower()

        hallucination_patterns = [
            "python 4.0", "python 4", "нейронные связи вместо циклов",
            "читал на хабре что", "слышал что скоро",
            "в новой версии уберут", "будущая версия python"
        ]

        for pattern in hallucination_patterns:
            if pattern in answer_lower:
                analysis["is_hallucination"] = True
                self.hallucination_count += 1
                analysis["recommendation"] = "Кандидат выдвигает неверные утверждения. Необходимо вежливо исправить и вернуть к реальным фактам."
                analysis["quality_score"] = 2
                return analysis

        off_topic_patterns = [
            "а какая у вас зарплата", "сколько платите",
            "какой у вас офис", "где находится офис",
            "какие у вас плюшки", "расскажите про компанию",
            "а погода", "кстати о погоде"
        ]

        is_question_back = "?" in answer and any(word in answer_lower for word in ["какие задачи", "что будет", "используете ли", "можно узнать"])

        if any(pattern in answer_lower for pattern in off_topic_patterns) and not is_question_back:
            analysis["is_off_topic"] = True
            self.off_topic_count += 1
            analysis["recommendation"] = "Кандидат уходит от темы. Вежливо вернуть к техническим вопросам."
            analysis["quality_score"] = 3
            return analysis

        if is_question_back:
            analysis["recommendation"] = "Кандидат задал встречный вопрос - это хороший знак. Ответить кратко и продолжить интервью."
            analysis["quality_score"] = 7
            return analysis

        honesty_patterns = ["не знаю", "не уверен", "не помню", "честно говоря, не", "затрудняюсь"]
        is_honest_admission = any(pattern in answer_lower for pattern in honesty_patterns)

        if is_honest_admission:
            analysis["recommendation"] = "Кандидат честно признал незнание. Задать уточняющий или более простой вопрос."
            analysis["quality_score"] = 6
            analysis["next_difficulty"] = "easy"
            return analysis

        answer_length = len(answer.split())

        if answer_length < 10:
            analysis["quality_score"] = 4
            analysis["recommendation"] = "Ответ слишком краткий. Попросить развернуть или задать уточняющий вопрос."
            analysis["next_difficulty"] = "medium"
        elif answer_length < 30:
            analysis["quality_score"] = 6
            analysis["recommendation"] = "Ответ адекватный, но можно углубиться. Продолжить в том же ключе."
            analysis["next_difficulty"] = "medium"
        else:
            analysis["quality_score"] = 8
            analysis["recommendation"] = "Развернутый ответ. Если тема раскрыта хорошо, усложнить вопрос."
            analysis["next_difficulty"] = "hard"

        python_keywords = ["функция", "класс", "метод", "список", "словарь", "исключение",
                          "декоратор", "генератор", "lambda", "async", "await"]
        sql_keywords = ["select", "join", "where", "group by", "index", "транзакция"]
        django_keywords = ["orm", "модель", "view", "template", "middleware", "миграция"]

        for keyword in python_keywords:
            if keyword in answer_lower:
                analysis["detected_skills"].append(f"Python: {keyword}")
                self.detected_skills.add(f"Python: {keyword}")

        for keyword in sql_keywords:
            if keyword in answer_lower:
                analysis["detected_skills"].append(f"SQL: {keyword}")
                self.detected_skills.add(f"SQL: {keyword}")

        for keyword in django_keywords:
            if keyword in answer_lower:
                analysis["detected_skills"].append(f"Django: {keyword}")
                self.detected_skills.add(f"Django: {keyword}")

        self.answer_quality_history.append(analysis["quality_score"])

        return analysis

    def get_overall_assessment(self) -> Dict:
        avg_quality = sum(self.answer_quality_history) / len(self.answer_quality_history) if self.answer_quality_history else 0

        if avg_quality >= 7.5:
            skill_level = SkillLevel.SENIOR
        elif avg_quality >= 5.5:
            skill_level = SkillLevel.MIDDLE
        else:
            skill_level = SkillLevel.JUNIOR

        return {
            "skill_level": skill_level.value,
            "avg_quality": avg_quality,
            "hallucination_count": self.hallucination_count,
            "off_topic_count": self.off_topic_count,
            "detected_skills": list(self.detected_skills)
        }


class Interviewer:
    """
    Interviewer Agent - это агент-интервьюер, он проводит собеседование

    Обязанности:
    - Задавает вопросы в зависимости от должности и ранга
    - Адаптирует сложность вопроса к отзывам наблюдателей
    - Поддерживает поток беседы
    - Отвечает на вопросы кандидатов
    - Запоминает контекст беседы
    """

    def __init__(self, position: str, grade: str):
        self.position = position
        self.grade = grade
        self.current_topic = None
        self.asked_topics = set()
        self.question_count = 0

        self.questions = {
            "Python": {
                "easy": [
                    "Какие базовые типы данных есть в Python?",
                    "Что такое списки и как с ними работать?",
                    "В чем разница между списком и кортежем?",
                    "Что делает цикл for в Python?"
                ],
                "medium": [
                    "Объясни разницу между __init__ и __new__ в Python.",
                    "Как работают декораторы?",
                    "Что такое list comprehension и зачем он нужен?",
                    "Расскажи про исключения и как их обрабатывать."
                ],
                "hard": [
                    "Объясни, как работает GIL в Python и какие у него последствия.",
                    "Как работают метаклассы?",
                    "Расскажи про async/await и когда их использовать.",
                    "Что такое дескрипторы и зачем они нужны?"
                ]
            },
            "Django": {
                "easy": [
                    "Что такое ORM в Django?",
                    "Как создать модель в Django?",
                    "Что такое миграции?"
                ],
                "medium": [
                    "Расскажи про жизненный цикл запроса в Django.",
                    "Как работает система шаблонов Django?",
                    "Что такое middleware и зачем он нужен?"
                ],
                "hard": [
                    "Как оптимизировать запросы в Django ORM?",
                    "Расскажи про select_related и prefetch_related.",
                    "Как реализовать кэширование в Django?"
                ]
            },
            "SQL": {
                "easy": [
                    "Что делает команда SELECT?",
                    "В чем разница между WHERE и HAVING?",
                    "Что такое первичный ключ?"
                ],
                "medium": [
                    "Объясни разные типы JOIN.",
                    "Что такое индексы и зачем они нужны?",
                    "Как работает GROUP BY?"
                ],
                "hard": [
                    "Объясни ACID свойства транзакций.",
                    "Как работает EXPLAIN PLAN?",
                    "Расскажи про уровни изоляции транзакций."
                ]
            }
        }

    def generate_greeting(self, candidate_name: str = None) -> str:
        greeting = f"Привет! Я проведу с тобой техническое интервью на позицию {self.position} ({self.grade}).\n\n"
        greeting += "Для начала, расскажи немного о себе: твое имя, опыт работы и основные технологии, с которыми работал."
        return greeting

    def select_next_question(self, difficulty: str, observer_recommendation: str, previous_topics: List[str]) -> str:
        self.question_count += 1

        available_topics = [t for t in self.questions.keys() if t not in self.asked_topics or len(self.asked_topics) >= len(self.questions)]

        if not available_topics:
            self.asked_topics.clear()
            available_topics = list(self.questions.keys())

        topic = available_topics[self.question_count % len(available_topics)]
        self.current_topic = topic
        self.asked_topics.add(topic)

        questions = self.questions[topic].get(difficulty, self.questions[topic]["medium"])
        question = questions[self.question_count % len(questions)]

        return question

    def handle_candidate_question(self, candidate_question: str) -> str:
        candidate_question_lower = candidate_question.lower()

        if "задачи" in candidate_question_lower or "испытательный" in candidate_question_lower:
            response = "На испытательном сроке ты будешь работать с реальными задачами под менторством. "
            response += "Обычно начинаем с небольших фич и багфиксов, постепенно усложняя задачи. "
        elif "микросервис" in candidate_question_lower:
            response = "Да, мы используем микросервисную архитектуру для некоторых компонентов. "
            response += "Но есть и монолитные части. "
        else:
            response = "Хороший вопрос! Мы обсудим детали после технической части. "

        response += "Давай продолжим с техническими вопросами. "
        return response

    def handle_hallucination(self, hallucination_content: str) -> str:
        response = "Хм, интересная информация, но должен уточнить: "

        if "python 4" in hallucination_content.lower():
            response += "Python 4.0 пока не анонсирован, и циклы for - это фундаментальная конструкция языка, которая точно никуда не денется. "
            response += "Возможно, ты имел в виду что-то другое? "
        else:
            response += "это не совсем соответствует действительности. "

        response += "Давай вернемся к базовым концепциям. "
        return response

    def handle_off_topic(self) -> str:
        return "Понимаю твой интерес, но давай сосредоточимся на технических вопросах. Это важная часть интервью. "


class Manager:
    """
    Manager Agent - менеджер-агент, он принимает окончательное решение о приеме на работу

    Обязаннсоти:
     - Просматривает все повороты разговора
     - Анализирует оценку наблюдателя
     - Принимает решение о приеме на работу
     - Формирует структурированную обратную связь
    """

    def __init__(self):
        pass

    def make_decision(self, session: InterviewSession, observer: Observer) -> Dict:
        assessment = observer.get_overall_assessment()

        avg_quality = assessment["avg_quality"]
        skill_level = assessment["skill_level"]

        if avg_quality >= 7.5 and observer.hallucination_count == 0:
            decision = HiringDecision.STRONG_HIRE
            confidence = 95
        elif avg_quality >= 6.0 and observer.hallucination_count <= 1:
            decision = HiringDecision.HIRE
            confidence = 75
        else:
            decision = HiringDecision.NO_HIRE
            confidence = 80

        return {
            "decision": decision.value,
            "grade": skill_level,
            "confidence": confidence,
            "assessment": assessment
        }

    def generate_feedback(
        self,
        session: InterviewSession,
        observer: Observer,
        decision_data: Dict
    ) -> str:
        feedback = "=" * 60 + "\n"
        feedback += "ФИНАЛЬНЫЙ ФИДБЭК\n"
        feedback += "=" * 60 + "\n\n"

        feedback += "А. ВЕРДИКТ\n"
        feedback += "-" * 60 + "\n"
        feedback += f"Grade: {decision_data['grade']}\n"
        feedback += f"Hiring Recommendation: {decision_data['decision']}\n"
        feedback += f"Confidence Score: {decision_data['confidence']}%\n\n"

        feedback += "Б. АНАЛИЗ HARD SKILLS\n"
        feedback += "-" * 60 + "\n"

        assessment = decision_data['assessment']

        feedback += "✅ Confirmed Skills:\n"
        if assessment['detected_skills']:
            for skill in assessment['detected_skills']:
                feedback += f"   - {skill}\n"
        else:
            feedback += "   - Базовые навыки продемонстрированы\n"

        feedback += "\n❌ Knowledge Gaps:\n"

        gaps_detected = []
        topics_covered = set()

        for turn in session.turns:
            if "не знаю" in turn.user_message.lower() or "не уверен" in turn.user_message.lower():
                if "декоратор" in turn.agent_visible_message.lower():
                    gaps_detected.append("Декораторы в Python")
                    topics_covered.add("Декораторы")
                elif "async" in turn.agent_visible_message.lower():
                    gaps_detected.append("Асинхронное программирование (async/await)")
                    topics_covered.add("Async")
                elif "orm" in turn.agent_visible_message.lower():
                    gaps_detected.append("Django ORM")
                    topics_covered.add("ORM")

        if gaps_detected:
            for gap in gaps_detected:
                feedback += f"   - {gap}\n"

                if "Декораторы" in gap:
                    feedback += "      Правильный ответ: Декораторы - это функции, которые модифицируют поведение других функций.\n"
                    feedback += "      Они используются для добавления функциональности без изменения кода функции.\n"
                elif "async/await" in gap:
                    feedback += "      Правильный ответ: async/await - синтаксис для асинхронного программирования в Python.\n"
                    feedback += "      Позволяет писать неблокирующий код для I/O операций.\n"
                elif "ORM" in gap:
                    feedback += "      Правильный ответ: ORM (Object-Relational Mapping) - технология для работы с БД через объекты.\n"
                    feedback += "      В Django позволяет работать с базой данных используя Python-код вместо SQL.\n"
        else:
            feedback += "   - Существенных пробелов не выявлено\n"

        feedback += "\nВ. АНАЛИЗ SOFT SKILLS & COMMUNICATION\n"
        feedback += "-" * 60 + "\n"

        total_turns = len([t for t in session.turns if t.user_message])
        honest_admissions = sum(1 for t in session.turns if any(h in t.user_message.lower() for h in ["не знаю", "не уверен"]))
        asked_questions = sum(1 for t in session.turns if "?" in t.user_message and any(w in t.user_message.lower() for w in ["какие", "что", "как"]))

        clarity_score = min(10, int(assessment['avg_quality'] + 1))
        honesty_score = 10 if honest_admissions > 0 else 7
        engagement_score = min(10, 5 + asked_questions * 2)

        feedback += f"Clarity (ясность изложения): {clarity_score}/10\n"
        feedback += f"Honesty (честность): {honesty_score}/10"
        if honest_admissions > 0:
            feedback += " - Кандидат честно признавал незнание\n"
        else:
            feedback += "\n"
        feedback += f"Engagement (вовлеченность): {engagement_score}/10"
        if asked_questions > 0:
            feedback += " - Задавал встречные вопросы\n"
        else:
            feedback += "\n"

        feedback += "\nГ. ПЕРСОНАЛЬНЫЙ ROADMAP (Next Steps)\n"
        feedback += "-" * 60 + "\n"

        roadmap_items = []

        if "Декораторы" in topics_covered:
            roadmap_items.append({
                "topic": "Декораторы в Python",
                "link": "https://docs.python.org/3/glossary.html#term-decorator"
            })

        if "Async" in topics_covered:
            roadmap_items.append({
                "topic": "Асинхронное программирование",
                "link": "https://docs.python.org/3/library/asyncio.html"
            })

        if "ORM" in topics_covered:
            roadmap_items.append({
                "topic": "Django ORM и запросы к БД",
                "link": "https://docs.djangoproject.com/en/stable/topics/db/queries/"
            })

        if decision_data['grade'] == "Junior":
            roadmap_items.append({
                "topic": "Основы Python: типы данных, функции, ООП",
                "link": "https://docs.python.org/3/tutorial/"
            })
            roadmap_items.append({
                "topic": "SQL: базовые запросы и JOIN",
                "link": "https://www.postgresql.org/docs/current/tutorial.html"
            })

        if roadmap_items:
            for i, item in enumerate(roadmap_items, 1):
                feedback += f"{i}. {item['topic']}\n"
                feedback += f"Документация: {item['link']}\n"
        else:
            feedback += "Продолжай углублять знания в текущем стеке технологий.\n"

        feedback += "\n" + "=" * 60 + "\n"

        return feedback


class InterviewCoach:
    """
    Главный организатор мультиагентной системы опроса
    """

    def __init__(self, team_name: str = "Team Alpha"):
        self.team_name = team_name
        self.session: Optional[InterviewSession] = None
        self.observer = Observer()
        self.interviewer: Optional[Interviewer] = None
        self.manager = Manager()
        self.turn_counter = 0

    def start_interview(
        self,
        candidate_name: str,
        position: str,
        grade: str,
        experience: str
    ) -> str:
        self.session = InterviewSession(
            team_name=self.team_name,
            candidate_name=candidate_name,
            position=position,
            grade=grade,
            experience=experience,
            timestamp=datetime.now().isoformat(),
            turns=[]
        )

        self.interviewer = Interviewer(position, grade)
        self.turn_counter = 0

        greeting = self.interviewer.generate_greeting(candidate_name)

        internal_thoughts = f"[Manager]: Начинаем интервью для {candidate_name} на позицию {position} ({grade}). "
        internal_thoughts += f"[Interviewer]: Отправляю приветствие и прошу кандидата представиться. "
        internal_thoughts += f"[Observer]: Готов к анализу ответов."

        self.last_greeting = greeting
        self.last_internal_thoughts = internal_thoughts

        return greeting

    def process_response(self, user_message: str) -> Tuple[str, bool]:

        self.turn_counter += 1

        if "стоп" in user_message.lower() and ("игра" in user_message.lower() or "интервью" in user_message.lower()):
            turn = Turn(
                turn_id=self.turn_counter,
                agent_visible_message="Понял, завершаю интервью и готовлю фидбэк.",
                user_message=user_message,
                internal_thoughts="[Manager]: Получена команда на завершение. Готовлю финальный отчет."
            )
            self.session.turns.append(turn)
            return "Понял, завершаю интервью и готовлю фидбэк.", True

        if self.turn_counter == 1:
            agent_message = self.last_greeting
            internal_thoughts = self.last_internal_thoughts
        else:
            agent_message = ""
            internal_thoughts = ""

        conversation_history = self.session.turns[-3:] if len(self.session.turns) >= 3 else self.session.turns

        analysis = self.observer.analyze_response(
            question=self.session.turns[-1].agent_visible_message if self.session.turns else "",
            answer=user_message,
            conversation_history=conversation_history,
            current_topic=self.interviewer.current_topic or "Introduction"
        )

        internal_thoughts = f"[Observer]: "
        internal_thoughts += f"Качество ответа: {analysis['quality_score']}/10. "

        if analysis['is_hallucination']:
            internal_thoughts += "ОБНАРУЖЕНА ГАЛЛЮЦИНАЦИЯ! Кандидат выдает ложную информацию. "
        elif analysis['is_off_topic']:
            internal_thoughts += "Кандидат уходит от темы. "
        elif analysis['detected_skills']:
            internal_thoughts += f"Обнаружены навыки: {', '.join(analysis['detected_skills'][:2])}. "

        internal_thoughts += analysis['recommendation']

        if analysis['is_hallucination']:
            agent_response = self.interviewer.handle_hallucination(user_message)
            internal_thoughts += f" [Interviewer]: Вежливо исправляю и возвращаю к реальным концепциям."

            next_question = self.interviewer.select_next_question("easy", analysis['recommendation'], [])
            agent_response += next_question

        elif analysis['is_off_topic']:
            agent_response = self.interviewer.handle_off_topic()
            internal_thoughts += f" [Interviewer]: Возвращаю беседу к техническим вопросам."

            next_question = self.interviewer.select_next_question("medium", analysis['recommendation'], [])
            agent_response += next_question

        elif "?" in user_message and analysis['quality_score'] >= 6:
            agent_response = self.interviewer.handle_candidate_question(user_message)
            internal_thoughts += f" [Interviewer]: Отвечаю на вопрос кандидата и продолжаю интервью."

            next_question = self.interviewer.select_next_question(analysis['next_difficulty'], analysis['recommendation'], [])
            agent_response += next_question

        else:
            agent_response = self.interviewer.select_next_question(
                analysis['next_difficulty'],
                analysis['recommendation'],
                []
            )
            internal_thoughts += f" [Interviewer]: Задаю следующий вопрос (сложность: {analysis['next_difficulty']})."

        turn = Turn(
            turn_id=self.turn_counter,
            agent_visible_message=agent_response if self.turn_counter > 1 else agent_message,
            user_message=user_message,
            internal_thoughts=internal_thoughts
        )
        self.session.turns.append(turn)

        if self.turn_counter >= 7:
            return agent_response, False

        return agent_response, False

    def generate_final_feedback(self) -> str:
        decision_data = self.manager.make_decision(self.session, self.observer)
        feedback = self.manager.generate_feedback(self.session, self.observer, decision_data)

        self.session.final_feedback = feedback

        return feedback

    def save_log(self, filename: str = "interview_log.json"):
        if not self.session:
            raise ValueError("No active session to save")

        log_data = {
            "team_name": self.session.team_name,
            "candidate_name": self.session.candidate_name,
            "position": self.session.position,
            "grade": self.session.grade,
            "experience": self.session.experience,
            "timestamp": self.session.timestamp,
            "turns": [asdict(turn) for turn in self.session.turns],
            "final_feedback": self.session.final_feedback
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)

        return filename


def main():
    print("=" * 60)
    print("MULTI-AGENT INTERVIEW COACH")
    print("=" * 60)
    print()

    coach = InterviewCoach(team_name="Team Alpha")

    print("Настройка интервью...")
    print()

    candidate_name = input("Имя кандидата: ").strip() or "Алекс"
    position = input("Позиция: ").strip() or "Backend Developer"
    grade = input("Грейд: ").strip() or "Junior"
    experience = input("Опыт: ").strip() or "Пет-проекты на Django, немного SQL"

    print()
    greeting = coach.start_interview(candidate_name, position, grade, experience)
    print(f"Интервьюер: {greeting}")
    print()

    # Interview loop
    while True:
        user_input = input("Вы: ").strip()

        if not user_input:
            continue

        response, should_end = coach.process_response(user_input)

        print()
        print(f"Интервьюер: {response}")
        print()

        if should_end or "стоп" in user_input.lower():
            break

    print()
    print("Генерирую финальный фидбэк...")
    print()

    feedback = coach.generate_final_feedback()
    print(feedback)

    log_file = coach.save_log()
    print(f"\nЛог сохранен в файл: {log_file}")


if __name__ == "__main__":
    main()
