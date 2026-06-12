import numpy as np
from math import cos, sin

print("\n================ STEP 1: CLASSICAL FEATURE VECTOR =================\n")

# Sample feature vector (pretend this came from ResNet)
features_A = np.array([0.83, 0.12, -0.44, 0.67])
features_B = np.array([0.80, 0.10, -0.40, 0.60])

print("Feature Vector A:", features_A)
print("Feature Vector B:", features_B)

# ------------------------------------------------------------

print("\n================ STEP 2: ANGLE ENCODING =================\n")
print("Angle encoding formula:")
print("|ψ⟩ = cos(θ/2)|0⟩ + sin(θ/2)|1⟩\n")

def angle_encode(features):
    amplitudes = []
    for i, theta in enumerate(features):
        alpha = cos(theta / 2)
        beta = sin(theta / 2)
        amplitudes.append((alpha, beta))
        print(f"Qubit {i}: θ = {theta:.3f}")
        print(f"   |ψ⟩ = {alpha:.3f}|0⟩ + {beta:.3f}|1⟩\n")
    return amplitudes

amps_A = angle_encode(features_A)
amps_B = angle_encode(features_B)

# ------------------------------------------------------------

print("\n================ STEP 3: QUANTUM STATE (BEFORE HASHING) =================\n")
print("Quantum state = tensor product of individual qubits\n")

def state_vector(amplitudes):
    state = np.array([1.0])
    for alpha, beta in amplitudes:
        state = np.kron(state, np.array([alpha, beta]))
    return state

state_A = state_vector(amps_A)
state_B = state_vector(amps_B)

print("State Vector A:\n", state_A)
print("\nState Vector B:\n", state_B)

# ------------------------------------------------------------

print("\n================ STEP 4: QUANTUM HASH (ENTANGLEMENT EFFECT) =================\n")
print("Entanglement mixes amplitudes → acts as quantum hash\n")

def quantum_hash(state):
    # simple mixing to simulate entanglement
    hashed = state.copy()
    for i in range(len(hashed) - 1):
        hashed[i] = (state[i] + state[i+1]) / 2
    return hashed

hash_A = quantum_hash(state_A)
hash_B = quantum_hash(state_B)

print("Quantum Hash A:\n", hash_A)
print("\nQuantum Hash B:\n", hash_B)

# ------------------------------------------------------------

print("\n================ STEP 5: SWAP TEST (SIMILARITY) =================\n")
print("Swap test math:")
print("Similarity = |⟨ψA | ψB⟩|²\n")

def swap_test_similarity(h1, h2):
    inner_product = np.dot(h1, h2)
    similarity = inner_product ** 2
    print("⟨ψA | ψB⟩ =", inner_product)
    print("|⟨ψA | ψB⟩|² =", similarity)
    return similarity

similarity_score = swap_test_similarity(hash_A, hash_B)

# ------------------------------------------------------------

print("\n================ FINAL OUTPUT =================\n")
print("Final Similarity Score:", similarity_score)

if similarity_score > 0.8:
    print("Result: HIGH similarity")
elif similarity_score > 0.5:
    print("Result: MEDIUM similarity")
else:
    print("Result: LOW similarity")
