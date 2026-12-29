import re

BLOCK = re.compile(r'(===|!!! \w+|\?\?\? \w+) ".*"')
FENCE = re.compile(r' *(`{3,}|~{3,})')


def on_page_markdown(markdown, *, page, **kwargs):
    if not page.meta.get("explicit_blocks"):
        return markdown

    lines = []
    stack = []
    fence = None
    list_item = False
    list_indent = ""
    for number, line in enumerate(markdown.splitlines(), 1):
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
        elif match := FENCE.match(line):
            fence = match[1]
            list_indent = "    " if list_item and not line.startswith(" ") else ""
        elif BLOCK.fullmatch(line):
            list_item = False
            list_indent = ""
            lines.append("    " * len(stack) + line)
            stack.append((line[:3], number))
            continue
        elif line in ("===", "!!!", "???"):
            if not stack or stack[-1][0] != line:
                raise ValueError(f"{page.file.src_uri}: unexpected {line} near line {number}")
            list_item = False
            list_indent = ""
            stack.pop()
            continue
        elif line:
            if list_item and line.startswith("   "):
                if list_indent:
                    line = line[3:]
            else:
                list_indent = ""
                list_item = bool(re.match(r"^\d+\. ", line))
        lines.append("    " * len(stack) + list_indent + line if line else "")

    if stack:
        marker, number = stack[-1]
        raise ValueError(f"{page.file.src_uri}: unclosed {marker} near line {number}")
    return "\n".join(lines)
