"""Agile-планировщик для личного пользования: командная строка.

Примеры:
    python planner.py add "Прочитать главу 3" --points 2 --priority high
    python planner.py backlog
    python planner.py sprint "Неделя 1" 2026-12-15 2026-12-21
    python planner.py plan 1
    python planner.py move 1 in_progress
    python planner.py board
    python planner.py stats
    python planner.py finish
"""

import argparse
import sys

import storage
from models import PRIORITIES, STATUSES, STATUS_TITLES


def build_parser():
    p = argparse.ArgumentParser(description="Agile-планировщик для личного пользования")
    sub = p.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="добавить задачу в бэклог")
    add.add_argument("title")
    add.add_argument("--points", type=int, default=1, help="оценка в story points")
    add.add_argument("--priority", choices=PRIORITIES, default="medium")

    sub.add_parser("backlog", help="показать бэклог")

    sp = sub.add_parser("sprint", help="начать спринт")
    sp.add_argument("name")
    sp.add_argument("start", help="дата начала, ГГГГ-ММ-ДД")
    sp.add_argument("end", help="дата окончания, ГГГГ-ММ-ДД")

    plan = sub.add_parser("plan", help="взять задачу в текущий спринт")
    plan.add_argument("task_id", type=int)

    mv = sub.add_parser("move", help="сменить статус задачи на доске")
    mv.add_argument("task_id", type=int)
    mv.add_argument("status", choices=STATUSES)

    sub.add_parser("board", help="показать доску текущего спринта")
    sub.add_parser("stats", help="прогресс текущего спринта")
    sub.add_parser("finish", help="завершить текущий спринт")
    return p


def fmt(task):
    return f"#{task.id} [{task.priority}] {task.title} ({task.points} SP)"


def run(args, planner):
    if args.command == "add":
        print("Добавлено:", fmt(planner.add_task(args.title, args.points, args.priority)))
    elif args.command == "backlog":
        items = planner.backlog()
        print("Бэклог пуст" if not items else "\n".join(fmt(t) for t in items))
    elif args.command == "sprint":
        s = planner.start_sprint(args.name, args.start, args.end)
        print(f"Начат спринт «{s.name}»: {s.start} — {s.end}")
    elif args.command == "plan":
        print("В спринте:", fmt(planner.plan(args.task_id)))
    elif args.command == "move":
        t = planner.move(args.task_id, args.status)
        print(f"{fmt(t)} -> {STATUS_TITLES[t.status]}")
    elif args.command == "board":
        for status, tasks in planner.board().items():
            print(f"== {STATUS_TITLES[status]} ==")
            for t in tasks:
                print("  " + fmt(t))
    elif args.command == "stats":
        done, total = planner.stats()
        percent = round(done / total * 100) if total else 0
        print(f"Выполнено {done} из {total} SP ({percent}%)")
    elif args.command == "finish":
        s = planner.finish_sprint()
        print(f"Спринт «{s.name}» завершён, незакрытые задачи возвращены в бэклог")


def main(argv=None):
    args = build_parser().parse_args(argv)
    planner = storage.load()
    try:
        run(args, planner)
    except (ValueError, KeyError) as e:
        print("Ошибка:", e.args[0] if e.args else e, file=sys.stderr)
        return 1
    storage.save(planner)
    return 0


if __name__ == "__main__":
    sys.exit(main())
