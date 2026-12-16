# Отчёт об отладке (ЛР 11, Этап 2) — вариант Closure_1

Файл с багами: `debug/closure_1_buggy.py` · исправленная версия: `debug/closure_1_fixed.py`
Отладчик: VS Code (F5), точки останова, Step Over (F10) / Step Into (F11), панель Variables / Watch.
`print()` для поиска багов не использовался.

| № | Где (функция / строка в исходнике) | Как проявлялся | Как нашёл (отладчик) | Как исправил |
|---|---|---|---|---|
| 1 | `create_replacer` → `replacer`, `text.replace(old, new, 1)` | Заменялось только первое вхождение: `"Python и Python"` → `"JAVA и Python"` | Точка останова на `return` в `replacer`, в Watch выражение `text.count(old)` = 2, а аргумент `count` = 1 | Убрал третий аргумент: `text.replace(old, new)` |
| 2 | `create_prefix_adder` → `prefix_adder`, `text.split()` + `'\n'.join(...)` | Префикс добавлялся к каждому слову (20 префиксов вместо 3), строки разваливались | Breakpoint в `prefix_adder`, Step Over → в переменной `words` список из 20 слов, а не 3 строк | `lines = text.split('\n')`, префикс добавляется к каждой строке |
| 3 | `create_word_filter` → `word_filter`, `len(word) > min_length` | Слова длиной ровно `min_length` удалялись (`утром` при `min_length=5`); `__name__` при этом заявлял `>=` | Breakpoint внутри list comprehension, Watch `len(word) > min_length` для `"утром"` → `False` | Заменил `>` на `>=` |
| 4 | `create_pipeline` → `pipeline`, `for f in reversed(funcs)` | Порядок применения обратный: `'[OK] JAVA\n[OK] язык'` вместо `'[OK] JAVA язык'` | Breakpoint в цикле, Step Over; в Variables `f` на 1-й итерации — `prefix_adder`, а должен быть `replacer` | Убрал `reversed()`: `for f in funcs` |
| 5 | `TextAnalyzer.__init__`, `history: List[str] = []` | История `analyzer2` содержала запись, сделанную через `analyzer1` | Breakpoint после создания двух объектов, в Variables `analyzer1._history is analyzer2._history` → `True` (один `id`) | `history: Optional[List[str]] = None`, внутри `self._history = list(history) if history else []` |
| 6 | `TextAnalyzer.__str__` | `str(analyzer)` давал `<TextAnalyzer object at 0x...>` вместо первых 50 символов | Step Into на `str(analyzer)` → вход в `__str__`, видно, что возвращается `hex(id(self))` | `return self._data[:50]` |
| 7 | `TextProcessor.process`, нет `return` | `process()` возвращал `None` (`type(result).__name__ == 'NoneType'`) | Step Over до конца функции: после последней строки отладчик выходит из функции, в Debug Console / Return value — `None` | Добавил `return current` |

## Замечание по тестовым данным в исходном скрипте
* Тест 1 ожидает 2 вхождения «Python», но в `SAMPLE_TEXT` оно одно → тест не ловит баг №1. Для проверки использован текст `"Python и Python"`.
* Тест 3 заявляет, что «кашу» — 5 букв, но в слове 4 буквы. Корректная проверка: при `min_length=5` остаются `утром сегодня`.

## Проверка
`python -m unittest`/`pytest tests/` — 7 тестов, по одному на каждый баг (бонус Б4).
