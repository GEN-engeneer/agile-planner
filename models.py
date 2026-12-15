"""Модель данных планировщика Agile: задачи, спринты и доска."""

from dataclasses import dataclass, field, asdict
from datetime import date

STATUSES = ("todo", "in_progress", "done")
STATUS_TITLES = {"todo": "К выполнению", "in_progress": "В работе", "done": "Готово"}
PRIORITIES = ("low", "medium", "high")


@dataclass
class Task:
    id: int
    title: str
    points: int = 1
    priority: str = "medium"
    status: str = "todo"
    sprint_id: int | None = None

    def __post_init__(self):
        if not self.title.strip():
            raise ValueError("Название задачи не может быть пустым")
        if self.points < 1:
            raise ValueError("Оценка в story points должна быть не меньше 1")
        if self.priority not in PRIORITIES:
            raise ValueError(f"Приоритет должен быть одним из: {', '.join(PRIORITIES)}")
        if self.status not in STATUSES:
            raise ValueError(f"Статус должен быть одним из: {', '.join(STATUSES)}")


@dataclass
class Sprint:
    id: int
    name: str
    start: str
    end: str
    active: bool = True

    def __post_init__(self):
        if date.fromisoformat(self.end) < date.fromisoformat(self.start):
            raise ValueError("Дата окончания спринта раньше даты начала")


@dataclass
class Planner:
    tasks: list[Task] = field(default_factory=list)
    sprints: list[Sprint] = field(default_factory=list)

    # --- бэклог ---
    def add_task(self, title, points=1, priority="medium"):
        task = Task(self._next_id(self.tasks), title, points, priority)
        self.tasks.append(task)
        return task

    def backlog(self):
        """Задачи, не взятые ни в один спринт, отсортированные по приоритету."""
        order = {p: i for i, p in enumerate(reversed(PRIORITIES))}
        free = [t for t in self.tasks if t.sprint_id is None]
        return sorted(free, key=lambda t: (order[t.priority], t.id))

    def get_task(self, task_id):
        for task in self.tasks:
            if task.id == task_id:
                return task
        raise KeyError(f"Задача #{task_id} не найдена")

    # --- спринты ---
    def start_sprint(self, name, start, end):
        if self.active_sprint() is not None:
            raise ValueError("Сначала завершите текущий спринт")
        sprint = Sprint(self._next_id(self.sprints), name, start, end)
        self.sprints.append(sprint)
        return sprint

    def active_sprint(self):
        return next((s for s in self.sprints if s.active), None)

    def plan(self, task_id):
        sprint = self.active_sprint()
        if sprint is None:
            raise ValueError("Нет активного спринта")
        task = self.get_task(task_id)
        task.sprint_id = sprint.id
        return task

    def finish_sprint(self):
        """Закрывает спринт; незавершённые задачи возвращаются в бэклог."""
        sprint = self.active_sprint()
        if sprint is None:
            raise ValueError("Нет активного спринта")
        for task in self.sprint_tasks(sprint.id):
            if task.status != "done":
                task.sprint_id = None
                task.status = "todo"
        sprint.active = False
        return sprint

    def sprint_tasks(self, sprint_id):
        return [t for t in self.tasks if t.sprint_id == sprint_id]

    # --- доска ---
    def move(self, task_id, status):
        if status not in STATUSES:
            raise ValueError(f"Статус должен быть одним из: {', '.join(STATUSES)}")
        task = self.get_task(task_id)
        if task.sprint_id is None:
            raise ValueError("Задача ещё в бэклоге: сначала добавьте её в спринт")
        task.status = status
        return task

    def board(self):
        sprint = self.active_sprint()
        columns = {s: [] for s in STATUSES}
        if sprint is not None:
            for task in self.sprint_tasks(sprint.id):
                columns[task.status].append(task)
        return columns

    def stats(self, sprint_id=None):
        """Прогресс спринта в story points: (сделано, всего)."""
        if sprint_id is None:
            sprint = self.active_sprint()
            if sprint is None:
                raise ValueError("Нет активного спринта")
            sprint_id = sprint.id
        tasks = self.sprint_tasks(sprint_id)
        total = sum(t.points for t in tasks)
        done = sum(t.points for t in tasks if t.status == "done")
        return done, total

    # --- сериализация ---
    def to_dict(self):
        return {"tasks": [asdict(t) for t in self.tasks],
                "sprints": [asdict(s) for s in self.sprints]}

    @classmethod
    def from_dict(cls, data):
        return cls([Task(**t) for t in data.get("tasks", [])],
                   [Sprint(**s) for s in data.get("sprints", [])])

    @staticmethod
    def _next_id(items):
        return max((i.id for i in items), default=0) + 1
