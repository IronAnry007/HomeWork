import functools
from collections.abc import Callable
from typing import Any


def log(filename: str | None = None) -> Callable:
    """Логирует результат или ошибку выполнения функции.
    filename задан — пишет в файл, иначе выводит в консоль."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            def write(message: str) -> None:
                if filename:
                    with open(filename, "a", encoding="utf-8") as f:
                        f.write(message + "\n")
                else:
                    print(message)

            try:
                result = func(*args, **kwargs)
            except Exception as e:
                write(f"{func.__name__} error: {type(e).__name__}. Inputs: {args}, {kwargs}")
                raise
            write(f"{func.__name__} ok")
            return result

        return wrapper

    return decorator
