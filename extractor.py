import re
import math
import pandas as pd

def clean_text(s):
    if pd.isna(s):
        return ""
    s = str(s)
    s = re.sub(r'<[^>]*>', ' ', s)
    s = s.replace('&nbsp;', ' ')
    s = s.replace('×', 'x')
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def norm_unit(u):
    if not u: return ""
    u = u.strip().lower()
    table = {
        'inch':'in','inches':'in','"':'in','in':'in',
        "''":'in','′″':'in',
        'cm':'cm','centimeter':'cm','centimeters':'cm',
        'mm':'mm','millimeter':'mm','millimeters':'mm',
        'm':'m','meter':'m','meters':'m',
        'ft':'ft','feet':'ft','foot':'ft',"'":'ft'
    }
    return table.get(u, u)

def to_cm(value, unit):
    try:
        v = float(value)
    except Exception:
        return None
    u = norm_unit(unit)
    if u in ("", "cm"): return v
    if u == "mm": return v/10.0
    if u == "m": return v*100.0
    if u == "in": return v*2.54
    if u == "ft": return v*30.48
    return None

TOKEN_MAP = {
    'l':'length','len':'length','length':'length',
    'b':'width','breadth':'width','w':'width','width':'width',
    'd':'depth','dep':'depth','depth':'depth',
    'h':'height','ht':'height','height':'height'
}

def parse_order_tokens(order_str):
    parts = re.split(r'\s*[xX]\s*', order_str.strip())
    tokens = []
    for p in parts:
        p = p.strip().lower()
        p = re.sub(r'[^a-z]', '', p)
        tokens.append(TOKEN_MAP.get(p, p))
    return tokens

re_paren = re.compile(r'\(([^)]{3,80})\)')
re_triple_nums = re.compile(
    r'([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?\s*[xX]\s*'
    r'([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?\s*[xX]\s*'
    r'([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?'
)
re_label_then_num = re.compile(r'(?i)(?:^|[\s,;/\-\|])(?:height|ht|h)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?')
re_num_then_paren_h = re.compile(r'(?i)([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?\s*\(\s*h(?:eigh)?t?\s*\)')
re_num_suffix_h = re.compile(r'(?i)([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?\s*h\b')

def extract_height_cm(text):
    s = clean_text(text)
    if not s:
        return None

    paren_matches = re_paren.findall(s)
    triple_match = re_triple_nums.search(s)
    if paren_matches and triple_match:
        nums = [triple_match.group(1), triple_match.group(3), triple_match.group(5)]
        units = [triple_match.group(2), triple_match.group(4), triple_match.group(6)]
        units = [norm_unit(u) if u else "" for u in units]
        for ptxt in paren_matches:
            tokens = parse_order_tokens(ptxt)
            if len(tokens) == 3 and all(t in ('length','width','height','depth') for t in tokens):
                if 'height' in tokens:
                    idx_h = tokens.index('height')
                    unit = units[idx_h] or (units[0] if units.count(units[0])==3 else units[idx_h])
                    return to_cm(nums[idx_h], unit or "cm")

    m = re_label_then_num.search(s)
    if m:
        return to_cm(m.group(1), m.group(2))

    m = re_num_then_paren_h.search(s)
    if m:
        return to_cm(m.group(1), m.group(2))

    m = re_num_suffix_h.search(s)
    if m:
        return to_cm(m.group(1), m.group(2))

    m = re.search(r'(?i)height[^0-9]{0,10}([0-9]+(?:\.[0-9]+)?)\s*([a-z\"\'′″]+)?', s)
    if m:
        return to_cm(m.group(1), m.group(2))

    return None
