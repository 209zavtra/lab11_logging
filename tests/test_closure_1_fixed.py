"""Автотесты: проверяют, что все 7 багов действительно исправлены (бонус Б4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "debug"))
from closure_1_fixed import (SAMPLE_TEXT, TextAnalyzer, TextProcessor,
                             create_pipeline, create_prefix_adder,
                             create_replacer, create_word_filter)


def test_bug1_replacer_replaces_all():
    assert create_replacer("Python", "JAVA")("Python и Python") == "JAVA и JAVA"


def test_bug2_prefix_per_line():
    assert create_prefix_adder(">> ")(SAMPLE_TEXT).count(">> ") == 3


def test_bug3_word_filter_inclusive():
    assert create_word_filter(5)("ab abcde abcdefg") == "abcde abcdefg"


def test_bug4_pipeline_order():
    p = create_pipeline([create_replacer("Python", "JAVA"), create_prefix_adder("[OK] ")])
    assert p("Python язык") == "[OK] JAVA язык"


def test_bug5_history_not_shared():
    a1, a2 = TextAnalyzer("x"), TextAnalyzer("y")
    a1(create_replacer("x", "z"))
    assert a2.history() == []


def test_bug6_str_returns_text():
    assert str(TextAnalyzer(SAMPLE_TEXT)) == SAMPLE_TEXT[:50]


def test_bug7_process_returns_string():
    res = TextProcessor([create_word_filter(3)]).process(SAMPLE_TEXT)
    assert isinstance(res, str) and len(res) > 0
