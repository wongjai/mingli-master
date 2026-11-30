"""Traditional Chinese display conversion; chart data and rules stay unchanged."""
import re
import sys

_converter = None


def to_traditional(text: str) -> str:
    """Convert final HTML to Hong Kong Traditional Chinese, preserving Ziwei terms."""
    global _converter
    if _converter is None:
        try:
            from opencc import OpenCC
        except ImportError:
            print('繁體轉換套件未安裝，請執行 python3 -m pip install '
                  'opencc-python-reimplemented；本次保留原文。', file=sys.stderr)
            return text
        _converter = OpenCC('s2hk')

    # A per-input prefix prevents collisions with literal placeholder-like text.
    prefix = '__MINGLI_PROT_'
    while prefix in text:
        prefix = '_' + prefix
    restored = {}

    def protect(value):
        token = f'{prefix}{len(restored)}__'
        restored[token] = value
        return token

    chou = protect('丑')
    text = re.sub(r'([甲乙丙丁戊己庚辛壬癸])丑', lambda m: m[1] + chou, text)
    text = re.sub(r'丑([宫宮时時])', lambda m: chou + m[1], text)
    text = re.sub(r'(>)丑(<)', lambda m: m[1] + chou + m[2], text)
    text = re.sub(r'([：:\[\(（\s·])丑(?=[）\)\]\s<，。；·]|$)',
                  lambda m: m[1] + chou, text)

    terms = {
        '紫微斗数': '紫微斗數', '斗数': '斗數', '斗數': '斗數',
        '天干': '天干', '地支': '地支', '干支': '干支', '年干': '年干',
        '宫干': '宮干', '宮干': '宮干', '流年干': '流年干', '大限干': '大限干',
        '武曲': '武曲', '文曲': '文曲', '咸池': '咸池',
        '三台': '三台', '台辅': '台輔', '台輔': '台輔',
        '公历': '公曆', '农历': '農曆', '阳历': '陽曆', '阴历': '陰曆',
        '化禄': '化祿', '化权': '化權', '闰': '閏', '腊': '臘',
    }
    pattern = '|'.join(re.escape(term) for term in sorted(terms, key=len, reverse=True))
    text = re.sub(pattern, lambda m: protect(terms[m[0]]), text)
    text = _converter.convert(text)
    for token, value in restored.items():
        text = text.replace(token, value)

    fixes = {'鬥數': '斗數', '天幹': '天干', '幹支': '干支',
             '武麴': '武曲', '文麴': '文曲', '鹹池': '咸池',
             '公歷': '公曆', '農歷': '農曆'}
    for source, target in fixes.items():
        text = text.replace(source, target)
    return text
