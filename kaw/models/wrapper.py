"""Wrapper utilities."""

from typing import Any, Callable, Dict, ParamSpec, Type, TypeVar

from pydantic import BaseModel, RootModel

T = TypeVar("T", bound=BaseModel)
U = TypeVar("U")
P = ParamSpec("P")


def to_model(model: Type[T]) -> Callable[[Callable[P, Dict[str, Any]]], Callable[P, T]]:
    """A decorator which loads the return value of a function into a Pydantic model.

    Args:
        model: The Pydantic model to instantiate.

    Returns:
        BaseModel: The instantiated model.
    """

    def decorator(func: Callable[P, Dict[str, Any]]) -> Callable[P, T]:
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            res = func(*args, **kwargs)
            try:
                return model.model_validate(res)
            except Exception as e:
                print(res)
                raise e

        return wrapper

    return decorator


def many(func: Callable[P, RootModel[U]]) -> Callable[P, U]:
    """Decorator for RootModels that extracts and returns the "root" from a model.

    The top-level collection is extracted out of the RootModel instance. This can be
    more intuitive to operate with than having to access the collection through the
    "root" attribute.

    Example:
        class ExampleModel(BaseModel):
            root: List[xyz...]

        @many
        @to_model(ExampleModel)
        def get_xyz() -> Any:
            return router.xyz(...)

        The return type will be List[xyz...]

    Args:
        func: The function to wrap.
    """

    def decorator(*args: P.args, **kwargs: P.kwargs) -> U:
        res = func(*args, **kwargs)
        return res.root

    return decorator
