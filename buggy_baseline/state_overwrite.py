from typing import Annotated, Any, TypedDict

def overwrite(_old: list[Any], new: list[Any]) -> list[Any]:
    return new  # BUG: replaces previous parallel results

class BuggyState(TypedDict, total=False):
    checks: Annotated[list[dict[str, Any]], overwrite]
