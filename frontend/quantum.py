import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer

backend = Aer.get_backend('qasm_simulator')

def angle_encode(features, n_qubits=8):
    """
    Encode first n_qubits features into quantum state via Ry rotations.
    """
    features = features[:n_qubits]
    qc = QuantumCircuit(n_qubits)
    for i, theta in enumerate(features):
        qc.ry(theta, i)
    return qc

def hashing_circuit(qc):
    """
    Apply simple entangling parameterized circuit as quantum hash.
    """
    n = qc.num_qubits
    for i in range(n-1):
        qc.cx(i, i+1)
    return qc

def swap_test(circ1, circ2):
    """
    Perform swap test between two quantum states.
    """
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
    job = backend.run(tqc, shots=1024)
    result = job.result()
    counts = result.get_counts()

    p0 = counts.get('0', 0) / 1024
    similarity = 2 * p0 - 1

    return similarity
