def split_blocks(text):
    """Делит ответ на части: (это_код, язык, содержимое)."""
    blocks, lines, is_code, language = [], [], False, ""
    for line in text.split("\n") + ["```"]:
        if line.strip().startswith("```"):
            content = "\n".join(lines).strip("\n")
            if content:
                blocks.append((is_code, language, content))
            language = "" if is_code else line.strip()[3:]
            is_code, lines = not is_code, []
        else:
            lines.append(line)
    return blocks