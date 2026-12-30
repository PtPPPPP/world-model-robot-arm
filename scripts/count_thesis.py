"""Conservative source-based counts for this thesis, not a school certification."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "thesis"
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
BLOCK = re.compile(
    r"\\begin\{(figure\*?|table\*?|algorithm|equation\*?|align\*?|lstlisting|"
    r"verbatim|longtable|tikzpicture)\}.*?\\end\{\1\}", re.S
)


def prose(source):
    source = re.sub(r"(?<!\\)%[^\n]*", "", source)
    source = BLOCK.sub("", source)
    source = re.sub(r"(?m)^\s*\\(?:chapter|(?:sub)*section|paragraph|label|"
                    r"addcontentsline|caption)\*?\{.*$", "", source)
    return re.sub(r"(?<!\\)\$.*?(?<!\\)\$|\\\[.*?\\\]|\\\(.*?\\\)", "", source, flags=re.S)


def main():
    total = 0
    for path in sorted((ROOT / "chapters").glob("0[1-5]-*.tex")):
        count = len(HAN.findall(prose(path.read_text())))
        print(path.name, count)
        total += count
    print("Chapters 1-5 (Han only):", total)
    cn, en = (ROOT / "chapters/00-abstract.tex").read_text().split(r"\clearpage")
    cn, en = (prose(part.split(r"\vspace")[0]) for part in (cn, en))
    en = en.replace(r"\tdmpc{}", "TD-MPC2").replace(r"\mwv{}", "Meta-World v3")
    print("Chinese abstract (Han only):", len(HAN.findall(cn)))
    print("English abstract (whitespace tokens):", len(en.split()))
    bbl = (ROOT / "main.bbl").read_text()
    keys = re.findall(r"\\bibitem\[.*?\]\{([^}]+)\}", bbl, re.S)
    cited = re.findall(r"\\citation\{([^}]+)\}", (ROOT / "main.aux").read_text())
    order = list(dict.fromkeys(k for group in cited for k in group.split(",")))
    if not keys or keys != order:
        raise ValueError("Bibliography differs from first citation order")
    print("References in citation order:", len(keys))


if __name__ == "__main__":
    main()
