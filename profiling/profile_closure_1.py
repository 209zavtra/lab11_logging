"""Профилирование исправленного Closure_1: cProfile + timeit."""
import cProfile
import io
import pstats
import sys
import timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "debug"))
from closure_1_fixed import (SAMPLE_TEXT, TextProcessor, create_pipeline,
                             create_prefix_adder, create_replacer,
                             create_word_filter)

BIG_TEXT = (SAMPLE_TEXT + "\n") * 2000  # ~6000 строк

processor = TextProcessor([
    create_replacer("Python", "JAVA"),
    create_word_filter(3),
    create_prefix_adder("[OK] "),
])


def run_cprofile() -> str:
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(20):
        processor.process(BIG_TEXT)
    pr.disable()
    s = io.StringIO()
    pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(10)
    return s.getvalue()


def run_timeit() -> dict:
    n = 1000
    res = {}
    res["replacer"] = timeit.timeit(lambda: create_replacer("Python", "JAVA")(SAMPLE_TEXT), number=n)
    res["prefix_adder"] = timeit.timeit(lambda: create_prefix_adder(">> ")(SAMPLE_TEXT), number=n)
    res["word_filter"] = timeit.timeit(lambda: create_word_filter(5)(SAMPLE_TEXT), number=n)
    res["pipeline(3)"] = timeit.timeit(
        lambda: create_pipeline([create_replacer("Python", "JAVA"),
                                 create_word_filter(3),
                                 create_prefix_adder("[OK] ")])(SAMPLE_TEXT), number=n)
    res["TextProcessor.process"] = timeit.timeit(lambda: processor.process(SAMPLE_TEXT), number=n)
    return res


if __name__ == "__main__":
    print(run_cprofile())
    print(f"{'Функция':28}{'1000 вызовов, сек':>20}")
    for k, v in run_timeit().items():
        print(f"{k:28}{v:>20.4f}")
