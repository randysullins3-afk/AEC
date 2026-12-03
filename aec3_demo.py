"""Offline AEC3 starter: PCM WAV processing and synthetic echo-only smoke test."""
import argparse
from pathlib import Path
import wave
import numpy as np
from pywebrtc_audio import EchoCanceller


def read_wav(path):
    with wave.open(str(path), 'rb') as f:
        if f.getnchannels() != 1 or f.getsampwidth() != 2 or f.getcomptype() != 'NONE':
            raise ValueError(f'{path}: use mono 16-bit PCM WAV')
        rate = f.getframerate()
        if rate not in (16000, 32000, 48000):
            raise ValueError(f'{path}: use 16000, 32000 or 48000 Hz')
        return np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(np.int16), rate


def write_wav(path, x, rate):
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(np.asarray(x, dtype='<i2').tobytes())


def cancel(mic, ref, rate, delay_hint=0):
    if len(mic) != len(ref) or not len(mic):
        raise ValueError('Inputs must have equal nonzero sample counts and a common timeline.')
    engine = EchoCanceller(sample_rate=rate, num_channels=1, stream_delay_ms=delay_hint)
    frame = rate // 100
    out = np.empty_like(mic)
    for start in range(0, len(mic), frame):
        end = min(start + frame, len(mic))
        n = end - start
        near = np.zeros(frame, dtype=np.int16)
        far = np.zeros(frame, dtype=np.int16)
        near[:n], far[:n] = mic[start:end], ref[start:end]
        out[start:end] = engine.process(near, far)[:n]
    return out


def self_test():
    rate, seconds, delay_ms = 16000, 12, 80
    rng = np.random.default_rng(42)
    ref = np.clip(rng.normal(0, 4500, rate * seconds), -20000, 20000).astype(np.int16)
    shift = rate * delay_ms // 1000
    mic = np.zeros_like(ref)
    mic[shift:] = (ref[:-shift].astype(float) * 0.5).astype(np.int16)
    out = cancel(mic, ref, rate)
    folder = Path('test_audio')
    folder.mkdir(exist_ok=True)
    for name, x in [('speaker.wav', ref), ('mic.wav', mic), ('clean.wav', out)]:
        write_wav(folder / name, x, rate)
    # Echo-only test, discard first half to allow adaptation. This is not a speech test.
    p_in = np.mean(mic[rate*6:].astype(float)**2)
    p_out = np.mean(out[rate*6:].astype(float)**2)
    erle = 10*np.log10(p_in/max(p_out, 1e-12))
    print(f'Synthetic ground-truth delay: {delay_ms} ms (not an AEC3 measurement)')
    print(f'Late-window echo attenuation (ERLE): {erle:.2f} dB')
    print('WAV files saved in test_audio/. A positive ERLE indicates reduction in this test.')
    print('This smoke test does not establish real-world speech quality or delay accuracy.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--self-test', action='store_true')
    p.add_argument('--mic', help='Microphone WAV containing echo')
    p.add_argument('--ref', help='Original speaker reference WAV')
    p.add_argument('--out', default='clean.wav')
    p.add_argument('--delay-hint-ms', type=int, default=0, help='Audio buffer delay hint; not a measured delay')
    a = p.parse_args()
    if a.self_test:
        self_test()
        return
    if not a.mic or not a.ref or a.delay_hint_ms < 0:
        p.error('Provide --mic and --ref, or --self-test; delay hint must be nonnegative.')
    mic, rate = read_wav(a.mic)
    ref, ref_rate = read_wav(a.ref)
    if rate != ref_rate:
        p.error('Sample rates must match.')
    if Path(a.out).resolve() in (Path(a.mic).resolve(), Path(a.ref).resolve()):
        p.error('Output must not overwrite either input.')
    write_wav(a.out, cancel(mic, ref, rate, a.delay_hint_ms), rate)
    print(f'Saved {a.out}')


if __name__ == '__main__':
    main()
