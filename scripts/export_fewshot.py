"""Write one archived all-class few-shot split as relative [path, ID, name] rows."""
import argparse
import hashlib
import json
import sys
from verify import SPLITS, SEEDS, SHOTS, table


def main():
    sources = {r["task"]: r for r in table(SPLITS / "index.csv") if r["role"] == "source"}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=sorted(sources))
    parser.add_argument("--shots", required=True, choices=SHOTS)
    parser.add_argument("--seed", required=True, choices=SEEDS)
    args = parser.parse_args()
    spec = sources[args.task]
    manifest = SPLITS / spec["split_file"]
    raw = manifest.read_bytes()
    if hashlib.sha256(raw).hexdigest() != spec["sha256"]:
        raise ValueError("The split was changed. Restore its original order before expanding indices.")
    data = json.loads(raw)
    plans = json.loads((manifest.parent / "fewshot.json").read_text())
    for partition, indices in plans[args.shots][args.seed].items():
        data[partition] = [data[partition][i] for i in indices]
    json.dump(data, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
