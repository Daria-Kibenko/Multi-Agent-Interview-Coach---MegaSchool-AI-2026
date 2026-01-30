import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from llm_interview_coach import LLMInterviewCoach

API_KEY = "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"


class InterviewGUI:
    def __init__(self, root):
        self.root = root
        root.title("🤖 AI Interview Coach")
        root.geometry("900x650")

        # Чат
        self.chat = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 11))
        self.chat.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        self.chat.config(state=tk.DISABLED)

        # Данные кандидата
        tk.Label(root, text="Имя кандидата:").pack(anchor="w")
        self.name_entry = tk.Entry(root)
        self.name_entry.pack(fill="x")
        self.name_entry.insert(0, "Алекс")

        tk.Label(root, text="Позиция:").pack(anchor="w")
        self.position_entry = tk.Entry(root)
        self.position_entry.pack(fill="x")
        self.position_entry.insert(0, "Backend Developer")

        tk.Label(root, text="Грейд:").pack(anchor="w")
        self.grade_var = tk.StringVar(value="Junior")
        self.grade_combo = ttk.Combobox(
            root,
            textvariable=self.grade_var,
            values=["Junior", "Middle", "Senior"],
            state="readonly"
        )
        self.grade_combo.pack(fill="x")

        tk.Label(root, text="Опыт:").pack(anchor="w")
        self.experience_text = tk.Text(root, height=3)
        self.experience_text.pack(fill="x")
        self.experience_text.insert("1.0", "Пет-проекты, базовые знания")

        # Стресс-мод
        self.stress_mode = tk.BooleanVar()
        tk.Checkbutton(root, text="🔥 Стресс-интервью", variable=self.stress_mode).pack(anchor="w", pady=5)

        # Кнопка начать интервью
        tk.Button(
            root,
            text="▶ Начать интервью",
            command=self.start_interview,
            bg="#4CAF50",
            fg="white"
        ).pack(pady=10)

        # Поле ввода сообщений
        self.entry = tk.Entry(root, font=("Arial", 12))
        self.entry.pack(fill=tk.X, padx=10, pady=5)
        self.entry.bind("<Return>", self.send)

        tk.Button(root, text="Отправить", command=self.send).pack(pady=5)

        self.coach = None

    def start_interview(self):
        """Создание LLMInterviewCoach и приветствие"""
        candidate_name = self.name_entry.get().strip() or "Алекс"
        position = self.position_entry.get().strip() or "Backend Developer"
        grade = self.grade_var.get()
        experience = self.experience_text.get("1.0", "end").strip()
        stress = self.stress_mode.get()

        self.coach = LLMInterviewCoach(
            openrouter_api_key=API_KEY,
            use_llm_analysis=True,
            use_llm_questions=True,
            stress_mode=stress
        )

        greeting = self.coach.start_interview(
            candidate_name=candidate_name,
            position=position,
            grade=grade,
            experience=experience
        )
        self.write("🤖 Интервьюер", greeting)

    def write(self, author, text):
        self.chat.config(state=tk.NORMAL)
        self.chat.insert(tk.END, f"{author}: {text}\n\n")
        self.chat.see(tk.END)
        self.chat.config(state=tk.DISABLED)

    def send(self, event=None):
        if not self.coach:
            messagebox.showwarning("Внимание", "Сначала нажмите 'Начать интервью'")
            return

        user_text = self.entry.get().strip()
        if not user_text:
            return

        self.entry.delete(0, tk.END)
        self.write("💬 Вы", user_text)

        response, finished = self.coach.process_response(user_text)
        self.write("🤖 Интервьюер", response)

        if finished:
            feedback = self.coach.generate_final_feedback()
            messagebox.showinfo("Финальный фидбэк", feedback)
            log_file = self.coach.save_log("interview_log.json")
            messagebox.showinfo("Лог сохранен", f"Файл: {log_file}")


if __name__ == "__main__":
    root = tk.Tk()
    InterviewGUI(root)
    root.mainloop()
