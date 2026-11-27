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

## Results

*Training run pending; the table will be filled with the measured test AUCs.*

For reference, published DenseNet121 results on this split report a mean AUC of roughly 0.80–0.84.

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
