"""Run the eight project notebooks on small synthetic networks."""

import json
import os
from pathlib import Path


def main():
    os.chdir(Path(__file__).resolve().parent)
    os.environ.update(MFIP_QUICK="1", MFIP_RUN="demo")
    for step in range(1, 9):
        path, = Path(".").glob(f"{step:02}_*.ipynb")
        print(path, flush=True)
        namespace = {"__name__": "__main__"}
        for cell in json.loads(path.read_text())["cells"]:
            if cell["cell_type"] == "code":
                exec(compile("".join(cell["source"]), str(path), "exec"), namespace)
    print("Summary saved to demo/Results/summary.csv")


if __name__ == "__main__":
    main()
