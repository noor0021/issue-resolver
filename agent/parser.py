import ast
import re
from dataclasses import dataclass

FENCE = re.compile(
    r"```(?:python|py)?\s*\n(.*?)(?:```|\Z)",
    re.DOTALL | re.IGNORECASE,
)


@dataclass
class ParseResult:
    ok: bool
    code: str = ""
    reason: str = ""


def extract_code(raw: str) -> ParseResult:
    """Turn a model response into valid Python source, or explain why not."""
    if not raw or not raw.strip():
        return ParseResult(False, reason="empty response")

    blocks = FENCE.findall(raw)
    if blocks:
        code = max(blocks, key=len)
    else:
        code = raw

    code = code.strip()
    code = re.sub(r"^```(?:python|py)?\s*", "", code)
    code = re.sub(r"```\s*$", "", code)
    code = code.strip()

    if not code:
        return ParseResult(False, reason="no code found")

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return ParseResult(False, reason=f"syntax error: line {e.lineno}: {e.msg}")

    has_def = any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        for node in tree.body
    )
    if not has_def:
        return ParseResult(False, reason="no function or class defined")

    return ParseResult(True, code=code + "\n")
