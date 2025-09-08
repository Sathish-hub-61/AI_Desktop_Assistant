# modules/nlp_engine.py
import re
import datetime
from modules import file_manager, email_manager, smalltalk, task, calculator, web_manager, system_manager
from modules.weather_news import WeatherNewsManager

# very simple intent router using regex
INTENTS = [
    ("file.list", re.compile(r"\b(list|show)\b.*\bfiles\b|\bdisplay files\b", re.I)),
    ("file.open", re.compile(r"\b(open|start)\b.*\bfile\b", re.I)),
    ("file.organize", re.compile(r"\b(organize|sort)\b.*\bfiles\b", re.I)),
    ("weather", re.compile(r"\b(weather|temperature|forecast)\b", re.I)),
    ("news", re.compile(r"\b(news|headlines|top stories|headlines)\b", re.I)),
    ("email.send", re.compile(r"\b(send|compose|mail)\b.*\b(email|mail)\b|\bsend email\b", re.I)),
    ("task.add", re.compile(r"\b(add|create|remind me to)\b.*\btask\b", re.I)),
    ("task.list", re.compile(r"\b(list|show|my)\b.*\btasks\b", re.I)),
    ("task.done", re.compile(r"\b(mark|complete)\b.*\btask\b.*\bdone\b|\btask\b.*\bdone\b", re.I)),
    ("calc", re.compile(r"\b(calculate|what is|compute)\b", re.I)),
    ("convert", re.compile(r"\b(convert|to)\b.*\b(to|from)\b", re.I)),
    ("web.search", re.compile(r"\b(search|google|bing)\b", re.I)),
    ("web.open", re.compile(r"\b(open|visit)\b.*\bwebsite\b|\bgo to\b", re.I)),
    ("system.open", re.compile(r"\b(open|start)\b.*\b(app|application)\b", re.I)),
    ("system.command", re.compile(r"\b(shutdown|restart|sleep)\b", re.I)),
    ("system.volume", re.compile(r"\b(volume|sound)\b.*\b(up|down|mute)\b", re.I)),
    ("smalltalk", re.compile(r".*", re.I)),
]

def extract_city(text: str):
    # naive extraction: "in <City>" or last word
    m = re.search(r"in ([A-Za-z ]+)$", text, re.I) or re.search(r"at ([A-Za-z ]+)$", text, re.I)
    if m:
        return m.group(1).strip()
    # fallback: last word
    parts = text.split()
    return parts[-1] if parts else ""

def parse_due_time(text: str):
    """Parse due time from text, return ISO string or None"""
    now = datetime.datetime.now()
    text_lower = text.lower()

    # Tomorrow
    if "tomorrow" in text_lower:
        due = now + datetime.timedelta(days=1)
        due = due.replace(hour=9, minute=0, second=0, microsecond=0)  # default 9am
    else:
        due = now

    # Time patterns
    time_match = re.search(r"at (\d{1,2})(?::(\d{2}))?\s*(am|pm)?", text_lower, re.I)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2)) if time_match.group(2) else 0
        ampm = time_match.group(3)
        if ampm and ampm.lower() == "pm" and hour != 12:
            hour += 12
        elif ampm and ampm.lower() == "am" and hour == 12:
            hour = 0
        due = due.replace(hour=hour, minute=minute, second=0, microsecond=0)

    # In X hours/days
    hours_match = re.search(r"in (\d+) hours?", text_lower)
    if hours_match:
        hours = int(hours_match.group(1))
        due = now + datetime.timedelta(hours=hours)

    days_match = re.search(r"in (\d+) days?", text_lower)
    if days_match:
        days = int(days_match.group(1))
        due = now + datetime.timedelta(days=days)

    return due.isoformat()

class NLPEngine:
    def __init__(self):
        self.weather_manager = WeatherNewsManager()

    def _handle_file(self, intent, text):
        if intent == "file.list":
            return file_manager.list_files()
        elif intent == "file.open":
            m = re.search(r"file (.+)", text, re.I)
            if m:
                filepath = m.group(1).strip()
                return file_manager.open_file(filepath)
            else:
                return "Please specify the file to open."
        elif intent == "file.organize":
            return file_manager.organize_by_extension()
        else:
            return "Unknown file action."

    def _handle_task(self, intent, text):
        if intent == "task.add":
            # Extract task name
            m = re.search(r"(?:add|create|remind me to)\s*(.+?)(?:\s*(?:tomorrow|at|in|\d+|$))", text, re.I)
            if m:
                task_name = m.group(1).strip()
                due_time = parse_due_time(text) or datetime.datetime.now().isoformat()
                task.add_task(task_name, due_time)
                return f"Task added: {task_name} (due: {due_time})"
            else:
                return "Please specify the task to add."
        elif intent == "task.list":
            tasks = task.get_tasks()
            if not tasks:
                return "No pending tasks."
            task_list = "\n".join([f"{t[0]}. {t[1]} (due: {t[2]})" for t in tasks])
            return f"Pending tasks:\n{task_list}"
        elif intent == "task.done":
            m = re.search(r"task (\d+)", text, re.I)
            if m:
                task_id = int(m.group(1))
                task.mark_task_done(task_id)
                return f"Task {task_id} marked as done."
            else:
                return "Please specify the task ID to mark as done."
        else:
            return "Unknown task action."

    def handle(self, text: str):
        text = text.strip()
        # match intents in order
        for intent_name, pattern in INTENTS:
            if pattern.search(text):
                # route
                try:
                    if intent_name.startswith("file"):
                        return self._handle_file(intent_name, text), intent_name
                    if intent_name.startswith("task"):
                        return self._handle_task(intent_name, text), intent_name
                    if intent_name == "weather":
                        city = extract_city(text) or "India"
                        return self.weather_manager.get_weather(city), intent_name
                    if intent_name == "news":
                        country = "in" if "india" in text.lower() else "us"
                        return self.weather_manager.get_news(country=country), intent_name
                    if intent_name == "email.send":
                        # attempt to parse "to ... subject ... body ..."
                        parsed = email_manager.parse_nl_email(text)
                        if parsed:
                            preview = email_manager.preview_email(parsed)
                            # don't auto-send; ask for confirmation
                            return f"Email parsed:\nTo: {parsed['to']}\nSubject: {parsed['subject']}\nBody: {parsed['body'][:200]}...\n\nSay 'confirm send' to send.", intent_name
                        else:
                            return "I couldn't parse the email details. Please provide: send email to <address> subject <text> body <text>", intent_name
                    if intent_name == "calc":
                        expr = text.lower().replace("calculate", "").replace("what is", "").replace("compute", "").strip()
                        return calculator.safe_eval(expr), intent_name
                    if intent_name == "convert":
                        return calculator.convert_units(text), intent_name
                    if intent_name == "web.search":
                        query = text.lower().replace("search", "").replace("google", "").replace("bing", "").strip()
                        return web_manager.search_web(query), intent_name
                    if intent_name == "web.open":
                        m = re.search(r"(?:open|visit|go to)\s*(.+)", text, re.I)
                        if m:
                            url = m.group(1).strip()
                            return web_manager.open_website(url), intent_name
                        else:
                            return "Please specify the website to open."
                    if intent_name == "system.open":
                        m = re.search(r"(?:open|start)\s*(.+)", text, re.I)
                        if m:
                            app = m.group(1).strip()
                            return system_manager.open_application(app), intent_name
                        else:
                            return "Please specify the application to open."
                    if intent_name == "system.command":
                        command = text.lower().strip()
                        return system_manager.system_command(command), intent_name
                    if intent_name == "system.volume":
                        m = re.search(r"(?:volume|sound)\s*(up|down|mute)", text, re.I)
                        if m:
                            action = m.group(1).strip()
                            return system_manager.volume_control(action), intent_name
                        else:
                            return "Please specify volume action (up, down, mute)."
                    if intent_name == "smalltalk":
                        return smalltalk.handle(text), intent_name
                except Exception as e:
                    return f"Sorry, I encountered an error: {e}", intent_name
        return smalltalk.handle(text), "smalltalk"
