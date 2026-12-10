import functools


def log(filename=None):
    """Логирует результат или ошибку выполнения функции.
    filename задан — пишет в файл, иначе выводит в консоль.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            def write(message):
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

    if callable(filename) and not isinstance(filename, str):
        func = filename
        filename = None
        return decorator(func)

    return decorator
