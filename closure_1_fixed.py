# -*- coding: utf-8 -*-
"""Исправленный скрипт Closure_1 (ЛР 11, Этап 2). Все 7 багов исправлены.

Вместо print() используется logging (дочерний логгер "textlab.closure_1").
"""
import functools
import logging
from typing import Callable, List, Optional

logger = logging.getLogger("textlab.closure_1")

TextTransformer = Callable[[str], str]


# ============================================================
# 1. Фабрики преобразователей текста
# ============================================================

def create_replacer(old: str, new: str) -> TextTransformer:
    """Возвращает функцию, заменяющую все вхождения old на new в тексте."""
    def replacer(text: str) -> str:
        # БАГ 1 исправлен: было replace(old, new, 1) — заменялось только первое
        return text.replace(old, new)
    replacer.__name__ = f"replacer('{old}' -> '{new}')"
    return replacer


def create_prefix_adder(prefix: str) -> TextTransformer:
    """Возвращает функцию, добавляющую prefix в начало каждой строки текста."""
    def prefix_adder(text: str) -> str:
        # БАГ 2 исправлен: было text.split() (по словам) — нужно по строкам
        lines = text.split('\n')
        return '\n'.join(prefix + line for line in lines)
    prefix_adder.__name__ = f"prefix_adder('{prefix}')"
    return prefix_adder


def create_word_filter(min_length: int) -> TextTransformer:
    """Возвращает функцию, удаляющую из текста все слова короче min_length."""
    def word_filter(text: str) -> str:
        words = text.split()
        # БАГ 3 исправлен: было len(word) > min_length (слова длины min_length терялись)
        filtered = [word for word in words if len(word) >= min_length]
        return ' '.join(filtered)
    word_filter.__name__ = f"word_filter(>={min_length})"
    return word_filter


def create_pipeline(funcs: List[TextTransformer]) -> TextTransformer:
    """Возвращает функцию, применяющую список преобразователей последовательно."""
    def pipeline(text: str) -> str:
        result = text
        # БАГ 4 исправлен: было reversed(funcs) — порядок был обратный
        for f in funcs:
            result = f(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


# ============================================================
# 2. Декораторы
# ============================================================

def log_calls(func: Callable) -> Callable:
    """Декоратор, логирующий вызовы функции: имя, аргументы, результат."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        logger.debug("%s(args=%s, kwargs=%s) -> %s", func.__name__, args, kwargs, result)
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор, считающий количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    logger.warning("Попытка %d/%d не удалась: %s", attempt + 1, times, e)
            raise last_exception
        return wrapper
    return decorator


# ============================================================
# 3. Класс-анализатор текста
# ============================================================

class TextAnalyzer:
    """Класс-анализатор, хранящий текст и применяющий к нему преобразователи."""

    # БАГ 5 исправлен: было history: List[str] = [] (общий мутабельный список)
    def __init__(self, text: str, history: Optional[List[str]] = None):
        self._data = text
        self._history = list(history) if history is not None else []

    def __call__(self, transformer: Callable) -> None:
        """Применяет преобразователь к тексту, мутирует объект, обновляет историю."""
        self._data = transformer(self._data)
        name = getattr(transformer, '__name__', str(transformer))
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._data)

    def __str__(self) -> str:
        """Красивое представление: первые 50 символов текста."""
        # БАГ 6 исправлен: раньше возвращался адрес объекта в памяти
        return self._data[:50]

    def history(self) -> List[str]:
        return list(self._history)


# ============================================================
# 4. Класс-конвейер
# ============================================================

class TextProcessor:
    """Класс-конвейер, применяющий список преобразователей к тексту."""

    def __init__(self, transformers: List[TextTransformer]):
        self._transformers = list(transformers)

    def process(self, text: str) -> str:
        """Применяет все преобразователи последовательно с логированием."""
        current = text
        for t in self._transformers:
            name = getattr(t, '__name__', str(t))
            current = t(current)
            logger.debug("[%s] длина результата: %d", name, len(current))
        logger.debug("[FINAL] Итоговая длина: %d символов", len(current))
        # БАГ 7 исправлен: добавлен возврат результата
        return current

    def __len__(self) -> int:
        return len(self._transformers)

    def __iter__(self):
        return iter(self._transformers)


SAMPLE_TEXT = """Python это мощный язык программирования
Он используется для анализа данных и машинного обучения
Студенты ИТМО изучают его на первом курсе"""


if __name__ == "__main__":
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    from textlab.logger import setup_logging

    log = setup_logging(Path("data/app.log"), verbose="-v" in sys.argv)
    log.info("Тестирование исправленного скрипта (Closure_1)")

    # В SAMPLE_TEXT слово "Python" встречается только один раз, поэтому для
    # проверки бага берём текст с двумя вхождениями.
    r = create_replacer("Python", "JAVA")("Python и Python")
    log.info("Тест 1: 'JAVA' в результате: %d (ожидаем 2)", r.count("JAVA"))

    r = create_prefix_adder(">> ")(SAMPLE_TEXT)
    log.info("Тест 2: префиксов: %d (ожидаем 3)", r.count(">> "))

    r = create_word_filter(5)("Я ел кашу утром сегодня")
    log.info("Тест 3: результат фильтра: '%s' (ожидаем 'утром сегодня': "
             "'утром' = 5 букв остаётся, 'кашу' = 4 буквы удаляется)", r)

    r = create_pipeline([create_replacer("Python", "JAVA"),
                         create_prefix_adder("[OK] ")])("Python язык")
    log.info("Тест 4: конвейер: '%s' (ожидаем '[OK] JAVA язык')", r)

    a1, a2 = TextAnalyzer("Первый текст"), TextAnalyzer("Второй текст")
    a1(create_replacer("Первый", "ИЗМЕНЁННЫЙ"))
    log.info("Тест 5: история a1=%s, a2=%s (ожидаем a2 == [])", a1.history(), a2.history())

    log.info("Тест 6: str(analyzer) = '%s'", TextAnalyzer(SAMPLE_TEXT))

    res = TextProcessor([create_word_filter(3)]).process(SAMPLE_TEXT)
    log.info("Тест 7: process вернул %s", type(res).__name__)
    log.warning("Это пример WARNING")
    log.error("Это пример ERROR")
