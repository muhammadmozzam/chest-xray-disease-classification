# Retraining on Kaggle

Input: NIH Chest X-rays (`nih-chest-xrays/data`). Accelerator: GPU T4 x2. Internet: on.

```
!git clone -q https://github.com/muhammadmozzam/chest-xray-disease-classification /kaggle/working/cxr
%cd /kaggle/working/cxr/src
!python data.py --nih /kaggle/input --out /kaggle/working/data/splits.csv
!python preprocess.py --splits /kaggle/working/data/splits.csv --out /kaggle/working/data/cache --workers 4
!python train.py --splits /kaggle/working/data/splits.csv --epochs 5 --out /kaggle/working/results
!python gradcam_examples.py --splits /kaggle/working/data/splits.csv --results /kaggle/working/results
!rm -rf /kaggle/working/data/cache
```
