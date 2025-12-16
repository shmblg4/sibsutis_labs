import numpy as np
import matplotlib.pyplot as plt

theta_deg_tx_range = (-30, 30)
theta_deg_rx_range = (-60, 60)
d = 0.5
N_ant_rx = 4
N_ant_tx = 8
N_beams = 20

modulation = 'QPSK'
N_bits = int(1e4)

pathloss = -40
g_0 = 10 ** (-40 * 0.1)

def generate_angles(tdtr: tuple, tdrr: tuple):
    theta_deg_tx = np.random.randint(tdtr[0], tdtr[1], 1)
    theta_deg_rx = np.random.randint(tdrr[0], tdrr[1], 1)
    return theta_deg_tx, theta_deg_rx

steering_vector_tx = []
steering_vector_rx = []
theta_deg_tx, theta_deg_rx = generate_angles(theta_deg_tx_range, theta_deg_rx_range)

for idx in range(N_ant_tx):
    theta_tx = np.radians(theta_deg_tx)
    steering_vector_tx.append(np.exp(-1j * 2 * np.pi * d * idx * np.sin(theta_tx)))

for idx in range(N_ant_rx):
    theta_rx = np.radians(theta_deg_rx)
    steering_vector_rx.append(np.exp(-1j * 2 * np.pi * d * idx * np.sin(theta_rx)))

H = np.zeros((8, 8), dtype=np.complex128)
for idx in range(1, N_beams + 1):
    calc_H = g_0 * (np.array(steering_vector_rx) @ np.array(steering_vector_tx).conj().T)
    H += calc_H

def gen_bits(modulation: str, N_bits: int):
    if modulation == 'BPSK':
        return np.random.randint(0, 2, N_bits)
    else:
        return np.random.randint(0, 2, N_bits)
    
bits = gen_bits(modulation, N_bits)
bits = bits * 2 - 1

symbols = np.array([], dtype=np.complex128)
idx = 0
if modulation == 'QPSK':
    while idx < len(bits):
        symbol = np.complex128(bits[idx], bits[idx + 1])
        symbols = np.append(symbols, (symbol))
        idx += 2

u_l = 1 / np.sqrt(N_ant_rx) * steering_vector_rx
v_l = 1 / np.sqrt(N_ant_tx) * steering_vector_tx

