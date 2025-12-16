from math import sqrt
import numpy as np
import matplotlib.pyplot as plt
import scipy.io as scio
import os
import sys

def awgn_channel(x: np.ndarray, snr_db, enable: bool = True):
    if not enable:
        return x
    snr_linear = 10 ** (snr_db / 10)
    noise_power = 1 / snr_linear
    noise = np.sqrt(noise_power / 2) * (np.random.randn(*x.shape) + 1j * np.random.randn(*x.shape))
    return x + noise

filename = 'H16_1.mat' #matlab matrix

script_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(script_dir, filename)
Hmatr = scio.loadmat(file_path)

H = Hmatr['H16']
H = H[0:4, 0:4, 0, 0]

# Matrix normalization
print(H.shape)

# H_norm = H / np.sqrt(np.sum(np.abs(H)**2))
H_norm = H / np.linalg.norm(H, 'fro')

u, s, v = np.linalg.svd(H_norm)

print(s)

v1 = v[:, 0:3]
print(v1)

plt.figure(0)
plt.title('Singular values of H_norm')
plt.xlabel('Index')
plt.ylabel('Singular value')
plt.stem(s)
rank = np.sum(s > 1e-10)
print(f'The rank of H_norm is {rank}')

# SNR range in dB
snr_db = np.linspace(0, 25, 100)
snr_linear = 10 ** (snr_db / 10)

C_siso = np.log2(1 + snr_linear)

# MIMO 4x4 capacity
singular_values_squared = s ** 2
singular_values_normalized = singular_values_squared / np.sum(singular_values_squared)

C_mimo = np.zeros_like(snr_linear)
for i, snr in enumerate(snr_linear):
    C_mimo[i] = np.sum(np.log2(1 + singular_values_normalized * snr))

sigma_max_squared = np.max(singular_values_squared)

C_beamforming = np.log2(1 + sigma_max_squared * snr_linear)

plt.figure(figsize=(10, 6))
plt.plot(snr_db, C_siso, label='SISO', color='blue')
plt.plot(snr_db, C_mimo, label='MIMO 4x4', color='red')
plt.plot(snr_db, C_beamforming, label='Beamforming', color='green')
plt.title('Capacity vs SNR')
plt.xlabel('SNR (dB)')
plt.ylabel('Capacity (Bits/s/Hz)')
plt.legend()
plt.grid()

qam16_symbols = np.array([-3-3j, -3+3j, -3-1j, -3+1j, -1-3j, -1+3j, -1-1j, -1+1j, 1-3j, 1+3j, 1-1j, 1+1j, 3-3j, 3+3j, 3-1j, 3+1j])

max_symb_to_tx, min_singular = 0, 0.005
for i in range(len(s)):
    if s[i] > min_singular:
        max_symb_to_tx += 1;
print(f"max_symb_to_tx = {max_symb_to_tx}")

rx_symb = qam16_symbols[0:max_symb_to_tx]
result = []

for i in range(len(v1)):
    res = rx_symb * v1[i]
    result.append(res)

result = np.array(result)
print(result[:, 0:1].shape)
result = result[:, 0:1] * H

result = result * (np.conjugate(u)).T
print(result)
print("breakpoint")

if '--draw' in sys.argv:
    plt.show()
