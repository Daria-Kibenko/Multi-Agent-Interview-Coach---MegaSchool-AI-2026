# 🤖 AI Interview Coach
Multi-Agent LLM-Powered Technical Interview Simulator

## 📌 Описание

**AI Interview Coach** - это система симуляции технических интервью с использованием
мультиагентной архитектуры и LLM.  
Проект имитирует реальное техническое интервью и автоматически:

- задаёт технические вопросы
- адаптирует сложность
- анализирует ответы кандидата
- выявляет галлюцинации и ошибки
- оценивает уровень кандидата
- принимает hiring-решение
- формирует финальный фидбэк

Поддерживаются режимы:
- без LLM (rule-based)
- LLM-анализ ответов
- гибридный режим (LLM + правила)

---

## Архитектура

Система построена по принципу **multi-agent system**.

### Interviewer
- задаёт вопросы (Python, Django, SQL)
- регулирует сложность (easy / medium / hard)
- отвечает на вопросы кандидата
- поддерживает stress-интервью

### Observer
- анализирует ответы
- оценивает качество (0–10)
- выявляет:
  - галлюцинации
  - поверхностные ответы
  - уход от темы
- фиксирует выявленные навыки

### Manager
- агрегирует результаты интервью
- принимает финальное решение:
  - Strong Hire
  - Hire
  - Maybe
  - No Hire
- формирует итоговый отчёт

---

## Возможности

- адаптивные вопросы по уровню кандидата  
- rule-based и LLM-анализ  
- детекция галлюцинаций  
- прозрачный hiring decision  
- финальный структурированный фидбэк  
- статистика использования LLM  
- CLI и GUI интерфейсы  
- логирование интервью в JSON  

---

## Интерфейсы

### CLI

Запуск rule-based версии:
python interview_coach.py

Запуск LLM / hybrid версии:
python llm_interview_coach.py

GUI (Tkinter): python interview_gui.py

### Пример финального фидбэка
#### GUI
![GUI интервью](screenshots/result_interview_Alex_gui.PNG)

#### CLI

![CLI](screenshots/result_interview_Alex_ne_gui.PNG)

### Статистика использования LLM

![LLM stats](screenshots/result_interview_Alex_status.PNG)