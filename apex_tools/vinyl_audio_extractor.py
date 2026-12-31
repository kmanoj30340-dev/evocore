import sys, math, wave, struct

def generate_sine_wave(filename, duration=2.0, freq=440.0, sample_rate=44100):
    n_samples = int(sample_rate * duration)
    amplitude = 32767  # max for 16-bit audio
    with wave.open(filename, 'w') as wav_file:
        wav_file.setparams((1, 2, sample_rate, n_samples, 'NONE', 'not compressed'))
        for i in range(n_samples):
            t = i / sample_rate
            value = int(amplitude * math.sin(2 * math.pi * freq * t))
            wav_file.writeframes(struct.pack('<h', value))
    print(f"[VinylAudioExtractor] Generated synthetic audio file: {filename}")

if __name__ == '__main__':
    # Default parameters
    out_file = 'output.wav'
    dur = 2.0
    freq = 440.0

    # Override with command‑line arguments if provided
    if len(sys.argv) > 1:
        out_file = sys.argv[1]
    if len(sys.argv) > 2:
        try:
            dur = float(sys.argv[2])
        except ValueError:
            pass
    if len(sys.argv) > 3:
        try:
            freq = float(sys.argv[3])
        except ValueError:
            pass

    generate_sine_wave(out_file, duration=dur, freq=freq)