import torch
from torchvision import models, transforms
from PIL import Image
import numpy as np

# Load pretrained ResNet50
model = models.resnet50(pretrained=True)
model.eval()

# Remove final classification layer
feature_extractor = torch.nn.Sequential(*list(model.children())[:-1])

# Preprocessing pipeline
preprocess = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor(),
    transforms.Normalize(   mean=[0.485, 0.456, 0.406],
                            std=[0.229, 0.224, 0.225])
])

def extract_features(image_path):
    img = Image.open(image_path).convert('RGB')
    tensor = preprocess(img).unsqueeze(0)

    with torch.no_grad():
        features = feature_extractor(tensor)

    return features.squeeze().numpy()  # shape (2048,)
