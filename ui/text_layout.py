"""Width-aware text for the fixed-resolution interface."""


def wrap_text(text, font, width):
    if font.size(text)[0] <= width:
        yield text
        return
    line = ''
    for word in text.split():
        candidate = f'{line} {word}' if line else word
        if line and font.size(candidate)[0] > width:
            yield line
            line = word
        else:
            line = candidate
    if line:
        yield line


def fit_text(lines, fonts, width, height, paragraph_gap=0):
    """Prefer larger fonts, wrapping without dropping text or blank lines."""
    for font in fonts:
        paragraphs = [list(wrap_text(line, font, width)) for line in lines]
        row_height = font.get_linesize()
        content_height = sum(len(p)*row_height for p in paragraphs)
        content_height += paragraph_gap*max(0, len(paragraphs)-1)
        if content_height <= height:
            break
    offset = 0
    for paragraph in paragraphs:
        for line in paragraph:
            yield line, font, offset
            offset += row_height
        offset += paragraph_gap
