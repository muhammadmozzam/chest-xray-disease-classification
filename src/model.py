"""DenseNet121 for 14 chest X-ray findings (multi-label), shared by training,
evaluation and the web server."""
import torch
import torch.nn as nn
from torchvision import models, transforms

MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


def build(num_classes=14, pretrained=True):
    weights = models.DenseNet121_Weights.IMAGENET1K_V1 if pretrained else None
    m = models.densenet121(weights=weights)
    m.classifier = nn.Linear(m.classifier.in_features, num_classes)
    return m


def eval_transform(size=224):
    return transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.Resize((size, size)),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])


def train_transform(size=224):
    return transforms.Compose([
        transforms.Grayscale(num_output_channels=3),
        transforms.RandomResizedCrop(size, scale=(0.8, 1.0), ratio=(0.9, 1.1)),
        transforms.RandomRotation(7),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])


class GradCAM:
    """Grad-CAM on the last DenseNet feature map (features.norm5)."""

    def __init__(self, model):
        self.model, self.acts, self.grads = model, None, None
        model.features.norm5.register_forward_hook(self._hook)

    def _hook(self, module, inputs, output):
        self.acts = output
        if output.requires_grad:
            output.register_hook(lambda g: setattr(self, "grads", g))
        # DenseNet applies an in-place ReLU next; hand it a copy so the saved map stays intact
        return output.clone()

    def __call__(self, x, class_index):
        self.model.zero_grad()
        out = self.model(x)
        out[0, class_index].backward()
        w = self.grads.mean(dim=(2, 3), keepdim=True)
        cam = torch.relu((w * self.acts).sum(1))[0]
        cam = cam / (cam.max() + 1e-8)
        return cam.detach().cpu().numpy()
