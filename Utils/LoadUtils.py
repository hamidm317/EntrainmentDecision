import re
from pathlib import Path

def str_to_int_list(s: str) -> list[int]:

    return [int(x) for x in re.findall(r"-?\d+", s)]


def get_Sn_numbers(dir_path: str | Path) -> list[int]:
    
    dir_path = Path(dir_path)
    pattern = re.compile(r"^S(\d{1,3})\.set$", re.IGNORECASE)

    ns: list[int] = []
    for p in dir_path.iterdir():
        if p.is_file():
            m = pattern.match(p.name)
            if m:
                ns.append(int(m.group(1)))

    return sorted(ns)