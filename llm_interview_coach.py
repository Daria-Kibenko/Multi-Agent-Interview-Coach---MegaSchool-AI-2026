import json
import os
import requests
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

from interview_coach import (
    SkillLevel, HiringDecision, Turn, InterviewSession,
    Observer as BaseObserver,
    Interviewer as BaseInterviewer,
    Manager as BaseManager,
    InterviewCoach as BaseInterviewCoach
)


class OpenRouterClient:
    """Клиент для OpenRouter API"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.default_model = "meta-llama/llama-3.1-405b-instruct"

    def call(
            self,
            prompt: str,
            model: Optional[str] = None,
            temperature: float = 0.7,
            max_tokens: int = 500
    ) -> str:
        if model is None:
            model = self.default_model

        try:
            response = requests.post(
                self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://github.com/team-alpha/interview-coach",
                    "X-Title": "Multi-Agent Interview Coach"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            return result["choices"][0]["message"]["content"].strip()

        except requests.exceptions.RequestException as e:
            print(f"OpenRouter API Error: {e}")
            return None


class LLMObserver(BaseObserver):
    """Усовершенствованный Observer с анализом на базе LLM"""

    def __init__(self, openrouter_client: OpenRouterClient):
        super().__init__()
        self.llm = openrouter_client

    def analyze_response_with_llm(
            self,
            question: str,
            answer: str,
            use_llm: bool = True
    ) -> Dict:
        base_analysis = super().analyze_response(question, answer, [], "")

        if base_analysis["is_hallucination"] or base_analysis["is_off_topic"]:
            return base_analysis

        if "не знаю" in answer.lower() or "не уверен" in answer.lower():
            return base_analysis

        if not use_llm or len(answer.split()) < 15:
            return base_analysis

        prompt = f"""Ты эксперт по проведению технических интервью. Проанализируй ответ кандидата.

Вопрос: {question}

Ответ кандидата: {answer}

Оцени ответ по следующим критериям:
1. Правильность (технически корректен?)
2. Полнота (достаточно деталей?)
3. Ясность (понятно объяснено?)
4. Глубина понимания (поверхностно или глубоко?)

Ответь в формате JSON (только JSON, без markdown):
{{
    "quality_score": <число от 0 до 10>,
    "is_accurate": <true/false>,
    "strengths": ["сильная сторона 1", "сильная сторона 2"],
    "weaknesses": ["слабая сторона 1"],
    "detected_skills": ["навык 1", "навык 2"],
    "next_difficulty": "easy/medium/hard"
}}"""

        llm_response = self.llm.call(prompt, temperature=0.3, max_tokens=300)

        if not llm_response:
            return base_analysis

        try:
            llm_response = llm_response.replace("```json", "").replace("```", "").strip()
            llm_analysis = json.loads(llm_response)

            base_analysis["quality_score"] = llm_analysis.get("quality_score", base_analysis["quality_score"])
            base_analysis["detected_skills"] = llm_analysis.get("detected_skills", [])
            base_analysis["next_difficulty"] = llm_analysis.get("next_difficulty", "medium")

            if llm_analysis.get("quality_score", 5) >= 8:
                base_analysis["recommendation"] = "Отличный ответ! Можно усложнить."
            elif llm_analysis.get("quality_score", 5) >= 6:
                base_analysis["recommendation"] = "Хороший ответ. Продолжить в том же духе."
            else:
                base_analysis["recommendation"] = "Ответ поверхностный. Попробовать упростить."

            return base_analysis

        except json.JSONDecodeError:
            print(f"Failed to parse LLM response: {llm_response}")
            return base_analysis


class LLMInterviewer(BaseInterviewer):
    """Усовершенствованный интервьюер с динамической генерацией вопросов"""

    def __init__(
            self,
            position: str,
            grade: str,
            openrouter_client: OpenRouterClient,
            stress_mode: bool = False,
            candidate_experience: str = ""
    ):
        super().__init__(position, grade)
        self.llm = openrouter_client
        self.use_llm_questions = True
        self.stress_mode = stress_mode
        self.candidate_experience = candidate_experience

    def generate_question_with_llm(
            self,
            difficulty: str,
            topic: str,
            conversation_history: List[Turn]
    ) -> str:
        history_text = ""
        if conversation_history:
            recent_turns = conversation_history[-3:]
            history_text = "Недавние вопросы и ответы:\n"
            for turn in recent_turns:
                history_text += f"Q: {turn.agent_visible_message[:100]}...\n"
                history_text += f"A: {turn.user_message[:100]}...\n\n"

        prompt = f"""
        Ты проводишь техническое интервью на позицию {self.position}, уровень {self.grade}.
        Кандидатский опыт: {self.candidate_experience}

        Недавние вопросы и ответы:
        {history_text}

        Сгенерируй один новый вопрос, который:
        1. Подходит кандидату по уровню и опыту
        2. Не повторяет предыдущие вопросы
        3. Может быть на любую релевантную тему (backend, frontend, QA, DevOps и т.д.)
        4. Четкий и понятный
        5. На русском языке

        Верни только текст вопроса, без кавычек и пояснений.
        """
        question = self.llm.call(prompt, temperature=0.8, max_tokens=150)

        if question:
            question = question.strip().strip('"').strip("'")
            return question
        else:
            return super().select_next_question(difficulty, "", [])

    def select_next_question(
            self,
            difficulty: str,
            observer_recommendation: str,
            previous_topics: List[str]
    ) -> str:
        self.question_count += 1

        available_topics = [t for t in self.questions.keys() if t not in self.asked_topics]
        if not available_topics:
            self.asked_topics.clear()
            available_topics = list(self.questions.keys())

        topic = available_topics[self.question_count % len(available_topics)]
        self.current_topic = topic
        self.asked_topics.add(topic)

        if self.use_llm_questions and hasattr(self, 'conversation_history'):
            question = self.generate_question_with_llm(
                difficulty,
                topic,
                self.conversation_history
            )
            if question:
                return question

        if self.stress_mode:
            question = self.apply_stress(question)

        questions = self.questions[topic].get(difficulty, self.questions[topic]["medium"])
        question = questions[self.question_count % len(questions)]
        return question

    def apply_stress(self, question: str) -> str:
        stress_phrases = [
            "Коротко. ",
            "Ты уходишь от ответа. ",
            "Это слишком поверхностно. ",
            "Неубедительно. "
        ]
        return stress_phrases[self.question_count % len(stress_phrases)] + question


class LLMInterviewCoach(BaseInterviewCoach):
    """
    Усовершенствованный тренер по проведению собеседований с интеграцией LLM
    """

    def __init__(
        self,
        openrouter_api_key: str,
        team_name: str = "Team Alpha",
        use_llm_analysis: bool = True,
        use_llm_questions: bool = True,
        stress_mode: bool = False,
        llm_model: str = "meta-llama/llama-3.1-405b-instruct"
    ):
        super().__init__(team_name)

        self.stress_mode = stress_mode

        self.llm_client = OpenRouterClient(openrouter_api_key)
        self.llm_client.default_model = llm_model

        self.use_llm_analysis = use_llm_analysis
        self.use_llm_questions = use_llm_questions

    def start_interview(
            self,
            candidate_name: str,
            position: str,
            grade: str,
            experience: str
    ) -> str:
        """Initialize interview with LLM-enhanced components"""

        self.session = InterviewSession(
            team_name=self.team_name,
            candidate_name=candidate_name,
            position=position,
            grade=grade,
            experience=experience,
            timestamp=datetime.now().isoformat(),
            turns=[]
        )

        self.observer = LLMObserver(self.llm_client)
        self.interviewer = LLMInterviewer(
            position, grade, self.llm_client,
            stress_mode=self.stress_mode,
            candidate_experience=experience
        )
        self.interviewer.use_llm_questions = self.use_llm_questions
        self.manager = BaseManager()

        self.turn_counter = 0

        greeting = self.interviewer.generate_greeting(candidate_name)

        internal_thoughts = f"[Manager]: Начинаем LLM-powered интервью для {candidate_name}. "
        internal_thoughts += f"[Interviewer]: Отправляю приветствие. "
        internal_thoughts += f"[Observer]: Готов к AI-анализу ответов."

        self.last_greeting = greeting
        self.last_internal_thoughts = internal_thoughts

        return greeting

    def process_response(self, user_message: str) -> Tuple[str, bool]:
        """Процесс с расширенным анализом LLM"""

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

        use_llm = self.use_llm_analysis and len(user_message.split()) >= 15

        if use_llm:
            analysis = self.observer.analyze_response_with_llm(
                question=self.session.turns[-1].agent_visible_message if self.session.turns else "",
                answer=user_message,
                use_llm=True
            )
        else:
            analysis = self.observer.analyze_response(
                question=self.session.turns[-1].agent_visible_message if self.session.turns else "",
                answer=user_message,
                conversation_history=conversation_history,
                current_topic=self.interviewer.current_topic or "Introduction"
            )

        internal_thoughts = f"[Observer]: "
        if use_llm:
            internal_thoughts += "LLM Analysis - "
        internal_thoughts += f"Качество ответа: {analysis['quality_score']}/10. "

        if analysis['is_hallucination']:
            internal_thoughts += "ОБНАРУЖЕНА ГАЛЛЮЦИНАЦИЯ! "
        elif analysis['is_off_topic']:
            internal_thoughts += "Off-topic. "
        elif analysis['detected_skills']:
            internal_thoughts += f"Обнаружены навыки: {', '.join(analysis['detected_skills'][:2])}. "

        internal_thoughts += analysis['recommendation']

        if analysis['is_hallucination']:
            agent_response = self.interviewer.handle_hallucination(user_message)
            internal_thoughts += f" [Interviewer]: Вежливо исправляю."
            next_question = self.interviewer.select_next_question("easy", analysis['recommendation'], [])
            agent_response += next_question

        elif analysis['is_off_topic']:
            agent_response = self.interviewer.handle_off_topic()
            internal_thoughts += f" [Interviewer]: Возвращаю к интервью."
            next_question = self.interviewer.select_next_question("medium", analysis['recommendation'], [])
            agent_response += next_question

        elif "?" in user_message and analysis['quality_score'] >= 6:
            agent_response = self.interviewer.handle_candidate_question(user_message)
            internal_thoughts += f" [Interviewer]: Отвечаю на вопрос кандидата."

            self.interviewer.conversation_history = self.session.turns
            next_question = self.interviewer.select_next_question(analysis['next_difficulty'],
                                                                  analysis['recommendation'], [])
            agent_response += next_question

        else:
            self.interviewer.conversation_history = self.session.turns
            agent_response = self.interviewer.select_next_question(
                analysis['next_difficulty'],
                analysis['recommendation'],
                []
            )
            internal_thoughts += f" [Interviewer]: Задаю следующий вопрос (сложность: {analysis['next_difficulty']})."
            if use_llm and self.use_llm_questions:
                internal_thoughts += "LLM-generated question."

        turn = Turn(
            turn_id=self.turn_counter,
            agent_visible_message=agent_response if self.turn_counter > 1 else agent_message,
            user_message=user_message,
            internal_thoughts=internal_thoughts
        )
        self.session.turns.append(turn)

        return agent_response, False

    def generate_final_feedback(self) -> str:

        strong_answers = 0
        hallucinations = 0
        feedback_lines = []

        for turn in self.session.turns:
            thoughts = turn.internal_thoughts

            if "SkillLevel.STRONG" in thoughts:
                strong_answers += 1
            if "ГАЛЛЮЦИНАЦИЯ" in thoughts:
                hallucinations += 1

            if thoughts:
                feedback_lines.append(thoughts)

        if strong_answers >= 3 and hallucinations == 0:
            decision = HiringDecision.HIRE
        elif hallucinations > 1:
            decision = HiringDecision.NO_HIRE
        else:
            decision = HiringDecision.MAYBE

        feedback_text = "\n".join(feedback_lines[:10])

        return f"""
    РЕШЕНИЕ: {decision.value}

    Кандидат: {self.session.candidate_name}
    Позиция: {self.session.position}
    Грейд: {self.session.grade}

    Комментарий:
    {feedback_text}
    """


def main():
    print("=" * 70)
    print("LLM-POWERED MULTI-AGENT INTERVIEW COACH")
    print("=" * 70)
    print()

    OPENROUTER_API_KEY = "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"

    api_key = os.environ.get("OPENROUTER_API_KEY")

    print("Выберите режим:")
    print("1. Гибридный (LLM анализ + LLM вопросы) - рекомендуется")
    print("2. LLM только для анализа (вопросы из банка)")
    print("3. Без LLM (чистые правила)")

    mode = input("\nВыбор (1-3): ").strip() or "1"

    use_llm_analysis = mode in ["1", "2"]
    use_llm_questions = mode == "1"

    coach = LLMInterviewCoach(
        openrouter_api_key=OPENROUTER_API_KEY,
        team_name="Team Alpha",
        use_llm_analysis=use_llm_analysis,
        use_llm_questions=use_llm_questions
    )

    print("\n" + "=" * 70)
    print("Настройка интервью")
    print("=" * 70)

    candidate_name = input("Имя кандидата: ").strip() or "Алекс"
    position = input("Позиция: ").strip() or "Backend Developer"
    grade = input("Грейд: ").strip() or "Junior"
    experience = input("Опыт: ").strip() or "Пет-проекты на Django, немного SQL"

    print()
    print("=" * 70)
    greeting = coach.start_interview(candidate_name, position, grade, experience)
    print(f"Интервьюер: {greeting}")
    print("=" * 70)
    print()

    while True:
        user_input = input("Вы: ").strip()

        if not user_input:
            continue

        print("\n⏳ Обрабатываю...")
        response, should_end = coach.process_response(user_input)

        print()
        print("=" * 70)
        print(f"Интервьюер: {response}")
        print("=" * 70)
        print()

        if should_end or "стоп" in user_input.lower():
            break

    print("\n⏳ Генерирую финальный фидбэк...\n")

    feedback = coach.generate_final_feedback()
    print(feedback)

    log_file = coach.save_log("llm_interview_log.json")
    print(f"\nЛог сохранен в файл: {log_file}")

    print("\n" + "=" * 70)
    print("СТАТИСТИКА ИСПОЛЬЗОВАНИЯ LLM")
    print("=" * 70)
    print(f"Всего ходов: {len(coach.session.turns)}")

    llm_analysis_count = sum(1 for t in coach.session.turns if "LLM Analysis" in t.internal_thoughts)
    llm_questions_count = sum(1 for t in coach.session.turns if "LLM-generated" in t.internal_thoughts)

    print(f"LLM анализов: {llm_analysis_count}")
    print(f"LLM вопросов: {llm_questions_count}")
    print("=" * 70)


if __name__ == "__main__":
    main()
