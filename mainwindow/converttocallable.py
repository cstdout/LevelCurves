class ExpressionError(ValueError):
    pass


def convert_to_callable(declaration, variables=("x", "y")):
    code = (
        "from math import *\n"
        f"def _f({', '.join(variables)}):\n"
        f"    return {declaration}"
    )
    namespace = {}
    func = None
    try:
        exec(code, namespace)
        func = namespace["_f"]

        # trial call: catches unknown names
        func(*([1.0] * len(variables)))
    except SyntaxError as exc:
        raise ExpressionError(f"Invalid syntax: {exc.msg}") from exc
    except NameError as exc:
        raise ExpressionError(f"Unknown name: {exc}") from exc
    except ZeroDivisionError:
        raise ExpressionError("Division by zero.")
    except ValueError:
        raise ExpressionError("Value error")
    except OverflowError:
        raise ExpressionError("Overflow error")
    except Exception as exc:
        raise ExpressionError(f"Bad expression: {exc!r}") from exc
    return func
