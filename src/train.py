"""Retrain the chest X-ray model: DenseNet121 (ImageNet weights) on NIH
ChestX-ray14 with the official patient-level split.

The checkpoint is chosen on the validation patients only; the official test
patients are used once, at the end. Reports AUC per finding and the mean.
"""
import argparse
import json
import os
import random
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import roc_auc_score
from torch.utils.data import DataLoader, Dataset

from data import FINDINGS
from model import build, eval_transform, train_transform


class XrayDS(Dataset):
    def __init__(self, df, tf, col):
        self.p, self.y, self.tf = df[col].tolist(), df[FINDINGS].values.astype("float32"), tf

    def __len__(self):
        return len(self.p)

    def __getitem__(self, i):
        return self.tf(Image.open(self.p[i])), torch.from_numpy(self.y[i])


@torch.no_grad()
def predict(model, loader, dev):
    model.eval()
    out = []
    for x, _ in loader:
        with torch.autocast("cuda", enabled=dev == "cuda"):
            z = model(x.to(dev, non_blocking=True))
        out.append(torch.sigmoid(z.float()).cpu())
    p = torch.cat(out).numpy()
    return np.nan_to_num(p, nan=0.5)


def aucs(y, p):
    res = {}
    for i, f in enumerate(FINDINGS):
        res[f] = roc_auc_score(y[:, i], p[:, i]) if 0 < y[:, i].sum() < len(y) else float("nan")
    res["mean"] = float(np.nanmean(list(res.values())))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="data/splits.csv")
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--bs", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0, help="debug: use only N training images")
    ap.add_argument("--no_pretrained", action="store_true", help="offline testing only")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()

    random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    os.makedirs(a.out, exist_ok=True)

    df = pd.read_csv(a.splits)
    col = "cache" if "cache" in df else "path"
    tr, va, te = (df[df.split == s] for s in ("train", "val", "test"))
    if a.limit:
        tr = tr.sample(min(a.limit, len(tr)), random_state=a.seed)
    mk = lambda d, train: DataLoader(XrayDS(d, train_transform() if train else eval_transform(), col),
                                     batch_size=a.bs, shuffle=train, num_workers=a.workers,
                                     pin_memory=True, drop_last=train and len(d) > a.bs)
    tl, vl = mk(tr, True), mk(va, False)

    model = build(len(FINDINGS), pretrained=not a.no_pretrained).to(dev)
    if dev == "cuda" and torch.cuda.device_count() > 1:
        model = nn.DataParallel(model)
    crit = nn.BCEWithLogitsLoss()
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=a.epochs * len(tl), pct_start=0.1)
    scaler = torch.amp.GradScaler("cuda", enabled=dev == "cuda")
    base = model.module if isinstance(model, nn.DataParallel) else model

    best, log = -1.0, []
    for ep in range(a.epochs):
        model.train(); t0 = time.time(); tot = 0.0
        for x, y in tl:
            x, y = x.to(dev, non_blocking=True), y.to(dev, non_blocking=True)
            with torch.autocast("cuda", enabled=dev == "cuda"):
                loss = crit(model(x), y)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sched.step()
            tot += loss.item()
        v = aucs(va[FINDINGS].values, predict(model, vl, dev))
        log.append({"epoch": ep, "loss": tot / len(tl), **{f"val_{k}": x for k, x in v.items()}})
        print(f"ep{ep} loss {tot/len(tl):.4f} val mean AUC {v['mean']:.4f} ({time.time()-t0:.0f}s)", flush=True)
        if v["mean"] > best:  # checkpoint chosen on validation patients only
            best = v["mean"]
            torch.save(base.state_dict(), os.path.join(a.out, "densenet121_nih14.pt"))
    pd.DataFrame(log).to_csv(os.path.join(a.out, "train_log.csv"), index=False)

    base.load_state_dict(torch.load(os.path.join(a.out, "densenet121_nih14.pt"), map_location=dev))
    p = predict(model, mk(te, False), dev)
    t = aucs(te[FINDINGS].values, p)
    pd.Series(t, name="test_auc").to_csv(os.path.join(a.out, "test_auc.csv"))
    pd.DataFrame(p, columns=FINDINGS).assign(image=te.image.values).to_csv(
        os.path.join(a.out, "test_predictions.csv"), index=False)
    json.dump(FINDINGS, open(os.path.join(a.out, "classes.json"), "w"))
    json.dump(vars(a), open(os.path.join(a.out, "args.json"), "w"), indent=2)
    print("\nTest AUC (official NIH test patients):")
    print(pd.Series(t).round(4).to_string())


if __name__ == "__main__":
    main()
