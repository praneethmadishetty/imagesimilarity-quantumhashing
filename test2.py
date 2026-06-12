import os
import shutil
import numpy as np
from PIL import Image
import torch
import timm
import torchvision.transforms as transforms

from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

# =========================
# CONFIG
# =========================
IMAGE_FOLDER = r"C:\images2"   # ✅ CHANGE HERE if needed
SIMILARITY_THRESHOLD = 0.85
N_QUBITS = 8
SHOTS = 512

backend = Aer.get_backend('qasm_simulator')

# =========================
# MODEL: RESNET50 (CHANGED)
# =========================
model = timm.create_model('resnet50', pretrained=True)
model.eval()

# Remove classifier layer
model = torch.nn.Sequential(*(list(model.children())[:-1]))

# =========================
# TRANSFORM (UPDATED)
# =========================
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(   # ✅ IMPORTANT
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# =========================
# FEATURE EXTRACTION
# =========================
def extract_features(image_path):
    try:
        img = Image.open(image_path).convert('RGB')
        img = transform(img).unsqueeze(0)

        with torch.no_grad():
            features = model(img)

        return features.flatten().numpy()

    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return np.zeros(2048)  # ✅ updated for ResNet

# =========================
# NORMALIZATION
# =========================
def normalize(features):
    features = features[:N_QUBITS]

    norm = np.linalg.norm(features)
    if norm == 0:
        return np.zeros(N_QUBITS)

    return (features / norm) * np.pi

# =========================
# QUANTUM ENCODING
# =========================
def angle_encode(features):
    qc = QuantumCircuit(len(features))

    for i, theta in enumerate(features):
        qc.ry(theta, i)

    return qc

def quantum_hash(qc):
    n = qc.num_qubits

    for i in range(n - 1):
        qc.cx(i, i + 1)

    return qc

# =========================
# SWAP TEST
# =========================
def swap_test(circ1, circ2):
    n = circ1.num_qubits
    qc = QuantumCircuit(1 + 2*n, 1)

    qc.h(0)

    qc.append(circ1.to_gate(), range(1, n+1))
    qc.append(circ2.to_gate(), range(n+1, 2*n+1))

    for i in range(n):
        qc.cswap(0, 1+i, 1+n+i)

    qc.h(0)
    qc.measure(0, 0)

    tqc = transpile(qc, backend)
    result = backend.run(tqc, shots=SHOTS).result()
    counts = result.get_counts()

    p0 = counts.get('0', 0) / SHOTS
    similarity = 2 * p0 - 1

    return similarity

# =========================
# PIPELINE FOR ONE IMAGE
# =========================
def build_quantum_state(image_path):
    features = extract_features(image_path)
    features = normalize(features)
    qc = angle_encode(features)
    qc = quantum_hash(qc)
    return qc

# =========================
# LOAD IMAGES
# =========================
def load_images(folder):
    images = []

    for file in os.listdir(folder):
        if file.lower().endswith(('.png', '.jpg', '.jpeg')):
            images.append(os.path.join(folder, file))

    return images

# =========================
# GROUPING LOGIC
# =========================
def find_duplicate_groups(image_paths):
    quantum_states = {}

    print("\n🔄 Building quantum states...\n")
    for path in image_paths:
        print(f"Processing: {path}")
        quantum_states[path] = build_quantum_state(path)

    visited = set()
    groups = []

    print("\n🔍 Comparing images...\n")
    for img1 in image_paths:
        if img1 in visited:
            continue

        group = [img1]
        visited.add(img1)

        for img2 in image_paths:
            if img2 in visited:
                continue

            sim = swap_test(quantum_states[img1], quantum_states[img2])

            print(f"Similarity ({os.path.basename(img1)} vs {os.path.basename(img2)}): {sim:.3f}")

            if sim >= SIMILARITY_THRESHOLD:
                group.append(img2)
                visited.add(img2)

        groups.append(group)

    return groups

# =========================
# SAVE GROUPS INTO FOLDERS
# =========================
def save_groups(groups, base_folder):
    print("\n📁 Saving grouped images...\n")

    for i, group in enumerate(groups):
        group_folder = os.path.join(base_folder, f"group_{i+1}")
        os.makedirs(group_folder, exist_ok=True)

        for img_path in group:
            filename = os.path.basename(img_path)
            dest_path = os.path.join(group_folder, filename)

            # Avoid overwrite
            if os.path.exists(dest_path):
                name, ext = os.path.splitext(filename)
                dest_path = os.path.join(group_folder, f"{name}_copy{ext}")

            shutil.copy(img_path, dest_path)

        print(f"✅ Group {i+1} saved in {group_folder}")

# =========================
# MAIN
# =========================
if __name__ == "__main__":
    image_paths = load_images(IMAGE_FOLDER)

    print(f"\n📊 Total Images Found: {len(image_paths)}\n")

    if len(image_paths) == 0:
        print("❌ No images found!")
        exit()

    groups = find_duplicate_groups(image_paths)

    print("\n===== DUPLICATE GROUPS =====\n")
    for i, group in enumerate(groups):
        print(f"Group {i+1}:")
        for img in group:
            print(f"  - {img}")
        print()

    # ✅ SAVE GROUPS
    save_groups(groups, IMAGE_FOLDER)

    print("\n🎉 Done! Groups created successfully.\n")