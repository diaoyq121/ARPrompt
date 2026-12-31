"""Check the ARPrompt banks, original split files and portable few-shot indices."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ROOT / "splits"
RES = ROOT / "resources"
SEEDS = ("42", "1024", "3407")
SHOTS = ("1", "2", "4", "8", "16", "64")


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check_lungcolon(data, folder):
    groups = table(folder / "groups.csv")
    occupied = defaultdict(set)
    ids = defaultdict(set)
    seen = set()
    for row in groups:
        name, i = row["partition"], int(row["index"])
        assert 0 <= i < len(data[name]) and (name, i) not in seen
        seen.add((name, i))
        ids[name].add(row["group_id"])
        for key in ("group_id", "file_sha256", "rgb_sha256"):
            assert row[key]
            occupied[key, row[key]].add(name)
    assert len(seen) == sum(map(len, data.values())) == 25000
    assert {k: len(v) for k, v in ids.items()} == {"train": 622, "val": 250, "test": 374}
    assert all(len(parts) == 1 for parts in occupied.values())
    report = json.loads((folder / "verification.json").read_text())
    assert report["split_sha256"] == hashlib.sha256((folder / "split_LungColon.json").read_bytes()).hexdigest()
    print("LC25000: 1,246 reconstructed groups. No shared group or recorded file/pixel digest across partitions.")


def check_lungcolon_v3():
    folder = RES / "lc25000_v3"
    original = json.loads((RES / "candidate_pools" / "lungcolon.json").read_text())
    bank = json.loads((folder / "lungcolon.json").read_text())
    audit = json.loads((folder / "audit.json").read_text())
    texts = bank["attributes_by_class"]
    pool = bank["sorted_candidates"]
    assert bank["classes"] == original["classes"] == list(texts)
    assert len(original["sorted_candidates"]) == 189
    assert len(pool) == 239 and pool == sorted({t for group in texts.values() for t in group})
    assert {c: len(group) for c, group in texts.items()} == audit["class_counts"]
    assert not set(texts["colon adenocarcinoma"]).intersection(texts["colon benign tissue"])
    assert all("crypt" not in t.lower() for t in texts["lung benign tissue"])
    changes = {}
    expected_rows = []
    for label, cls in enumerate(bank["classes"]):
        old = original["attributes_by_class"][cls]
        assert len(old) == len(texts[cls])
        changes[cls] = []
        for pos, text in enumerate(texts[cls], 1):
            changed = old[pos - 1] != text
            if changed:
                changes[cls].append(pos)
            expected_rows.append((label, cls, pos, text, int(changed)))
    assert changes == audit["changed_positions_one_based"]
    assert changes["lung benign tissue"] == [1, 21, 36]
    rows = table(folder / "class_pool.csv")
    assert len(rows) == len(expected_rows) == len(pool)
    assert {int(row["attribute_id"]) for row in rows} == set(range(len(pool)))
    for row, expected in zip(rows, expected_rows):
        assert row["task"] == "lungcolon" and pool[int(row["attribute_id"])] == row["attribute"]
        assert (int(row["class_id"]), row["class_name"], int(row["source_position"]),
                row["attribute"], int(row["changed"])) == expected
    tokens = json.loads((folder / "token_ids.json").read_text())
    sequences = tokens["attribute_ids_in_pool_order"]
    assert len(sequences) == len(set(map(tuple, sequences))) == len(pool)
    assert all(0 < len(seq) <= tokens["length"] for seq in sequences)
    print("Verified LC25000 v3 with 239 distinct candidates and token sequences.")


def check_fewshot(task, data, folder, labels):
    plans = json.loads((folder / "fewshot.json").read_text())
    assert set(plans) == set(SHOTS)
    for shot, seeds in plans.items():
        assert set(seeds) == set(SEEDS)
        for seed, selection in seeds.items():
            assert set(selection) == {"train", "val"}
            for name, ids in selection.items():
                assert len(set(ids)) == len(ids)
                assert all(type(i) is int and 0 <= i < len(data[name]) for i in ids)
                observed = Counter(data[name][i][1] for i in ids)
                expected = int(shot) if name == "train" else (16 if task == "btmri" else min(int(shot), 4))
                assert observed == dict.fromkeys(labels, expected), (task, shot, seed, name, observed)


def main(data_root):
    if not __debug__:
        raise RuntimeError("Run without -O to enable validation.")
    subprocess.run([sys.executable, "-B", str(RES / "verify.py")], check=True)
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    check_lungcolon_v3()
    catalog = {r["task"]: r for r in table(SPLITS / "index.csv")}
    labels = defaultdict(dict)
    for row in table(RES / "classes.csv"):
        labels[row["task"]][int(row["class_id"])] = row["class_name"]
    assert set(catalog) == set(labels) | {"odir", "bdneuro"}
    transfer = table(SPLITS / "transfer.csv")
    for r in transfer:
        assert r["source_task"] in labels and r["target_task"] in {"odir", "bdneuro"}
        assert labels[r["source_task"]][int(r["class_id"])] == r["source_class"]
        labels[r["target_task"]][int(r["class_id"])] = r["source_class"]
    counts = {(r["task"], int(r["class_id"])): r for r in table(SPLITS / "class_counts.csv")}
    total = 0
    for task, spec in catalog.items():
        path = SPLITS / spec["split_file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == spec["sha256"], task
        data = json.loads(path.read_text())
        assert set(data) == {"train", "val", "test"}
        assert len(labels[task]) == int(spec["classes"])
        seen = set()
        directories = defaultdict(set)
        for name, rows in data.items():
            assert len(rows) == int(spec[name])
            for filename, label, cls in rows:
                p = PurePosixPath(filename)
                assert not p.is_absolute() and ".." not in p.parts and "\\" not in filename
                assert filename not in seen and labels[task][label] == cls, (task, filename)
                seen.add(filename)
                if data_root:
                    directories[p.parent].add(p.name)
            observed = Counter(r[1] for r in rows)
            for label, cls in labels[task].items():
                r = counts[task, label]
                assert cls == r["class_name"] and observed[label] == int(r[name])
            for r in transfer:
                if task == r["target_task"]:
                    assert int(r[name]) == observed[int(r["class_id"])]
        if data_root:
            for parent, files in directories.items():
                directory = data_root / spec["image_root"] / parent
                missing = files.difference(os.listdir(directory))
                assert not missing, (task, parent, len(missing))
        if spec["role"] == "source":
            check_fewshot(task, data, path.parent, labels[task])
        if task == "lungcolon":
            check_lungcolon(data, path.parent)
        total += len(seen)
    for row in table(RES / "runs.csv"):
        assert row["split_sha256"] == catalog[row["task"]]["sha256"], row["task"]
    print(f"Verified {len(catalog)} split files with {total:,} entries and 180 few-shot selections.")
    if data_root:
        print("All filenames found in the supplied data directory.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, help="Also check local filenames using the image_root column of splits/index.csv.")
    main(parser.parse_args().data_root)
