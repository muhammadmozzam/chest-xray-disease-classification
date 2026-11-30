# Chest X-ray Disease Classification

A web system that flags lung and chest findings on X-ray images and shows where the model looked (Grad-CAM): a PyTorch model, a Flask API and a React app.

> Research prototype for learning. Not a medical device and not for diagnosis.

## Project history

- **March–July 2025:** built offline. Trained a small CNN in Keras on a mix of NIH ChestX-ray14, a tuberculosis set and COVIDx (6 classes), and built the Flask server with Grad-CAM and the React app. That code is kept unchanged in [`original/`](original).
- **November 2026:** re-checked the 2025 model and retrained it properly (below).

## Why it was retrained

The 2025 notebook's own test run shows the model did not work: test AUC 0.43, below the 0.50 of random guessing, with near-zero precision for most classes. Two design problems made even a better score untrustworthy:

1. NIH images were split at random, not by patient, so the same patient could appear in training and testing.
2. Every COVID-19 image came from one dataset and every TB image from another, so a model can learn which dataset an image came from instead of the disease.

The new version fixes both: one dataset, the official patient-level split.

## Method (November 2026)

| | |
|---|---|
| Data | [NIH ChestX-ray14](https://www.kaggle.com/datasets/nih-chest-xrays/data): 112,120 frontal X-rays, 30,805 patients, 14 findings (multi-label) |
| Split | Official NIH `test_list.txt` for testing; 10% of the remaining *patients* for checkpoint choice; no patient appears in two splits |
| Model | DenseNet121 (ImageNet weights), 224×224, 14 sigmoid outputs, AdamW, one-cycle schedule, mixed precision, 5 epochs |
| Metric | AUC per finding and the mean, on the official test patients |

## Results (Kaggle run, 27 Nov 2026)

Test set: the official NIH test list, 25,596 images from 2,797 patients that the model never saw.
Training: 77,860 images (25,208 patients); validation: 8,664 images (2,800 patients).
Best validation mean AUC was 0.841 (epoch 4 of 5).

| Finding | Test AUC | | Finding | Test AUC |
|---|---|---|---|---|
| Emphysema | 0.896 | | Hernia | 0.830 |
| Cardiomegaly | 0.889 | | Effusion | 0.828 |
| Pneumothorax | 0.862 | | Fibrosis | 0.822 |
| Edema | 0.848 | | Mass | 0.818 |
| Pleural thickening | 0.775 | | Nodule | 0.753 |
| Atelectasis | 0.768 | | Consolidation | 0.750 |
| Pneumonia | 0.713 | | Infiltration | 0.697 |
| **Mean (14 findings)** | **0.803** | | | |

- The mean test AUC went from **0.43** (2025 model, below chance) to **0.80**.
- This is in the range published DenseNet121 baselines report on the same official split (roughly 0.80–0.84), after only 5 epochs at 224×224.
- Large, visible findings (emphysema, cardiomegaly, pneumothorax) are detected best; diffuse ones (infiltration, pneumonia) worst, which matches what earlier papers report and the known label noise for those findings.
- Grad-CAM heatmaps for example test images are saved by `src/gradcam_examples.py` to `results/gradcam/`.

## Run it

**Retraining** (Kaggle steps in [`run_kaggle.md`](run_kaggle.md)):

```bash
pip install -r requirements.txt
cd src
python data.py --nih /path/to/nih --out ../data/splits.csv
python preprocess.py --splits ../data/splits.csv --out ../data/cache
python train.py --splits ../data/splits.csv --out ../results
python gradcam_examples.py --splits ../data/splits.csv --results ../results
```

**Web app**

```bash
# API: put densenet121_nih14.pt in server/
cd server && python app.py          # http://127.0.0.1:5000

# React app
cd frontend && yarn && yarn dev     # http://localhost:5173
```

## Report and article
- **Technical report:** *From below chance to a sound baseline: two common pitfalls in a chest X-ray classification pipeline and a patient-level DenseNet-121 evaluation on ChestX-ray14.* M. Mozzam, 2026. Zenodo. _DOI will be added here when posted._
- **Article:** *My chest X-ray model scored below a coin flip. Here is what I got wrong, and how I fixed it.* Medium. _Link will be added here._
- Per-finding test AUC: [`results/test_auc.csv`](results/test_auc.csv)

## Updates

This is a 2025 project that I am now updating. The original code stays in `original/`, unchanged, so the history is visible.

| Date | What changed |
|---|---|
| Mar–Jul 2025 | Original version: Keras CNN on mixed datasets (6 classes), Flask server with Grad-CAM, React app. |
| Nov 2026 | Re-checked the 2025 model: test AUC 0.43, below chance. Found two design flaws (random image split instead of patient split; each disease from a different source dataset). |
| Nov 2026 | Rebuilt the training pipeline in PyTorch: NIH ChestX-ray14 only, official patient-level split, DenseNet121, per-finding AUC. |
| Nov 2026 | New Flask server for the retrained model, same `/predict` JSON as the 2025 server, so the React app works unchanged. Grad-CAM moved to a hook that works with DenseNet's in-place ReLU. |
| 27 Nov 2026 | Full training run on Kaggle: mean test AUC 0.803 (table above). Updated the app's About page to describe the new model honestly. |
| 30 Nov 2026 | Added the results table, a citation file, and the report and article (above). |
| Next | Publish the trained weights, add Grad-CAM example figures here, and test on a second hospital's X-rays (e.g. CheXpert or PadChest) to see how well it transfers. |

## Repository layout

```
src/        data split, preprocessing, model, training, Grad-CAM examples (2026)
server/     Flask API for the retrained model (2026)
frontend/   React + Vite app (2025)
original/   the 2025 Keras notebook and Flask server, unchanged
```

## Limitations

- NIH labels were mined from radiology reports and are known to be noisy.
- One hospital system (NIH Clinical Center); performance on other hospitals is untested.
- The tuberculosis and COVID-19 classes of the 2025 app are not part of the retrained model.

## References

- Wang, X. et al. (2017). ChestX-ray8: Hospital-scale chest X-ray database and benchmarks. *CVPR*.
- Rajpurkar, P. et al. (2017). CheXNet: Radiologist-level pneumonia detection on chest X-rays with deep learning. arXiv:1711.05225.
- Huang, G. et al. (2017). Densely connected convolutional networks. *CVPR*.

## Author

Muhammad Mozzam · [GitHub](https://github.com/muhammadmozzam) · Licence: MIT
