"""Python syntax highlighter using Python's built-in tokenize module."""

import builtins
import io
import keyword
import tokenize

BUILTIN_NAMES = set(dir(builtins))
KEYWORDS = set(keyword.kwlist)
SOFT_KEYWORDS = set(getattr(keyword, "softkwlist", []))


def tokenize_code_lines(code_text, tab_width=4):
    """Tokenize Python code into per-line (text, token_type) segments."""
    expanded = code_text.replace("\t", " " * tab_width)
    raw_lines = expanded.splitlines()
    if not raw_lines:
        return [[("", "default")]]

    line_spans = {i + 1: [] for i in range(len(raw_lines))}
    prev_tok_type = None
    prev_tok_str = ""

    try:
        reader = io.StringIO(expanded).readline
        tokens = list(tokenize.generate_tokens(reader))
        for tok in tokens:
            tok_type = tok.type
            tok_str = tok.string
            start_line, start_col = tok.start
            end_line, end_col = tok.end

            if tok_type in (
                tokenize.ENCODING,
                tokenize.NEWLINE,
                tokenize.NL,
                tokenize.INDENT,
                tokenize.DEDENT,
                tokenize.ENDMARKER,
            ):
                continue

            category = _classify_token(tok_type, tok_str, prev_tok_type, prev_tok_str)

            if start_line == end_line:
                if start_line in line_spans:
                    line_spans[start_line].append((start_col, end_col, category))
            else:
                for ln in range(start_line, end_line + 1):
                    if ln not in line_spans:
                        continue
                    line_len = len(raw_lines[ln - 1])
                    c0 = start_col if ln == start_line else 0
                    c1 = end_col if ln == end_line else line_len
                    line_spans[ln].append((c0, c1, category))

            if tok_type not in (tokenize.COMMENT,):
                prev_tok_type = tok_type
                prev_tok_str = tok_str

    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass

    result_lines = []
    for idx, line_text in enumerate(raw_lines, start=1):
        spans = sorted(line_spans.get(idx, []), key=lambda s: s[0])
        if not spans:
            result_lines.append([(line_text, "default")])
            continue

        segments = []
        cursor = 0
        for start_c, end_c, cat in spans:
            start_c = max(cursor, min(start_c, len(line_text)))
            end_c = max(start_c, min(end_c, len(line_text)))
            if start_c > cursor:
                segments.append((line_text[cursor:start_c], "default"))
            if end_c > start_c:
                segments.append((line_text[start_c:end_c], cat))
            cursor = end_c

        if cursor < len(line_text):
            segments.append((line_text[cursor:], "default"))

        result_lines.append(segments if segments else [("", "default")])

    return result_lines


def _classify_token(tok_type, tok_str, prev_type, prev_str):
    if tok_type == tokenize.COMMENT:
        return "comment"
    if tok_type == tokenize.STRING:
        return "string"
    if tok_type == tokenize.NUMBER:
        return "number"
    if tok_type == tokenize.OP:
        if tok_str == "@":
            return "decorator"
        return "operator"
    if tok_type == tokenize.NAME:
        if prev_type == tokenize.OP and prev_str == "@":
            return "decorator"
        if prev_type == tokenize.NAME and prev_str in ("def", "class"):
            return "definition"
        if tok_str in KEYWORDS or tok_str in SOFT_KEYWORDS:
            return "keyword"
        if tok_str in ("self", "cls"):
            return "self_cls"
        if tok_str in BUILTIN_NAMES:
            return "builtin"
    return "default"
