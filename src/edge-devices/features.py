import SM24b8vin as sm
import time
import pandas as pd
import numpy as np
import time
from datetime import datetime
card = sm.SM24b8vin()

pressure_samples = []

def get_fundamental_harmonics(pressure, sample_rate):
    fft_data = np.fft.fft(pressure)
    frequencies = np.fft.fftfreq(len(pressure), 1/sample_rate)
    fft_magnitude = np.abs(fft_data)
    fft_magnitude[0] = 0
    peak_index = np.argmax(fft_magnitude)
    fundamental_freq = abs(frequencies[peak_index])
    harmonic_freqs = [i * fundamental_freq for i in range(2, 11) if i * fundamental_freq < sample_rate / 2]
    return fundamental_freq, harmonic_freqs

def getVoltage() -> float:
    return card.get_u_in(1)

def convertVoltageToBar(voltage: float) -> float:
    return (voltage / 10) * 250


while True:
    pressure_samples = []
    start_time = time.time()

    while time.time() - start_time < 30:
        volt = getVoltage()
        print(volt)
        pressure = convertVoltageToBar(volt)
        pressure_samples.append(pressure)
        time.sleep(0.0001)

    pressure_data = np.array(pressure_samples)
    sample_rate = 10000


    fundamental, harmonics = get_fundamental_harmonics(pressure_data, sample_rate)
    rms = np.sqrt(np.mean(pressure_data**2))
    crest = np.max(np.abs(pressure_data)) / rms
    kurtosis = np.mean((pressure_data - np.mean(pressure_data))**4) / (np.var(pressure_data)**2)
    peak_width = np.argmax(pressure_data) - np.argmin(pressure_data)

    fft_vals = np.fft.fft(pressure_data)
    fft_magnitude = np.abs(fft_vals)
    bands = np.array_split(fft_magnitude[:len(fft_magnitude)//2], 5)
    band_energies = [np.sum(band**2) for band in bands]

    ewma = pd.Series(pressure_data).ewm(alpha=0.1).mean().iloc[-1]

    feature_data = {
        'Timestamp': [datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        'Fundamental_Frequency_Hz': [fundamental],
        'RMS': [rms],
        'Crest': [crest],
        'Kurtosis': [kurtosis],
        'Peak_Width': [peak_width],
        'EWMA_Baseline': [ewma]
    }

    for i in range(1, 9):
        feature_data[f'Harmonic_{i}'] = [None]

    for i in range(1, 6):
        feature_data[f'Band_Energy_{i}'] = [None]

    for i, h in enumerate(harmonics, 1):
        feature_data[f'Harmonic_{i}'] = h

    for i, energy in enumerate(band_energies, 1):
        feature_data[f'Band_Energy_{i}'] = energy

    df_features = pd.DataFrame(feature_data)


    first_run = not pd.io.common.file_exists('data.csv')
    df_features.to_csv('data.csv', mode='a', header=first_run, index=False)

    print(f"Logged at {feature_data['Timestamp'][0]}")
