import re


_punct_re = re.compile(r"[^\w\s]+", flags=re.UNICODE)
_space_re = re.compile(r"\s+", flags=re.UNICODE)


def normalize_dish_name(name: str) -> str:
    value = name.strip().lower()
    value = _punct_re.sub(" ", value)
    value = _space_re.sub(" ", value)
    return value.strip()
