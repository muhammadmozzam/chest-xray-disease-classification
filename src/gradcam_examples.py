"""Save Grad-CAM heatmaps for a few correctly flagged test images per finding."""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from PIL import Image

from data import FINDINGS
from model import GradCAM, build, eval_transform


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="data/splits.csv")
    ap.add_argument("--results", default="results")
    ap.add_argument("--findings", default="Cardiomegaly,Effusion,Pneumothorax,Mass")
    ap.add_argument("--per_finding", type=int, default=3)
    a = ap.parse_args()

    df = pd.read_csv(a.splits)
    col = "cache" if "cache" in df else "path"
    pred = pd.read_csv(os.path.join(a.results, "test_predictions.csv"))
    te = df[df.split == "test"].merge(pred, on="image", suffixes=("", "_p"))
    model = build(len(FINDINGS), pretrained=False)
    model.load_state_dict(torch.load(os.path.join(a.results, "densenet121_nih14.pt"), map_location="cpu"))
    model.eval()
    cam = GradCAM(model)
    tf = eval_transform()
    out = os.path.join(a.results, "gradcam")
    os.makedirs(out, exist_ok=True)

    for f in a.findings.split(","):
        k = FINDINGS.index(f)
        rows = te[te[f] == 1].sort_values(f + "_p", ascending=False).head(a.per_finding)
        for _, r in rows.iterrows():
            img = Image.open(r[col]).convert("L")
            heat = cam(tf(img).unsqueeze(0), k)
            fig, ax = plt.subplots(1, 2, figsize=(6, 3))
            ax[0].imshow(img.resize((224, 224)), cmap="gray"); ax[0].set_title("X-ray")
            ax[1].imshow(img.resize((224, 224)), cmap="gray")
            ax[1].imshow(np.array(Image.fromarray(np.uint8(heat * 255)).resize((224, 224))) / 255,
                         cmap="jet", alpha=0.4)
            ax[1].set_title(f"{f}: p={r[f + '_p']:.2f}")
            for x in ax:
                x.axis("off")
            fig.tight_layout()
            fig.savefig(os.path.join(out, f"{f}_{r['image'].replace('.png', '')}.png"), dpi=120)
            plt.close(fig)
    print("saved to", out)


if __name__ == "__main__":
    main()
