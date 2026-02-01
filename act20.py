import threading
import sys
import time
import pyaudio
import numpy as np
import matplotlib.pyplot as plt
import speech_recognition as sr
from speech_recognition import AudioData

stop_event = threading.Event()

def clear_stdin():
    try:
        import msvcrt
        while msvcrt.kbhit():
            msvcrt.getch()
    except:
        pass

def wait():
    input()
    stop_event.set()

def record(label):
    stop_event.clear()
    clear_stdin()
    p = pyaudio.PyAudio()
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=1024)
    frames = []
    print(f"\n{label}")
    print("Press Enter to stop")
    threading.Thread(target=wait, daemon=True).start()
    print("Recording", end="", flush=True)
    while not stop_event.is_set():
        frames.append(stream.read(1024, exception_on_overflow=False))
        print(".", end="", flush=True)
    print(" Recorded")
    stream.stop_stream()
    stream.close()
    width = p.get_sample_size(pyaudio.paInt16)
    p.terminate()
    return b"".join(frames), 16000, width

def analyze_audio(data, rate):
    samples = np.frombuffer(data, dtype=np.int16)
    return {
        "duration": len(samples) / rate,
        "avg_volume": float(np.mean(np.abs(samples))) if len(samples) else 0,
        "max_volume": int(np.max(np.abs(samples))) if len(samples) else 0,
        "samples": samples
    }

def transcribe(data, rate, width):
    r = sr.Recognizer()
    try:
        return r.recognize_google(AudioData(data, rate, width))
    except:
        return "Failed"

def display(stats, text, label):
    print("\n" + "-" * 40)
    print(label)
    print("-" * 40)
    print(f"Duration: {stats['duration']:.2f}s")
    print(f"Avg Amplitude: {stats['avg_volume']:.0f}")
    print(f"Max Amplitude: {stats['max_volume']}")
    print(f"Transcription: {text}")

def compare(s1, s2):
    print("\n" + "=" * 40)
    print("Comparison results")
    print("=" * 40)
    if s1["duration"] > s2["duration"]:
        d = ((s1["duration"] - s2["duration"]) / s2["duration"]) * 100
        print(f"Recording 1 is longer by {d:.1f}%")
    else:
        d = ((s2["duration"] - s1["duration"]) / s1["duration"]) * 100
        print(f"Recording 2 is longer by {d:.1f}%")

def plot_both(s1, s2, rate):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 6))
    t1 = np.linspace(0, s1["duration"], len(s1["samples"]))
    a1.plot(t1, s1["samples"], linewidth=0.5)
    a1.set_title("Recording 1")
    a1.grid(True)
    t2 = np.linspace(0, s2["duration"], len(s2["samples"]))
    a2.plot(t2, s2["samples"], linewidth=0.5)
    a2.set_title("Recording 2")
    a2.grid(True)
    plt.tight_layout()
    plt.show()

def main():
    print("=" * 40)
    print("Voice analysis lab")
    print("=" * 40)

    audio1, rate, width = record("Recording 1: Speak normally")
    stats1 = analyze_audio(audio1, rate)
    text1 = transcribe(audio1, rate, width)
    display(stats1, text1, "Recording 1 Results")

    input("\nPress Enter to continue")
    audio2, rate, width = record("Recording 2: Speak louder or faster")
    stats2 = analyze_audio(audio2, rate)
    text2 = transcribe(audio2, rate, width)
    display(stats2, text2, "Recording 2 Results")

    compare(stats1, stats2)
    plot_both(stats1, stats2, rate)

if __name__ == "__main__":
    main()
