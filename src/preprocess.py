"""Resize every X-ray once to 256x256 JPEG so training is not slowed down by
decoding 1024x1024 PNGs. Adds a `cache` column to the split CSV."""
import argparse
import os
from multiprocessing import Pool

import pandas as pd
from PIL import Image


def job(args):
    src, dst, size = args
    if not os.path.exists(dst):
        Image.open(src).convert("L").resize((size, size), Image.BILINEAR).save(dst, quality=95)
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="data/splits.csv")
    ap.add_argument("--out", default="data/cache")
    ap.add_argument("--size", type=int, default=256)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    df = pd.read_csv(a.splits)
    os.makedirs(a.out, exist_ok=True)
    df["cache"] = [os.path.join(a.out, os.path.splitext(i)[0] + ".jpg") for i in df.image]
    tasks = list(zip(df.path, df.cache, [a.size] * len(df)))
    with Pool(a.workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(job, tasks, chunksize=64)):
            if i % 10000 == 0:
                print(f"{i}/{len(tasks)}", flush=True)
    df.to_csv(a.splits, index=False)
    print("done", len(df))


if __name__ == "__main__":
    main()
