"""Build the NIH ChestX-ray14 split used for retraining.

Uses the dataset's official lists: test_list.txt for testing and
train_val_list.txt for training. Both are split by patient, so no patient
appears in both. A further 10% of training *patients* is held out for
validation (checkpoint choice only).

Writes a CSV with one row per image: path, patient, split and one 0/1 column
per finding.
"""
import argparse
import glob
import os

import numpy as np
import pandas as pd

FINDINGS = ["Atelectasis", "Cardiomegaly", "Effusion", "Infiltration", "Mass", "Nodule",
            "Pneumonia", "Pneumothorax", "Consolidation", "Edema", "Emphysema", "Fibrosis",
            "Pleural_Thickening", "Hernia"]


def find_file(root, name):
    hits = glob.glob(os.path.join(root, "**", name), recursive=True)
    if not hits:
        raise FileNotFoundError(f"{name} not found under {root}")
    return hits[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nih", required=True, help="NIH ChestX-ray14 root folder")
    ap.add_argument("--out", default="data/splits.csv")
    ap.add_argument("--val_frac", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    meta = pd.read_csv(find_file(a.nih, "Data_Entry_2017*.csv"))
    meta = meta.rename(columns={"Image Index": "image", "Patient ID": "patient", "Finding Labels": "labels"})
    paths = {os.path.basename(p): p for p in glob.glob(os.path.join(a.nih, "**", "*.png"), recursive=True)}
    meta["path"] = meta.image.map(paths)
    missing = meta.path.isna().sum()
    if missing:
        print(f"warning: {missing} images listed in the CSV were not found and are dropped")
    meta = meta.dropna(subset=["path"])

    test_ids = set(open(find_file(a.nih, "test_list.txt")).read().split())
    meta["split"] = np.where(meta.image.isin(test_ids), "test", "train")

    rng = np.random.default_rng(a.seed)
    train_patients = np.array(sorted(meta.loc[meta.split == "train", "patient"].unique()))
    val_patients = set(rng.choice(train_patients, int(len(train_patients) * a.val_frac), replace=False))
    meta.loc[(meta.split == "train") & meta.patient.isin(val_patients), "split"] = "val"

    for f in FINDINGS:
        meta[f] = meta.labels.str.split("|").apply(lambda ls: int(f in ls))

    assert not set(meta[meta.split == "test"].patient) & set(meta[meta.split != "test"].patient), \
        "a patient appears in both test and train/val"
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    meta[["image", "path", "patient", "split", *FINDINGS]].to_csv(a.out, index=False)
    print(meta.groupby("split").agg(images=("image", "size"), patients=("patient", "nunique")))
    print(meta.groupby("split")[FINDINGS].mean().T.round(4))


if __name__ == "__main__":
    main()
