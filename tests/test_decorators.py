import pathlib

import pytest

from src.decorators import log

# ---------- Успешное выполнение ----------


def test_success_log_to_console(capsys: pytest.CaptureFixture[str]) -> None:
    """При успехе в консоль выводится 'имя ok'."""

    @log()
    def my_function(x: int, y: int) -> int:
        return x + y

    result = my_function(1, 2)

    captured = capsys.readouterr()
    assert result == 3
    assert captured.out == "my_function ok\n"


def test_success_log_with_kwargs(capsys: pytest.CaptureFixture[str]) -> None:
    """Именованные аргументы не мешают успешному логу."""

    @log()
    def my_function(x: int, y: int) -> int:
        return x + y

    my_function(x=1, y=2)

    captured = capsys.readouterr()
    assert captured.out == "my_function ok\n"


def test_success_returns_value(capsys: pytest.CaptureFixture[str]) -> None:
    """Декоратор возвращает результат оригинальной функции."""

    @log()
    def multiply(x: int, y: int) -> int:
        return x * y

    assert multiply(4, 5) == 20

    captured = capsys.readouterr()
    assert captured.out == "multiply ok\n"


# ---------- Ошибки ----------


def test_error_log_to_console(capsys: pytest.CaptureFixture[str]) -> None:
    """При ошибке выводятся имя функции, тип ошибки и входные параметры."""

    @log()
    def my_function(x: int, y: str) -> int:
        return x + y  # type: ignore[operator]

    with pytest.raises(TypeError):
        my_function(1, "2")

    captured = capsys.readouterr()
    assert "my_function error: TypeError" in captured.out
    assert "Inputs: (1, '2'), {}" in captured.out


def test_error_is_not_swallowed(capsys: pytest.CaptureFixture[str]) -> None:
    """Декоратор не глотает исключения — оно доходит до вызывающего кода."""

    @log()
    def divide(a: int, b: int) -> float:
        return a / b

    with pytest.raises(ZeroDivisionError):
        divide(1, 0)

    captured = capsys.readouterr()
    assert "divide error: ZeroDivisionError" in captured.out


def test_kwargs_in_error_message(capsys: pytest.CaptureFixture[str]) -> None:
    """Именованные аргументы тоже попадают в сообщение об ошибке."""

    @log()
    def my_function(x: int, y: str) -> int:
        return x + y  # type: ignore[operator]

    with pytest.raises(TypeError):
        my_function(x=1, y="2")

    captured = capsys.readouterr()
    assert "Inputs: (), {'x': 1, 'y': '2'}" in captured.out


# ---------- Запись в файл ----------


def test_success_log_to_file(tmp_path: pathlib.Path) -> None:
    """filename задан — строка 'ok' уходит в файл, не в консоль."""

    logfile = tmp_path / "mylog.txt"

    @log(filename=str(logfile))
    def my_function(x: int, y: int) -> int:
        return x + y

    my_function(1, 2)

    content = logfile.read_text(encoding="utf-8")
    assert content == "my_function ok\n"


def test_error_log_to_file(tmp_path: pathlib.Path) -> None:
    """При ошибке в файл пишется имя, тип ошибки и параметры."""

    logfile = tmp_path / "mylog.txt"

    @log(filename=str(logfile))
    def my_function(x: int, y: str) -> int:
        return x + y  # type: ignore[operator]

    with pytest.raises(TypeError):
        my_function(1, "2")

    content = logfile.read_text(encoding="utf-8")
    assert "my_function error: TypeError" in content
    assert "Inputs: (1, '2'), {}" in content


def test_file_log_appends(tmp_path: pathlib.Path) -> None:
    """Файл дописывается, а не перезаписывается."""

    logfile = tmp_path / "mylog.txt"

    @log(filename=str(logfile))
    def my_function(x: int, y: int) -> int:
        return x + y

    my_function(1, 2)
    my_function(3, 4)

    lines = logfile.read_text(encoding="utf-8").splitlines()
    assert lines == ["my_function ok", "my_function ok"]
