## Логирование

Модуль `src/textlab/logger.py`, функция `setup_logging(log_file, verbose)`.
Логи пишутся одновременно в консоль и в файл `data/app.log` (режим дозаписи `a`).
Формат: `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.

| Уровень | Когда используется | Консоль |
|---|---|---|
| DEBUG | шаги конвейера, вызовы декораторов | только с `-v` / `--verbose` |
| INFO | обычные события («Загружено книг: N») | всегда |
| WARNING | нештатно, но работа продолжается («Файл пуст») | всегда |
| ERROR | ошибки («Ошибка: …») | всегда |

В файл всегда пишется всё (от DEBUG).

```bash
python main.py -i data/books.json --mode process        # INFO и выше
python main.py -i data/books.json --mode process -v     # + DEBUG
```

## Отладка

Баги найдены через отладчик (VS Code: клик слева от номера строки → F5; PyCharm: Shift+F9;
без IDE: `import pdb; pdb.set_trace()`). Шаги: F10 — Step Over, F11 — Step Into, значения смотрим в панели Variables/Watch.
Отчёт: [REPORT_DEBUGGING.md](REPORT_DEBUGGING.md). Исправленный скрипт: `debug/closure_1_fixed.py`, тесты: `tests/`.

## Профилирование

```bash
python -m cProfile -s cumulative main.py -i data/books.json --mode process
python -m cProfile -o profiling/out.prof main.py -i data/books.json --mode process
python profiling/profile_closure_1.py        # cProfile + timeit
python -m timeit -s "from debug.closure_1_fixed import *" "create_word_filter(5)('a bb ccccc')"
```
Отчёт: [REPORT_PROFILING.md](REPORT_PROFILING.md).
