# src/agents/tools/canvas_tool.py
from typing import List, Literal, Optional
from pydantic import BaseModel, ValidationError
from jinja2 import Template


class CanvasSection(BaseModel):
    heading: str
    content: str


class CanvasRequest(BaseModel):
    output_type: Literal["markdown_report", "html_report", "code_snippet"]
    title: str
    sections: List[CanvasSection] = []
    language: Optional[str] = None
    code: Optional[str] = None


_MARKDOWN_REPORT_TEMPLATE = Template(
    "# {{ title }}\n\n"
    "{% for section in sections %}"
    "## {{ section.heading }}\n\n{{ section.content }}\n\n"
    "{% endfor %}"
)

_HTML_REPORT_TEMPLATE = Template(
    "<!DOCTYPE html>\n<html>\n<head><title>{{ title }}</title></head>\n<body>\n"
    "<h1>{{ title }}</h1>\n"
    "{% for section in sections %}"
    "<h2>{{ section.heading }}</h2>\n<p>{{ section.content }}</p>\n"
    "{% endfor %}"
    "</body>\n</html>"
)

_CODE_SNIPPET_TEMPLATE = Template(
    "# {{ title }}\n\n```{{ language }}\n{{ code }}\n```"
)

# top of generate_canvas_output, just inside the try block

def generate_canvas_output(
    output_type: Literal["markdown_report", "html_report", "code_snippet"],
    title: str,
    sections: Optional[List[dict]] = None,
    language: Optional[str] = None,
    code: Optional[str] = None,
) -> str:
    """
    Renders already-synthesized content into a final, structured output
    artifact: a Markdown report, an HTML report, or a labeled code snippet.

    This tool does NOT generate new facts, write new code, or do any
    reasoning of its own — it only formats content you have already
    gathered and organized into a clean, consistent final shape. Call this
    only after you have decided what the content should say.

    Args:
        output_type (str): One of "markdown_report", "html_report", or "code_snippet".
        title (str): A short, descriptive title for the output.
        sections (list[dict], optional): Required for "markdown_report" and
            "html_report". A list of {"heading": str, "content": str} dicts,
            one per section, in the order they should appear.
        language (str, optional): Required for "code_snippet" only — the
            programming language name (e.g. "python", "sql") used to label
            the code block.
        code (str, optional): Required for "code_snippet" only — the actual
            code content to present.

    Returns:
        str: The fully rendered output as a single string, ready to present
        as the finished deliverable. If the input is invalid or incomplete
        for the requested output_type, returns a clearly labeled error
        string instead of raising.
    """
    print(f"🎨 [Canvas Tool] Called with output_type='{output_type}', title='{title}'")
    try:
        request = CanvasRequest(
            output_type=output_type,
            title=title,
            sections=[CanvasSection(**s) for s in (sections or [])],
            language=language,
            code=code,
        )
    except ValidationError as e:
        return f"CANVAS_ERROR: Invalid input structure — {str(e)}"
    
    if request.output_type == "code_snippet":
        if not request.code or not request.language:
            return "CANVAS_ERROR: 'code_snippet' requires both 'language' and 'code'."
        return _CODE_SNIPPET_TEMPLATE.render(title=request.title, language=request.language, code=request.code)

    if not request.sections:
        return f"CANVAS_ERROR: '{request.output_type}' requires at least one section."

    if request.output_type == "markdown_report":
        return _MARKDOWN_REPORT_TEMPLATE.render(title=request.title, sections=request.sections)

    return _HTML_REPORT_TEMPLATE.render(title=request.title, sections=request.sections)