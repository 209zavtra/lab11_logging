# Отчёт о профилировании (ЛР 11, Этап 3)

Объект: **исправленный** модуль `debug/closure_1_fixed.py` (профилирование «багнутой» версии не выполнялось).
Скрипт: `profiling/profile_closure_1.py`. Полный вывод: `profiling/profile_results.txt`.
Python 3.12; вход — текст ~6000 строк (`SAMPLE_TEXT * 2000`), конвейер: replacer → word_filter(3) → prefix_adder.

## 1. cProfile — топ-5 по cumulative time (20 запусков `process`)
| # | Функция | ncalls | tottime, с | cumtime, с |
|---|---|---|---|---|
| 1 | `TextProcessor.process` | 20 | 0.011 | 0.221 |
| 2 | `word_filter` | 20 | 0.080 | 0.194 |
| 3 | `builtins.len` | 800 080 | 0.056 | 0.056 |
| 4 | `str.split` | 40 | 0.044 | 0.044 |
| 5 | `str.join` | 40 | 0.017 | 0.017 |

Всего 800 527 вызовов функций за 0.221 с. Основное время (~88 %) уходит в `word_filter`.

## 2. timeit — 1000 вызовов на `SAMPLE_TEXT`
| Функция | Время, с |
|---|---|
| `replacer` | 0.0007 |
| `prefix_adder` | 0.0014 |
| `word_filter` | 0.0022 |
| `pipeline` из 3 функций | 0.0043 |
| `TextProcessor.process` | 0.0039 |

## 3. Сравнение режимов проекта ЛР 10 (process / analyze / stats)
> ⚠ Заполнить цифрами из своего проекта ЛР 10:
> `python -m cProfile -s cumulative main.py -i data/books.json --mode process` (затем `--mode analyze`, `--mode stats`),
> выписать «function calls … in X seconds» для каждого режима в таблицу.

| Режим | Время, с | Вызовов функций |
|---|---|---|
| process | … | … |
| analyze | … | … |
| stats | … | … |

## 4. Рекомендации по оптимизации
1. В `word_filter` вызов `len(word)` делается 800 тыс. раз; `len` в list comprehension дорог при больших текстах — можно использовать `re.findall(r'\S{%d,}' % n, text)` или `filter` с `functools.partial`, это переносит цикл в C.
2. Конвейер из `replacer → word_filter → prefix_adder` делает несколько проходов по тексту (`split`/`join` дважды); можно объединять соседние шаги.
3. `logger.debug` в `process` вызывается на каждый шаг — при `INFO` стоимость минимальна (проверка уровня), но для тяжёлых f-строк лучше использовать ленивое форматирование `%s` (уже сделано).
