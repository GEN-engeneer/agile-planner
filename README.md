# Agile-планировщик для личного пользования

Консольная программа для планирования личных задач по принципам Agile/Scrum:
бэклог с приоритетами и оценками в story points, спринты фиксированной длины,
доска «К выполнению / В работе / Готово» и прогресс спринта.

Учебный проект рейтинговой работы по дисциплине «Проектная деятельность в ИТ» (МУИВ).

## Требования

- Python 3.10 или новее, сторонние библиотеки не нужны.

## Запуск

```
python planner.py add "Прочитать главу 3" --points 2 --priority high
python planner.py backlog
python planner.py sprint "Неделя 1" 2026-12-15 2026-12-21
python planner.py plan 1
python planner.py move 1 in_progress
python planner.py board
python planner.py stats
python planner.py finish
```

Данные хранятся в файле `planner_data.json` в текущей папке.

## Тесты

```
python -m unittest discover -s tests -t .
```

## Ветки репозитория (ИСР по жизненному циклу)

| Ветка | Этап ЖЦ | Содержимое |
|---|---|---|
| `main` | Эксплуатация | стабильные выпуски |
| `develop` | Интеграция | сборка результатов этапов |
| `stage/01-analysis` | Анализ требований | `docs/requirements.md` |
| `stage/02-design` | Проектирование | `docs/architecture.md` |
| `stage/03-development` | Разработка | `models.py`, `storage.py`, `planner.py` |
| `stage/04-testing` | Тестирование | `tests/`, `docs/testing.md` |
| `stage/05-deployment` | Внедрение | `CHANGELOG.md`, тег `v1.0.0` |
| `stage/06-maintenance` | Сопровождение | исправления после выпуска |

Отчёт по рейтинговой работе по Git
