import re
import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell


def parse_gemini_response(response_text: str) -> list[dict]:
    """Parse Gemini response into a list of cells using marker delimiters."""
    # Split on cell markers
    pattern = r"###\s*(MARKDOWN_CELL|CODE_CELL)\s*###"
    parts = re.split(pattern, response_text)

    cells = []
    # parts[0] is text before the first marker (usually empty), then alternating: marker, content
    i = 1
    while i < len(parts) - 1:
        cell_type = parts[i].strip()
        cell_content = parts[i + 1].strip()
        if cell_content:
            if cell_type == "CODE_CELL":
                cell_content = strip_code_fences(cell_content)
            cells.append({
                "type": "markdown" if cell_type == "MARKDOWN_CELL" else "code",
                "content": cell_content,
            })
        i += 2

    # Fallback: if no markers found, wrap entire response in a single markdown cell
    if not cells:
        cells.append({
            "type": "markdown",
            "content": response_text.strip(),
        })

    return cells


def strip_code_fences(code: str) -> str:
    """Remove accidental markdown code fences from code cell content."""
    # Remove ```python ... ``` or ``` ... ``` wrapping
    code = re.sub(r"^```(?:python)?\s*\n?", "", code)
    code = re.sub(r"\n?```\s*$", "", code)
    return code.strip()


def build_notebook(cells: list[dict]) -> nbformat.NotebookNode:
    """Build a Jupyter notebook from parsed cells."""
    nb = new_notebook()
    nb.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.metadata.language_info = {
        "name": "python",
        "version": "3.10.0",
    }

    for cell in cells:
        if cell["type"] == "markdown":
            nb.cells.append(new_markdown_cell(cell["content"]))
        else:
            nb.cells.append(new_code_cell(cell["content"]))

    return nb


def save_notebook(nb: nbformat.NotebookNode, path: str):
    """Write notebook to disk."""
    with open(path, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)
