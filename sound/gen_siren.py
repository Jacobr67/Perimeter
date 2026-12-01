"""Perimeter siren: an original, fully synthesized rising/falling wail (no samples). Writes a seamless mono 16-bit WAV loop."""
import numpy as np, wave, sys
SR=44100; T=4.0; n=int(SR*T); t=np.arange(n)/SR
# pitch: smooth wail 520 Hz -> 1150 Hz -> 520 Hz per 4 s cycle (rise a bit faster than fall), + light 6 Hz warble
ph=2*np.pi*t/T
shape=0.5-0.5*np.cos(ph+0.35*np.sin(ph))
f=520+630*shape
f*=1+0.006*np.sin(2*np.pi*6.0*t)        # 24 warble cycles per loop: seamless
phase=2*np.pi*np.cumsum(f)/SR
phase*=np.round(phase[-1]/(2*np.pi))*2*np.pi/phase[-1]   # whole number of cycles -> click-free loop
# timbre: band-limited odd-heavy harmonics (horn-like), harmonics fade above ~6 kHz
sig=np.zeros(n)
for k,a in [(1,1.0),(2,0.35),(3,0.55),(4,0.12),(5,0.28),(7,0.12),(9,0.05)]:
    fk=f*k; amp=a*np.clip((7000-fk)/2000,0,1)
    sig+=amp*np.sin(k*phase)
sig=np.tanh(1.6*sig/np.max(np.abs(sig)))          # mild horn saturation
sig*=0.85+0.15*shape                               # louder at the top of the wail
sig=sig/np.max(np.abs(sig))*0.8
pcm=(sig*32767).astype('<i2')
out=sys.argv[1] if len(sys.argv)>1 else 'siren.wav'
w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print(out, n, 'samples', 'end/start', pcm[-2:], pcm[:2])
