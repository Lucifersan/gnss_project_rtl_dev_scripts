# https://github.com/seds-umd/gps-model/blob/main/gps/gps_sim.py
# https://github.com/seds-umd/gps-model/blob/main/gps/prn_gen.py
# he gave me permission so its ok
# tho now I wonder what I toiled away in prn_generation.py for lol

import numpy as np

import prn_generation as prn_gen

def sample(sv, sample_rate, length, offset_phase = 0, offset_samples = 0):
    """Discrete sample a PRN for a satellite"""

    chiping_rate = 1.023e6  # From GPS Spec
    prn = np.array(prn_gen.generate_ca_codes_array(sv))
    samples = np.zeros(length, dtype=np.complex64)

    t = (np.arange(length) + offset_samples)
    i = (np.floor(t * (chiping_rate / sample_rate) + 0.5) + offset_phase) % 1023
    i = i.astype(int)
    p = prn[i]

    samples = p + 0j

    return samples.astype(np.complex64)


def generate_gps(
    f_s: int,
    n: int,
    sv: int,
    doppler: float = 0,
    doppler2: float = 0,
    code_phase: int = 0,
    sample_phase: int = 0,
    signal_power: float = None,
) -> np.ndarray:
    """Generate a modulated baseband GPS signal. Only includes L1 C/A, not P(Y). Navigation data is just random bits.

    Args:
        f_s (int): Sampling frequency, must be greater than 2*1.023 MHz
        n (int): Number of samples to generate
        sv (int): Satellite index, between 1 and 32 inclusive
        doppler (float): Frequency shift of signal
        doppler2 (float): Derivative of frequency shift
        code_phase (int): Offset of PRN code
        signal_power (float): Power of input signal in dBm. If not given, no noise is generated. Real world minimum is -128.5 dBm.
    """

    n = int(n)

    # Generate C/A code apply to data
    block = int(f_s / 50)
    assert f_s % 50 == 0, "Sample rate must be divisible by 50"

    code = sample(sv, f_s, block, code_phase, sample_phase)
    num_bits = int(np.ceil(n / block))
    print(num_bits, n * 50 / f_s)
    # https://github.com/hirokawa/cssrlib-data/blob/8259fea7bc28fab064911de844741bb54fe5ceb1/data/doy2025-233/233h_gpscnav.txt
    test_nav_hex = "8b5e178b41f26979b48b034700342001ff81ff20024f60094c3c4b890000000000000776b908b5e178b41f26979b48b034700342001ff81ff20024f60094c3c4b890000000000000776b908b5ca78b492985f27e6d008aaadffd3512ec4800ba3e9037069816b6ffaa30c5bbba08460678b5cb78b526d1aae40d38a08f71effc5afa8dffec00d3fff98402f0f200393fffb380ddc2c38b5ca78b512985f27e6d008aaadffd3512ec4800ba3e9037069816b6ffaa30c5bbba0434dff0" # 300 hex chars
    test_nav_bytes = np.frombuffer(bytes.fromhex(test_nav_hex), dtype=np.uint8)
    test_nav_bits = np.unpackbits(test_nav_bytes)[:-4]
    # replace with real data
    bits = np.resize(test_nav_bits, num_bits)
    bits = [-1 if bit == 0 else 1 for bit in bits]

    samples = np.zeros(n, dtype=np.complex64)

    for i in range(num_bits):
        if n < (i + 1) * block:
            samples[i * block : n] = code[: n - i * block] * bits[i]
        else:
            samples[i * block : (i + 1) * block] = code * bits[i]

    # Add doppler offset
    t = np.arange(n) / f_s
    samples = samples * np.exp(2j * np.pi * (doppler + t * doppler2) * t)

    # Add noise
    if signal_power is not None:
        # Samples start at unity power

        # Create noise at unity power
        noise = np.random.uniform(-1, 1, n) + 1j * np.random.uniform(-1, 1, n)
        # Power is 2/3 = var(Re) + var(Im)
        noise /= np.sqrt(2/3)

        # Set noise level to correct ratio
        noise_power_dbm = -174 + 10 * np.log10(f_s)
        snr = signal_power - noise_power_dbm
        snr_ratio = 10 ** (snr / 10)
        noise /= np.sqrt(snr_ratio)

        # Add noise to samples
        samples = samples + noise

        # Normalize back to unity power
        samples = samples / np.sqrt(np.var(samples))

    return samples.astype(np.complex64)

def main():
    print(generate_gps(1024 * 1000, 64, 1, doppler=1.0))

if __name__ == "__main__":
    main()