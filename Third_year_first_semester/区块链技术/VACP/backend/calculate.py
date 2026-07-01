import jieba.posseg as pseg

def calculate_info_complexity(text):
    words = pseg.cut(text)

    content_pos = {'n', 'v', 'a'}

    content_count = 0
    total_count = 0

    for w, p in words:
        total_count += 1
        if p.startswith(('n', 'v', 'a')):
            content_count += 1

    if total_count == 0:
        return 0.0

    info_complexity = round(content_count / 100, 3)
    return info_complexity