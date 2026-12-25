"""Fetches the two faces the covers share with www.voidmain443.com into tools/fonts/.

Both are under the SIL Open Font License 1.1. The version and the checksum of each file are
pinned, so another machine draws the same outlines. Run once before covers.py:

    python fonts.py
"""

import hashlib
import os
import sys
import urllib.request

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
FACES = {
    "PretendardVariable.ttf": (
        "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/packages/pretendard/dist/public/variable/"
        "PretendardVariable.ttf",
        "3090ccde0442bb347aa7685d9ba8b17436a60682df6e8f92a9a670de14056e22"),
    "JetBrainsMono-VF.ttf": (
        "https://cdn.jsdelivr.net/gh/JetBrains/JetBrainsMono@v2.304/fonts/variable/JetBrainsMono%5Bwght%5D.ttf",
        "662a196d58f1183bf2d77428b6d5283fe3f45161ab021bea4036bc98e5cac016"),
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    os.makedirs(DIR, exist_ok=True)
    for name, (url, want) in FACES.items():
        path = os.path.join(DIR, name)
        if os.path.exists(path):
            with open(path, "rb") as f:
                if digest(f.read()) == want:
                    print(f"ok       {name}")
                    continue
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        if digest(data) != want:
            sys.exit(f"{name}: the download does not match the pinned checksum; not written")
        with open(path, "wb") as f:
            f.write(data)
        print(f"fetched  {name}  {len(data) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
