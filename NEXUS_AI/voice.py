import os, subprocess, base64

def listen(seconds=6):
    import sounddevice as sd
    from faster_whisper import WhisperModel
    audio=sd.rec(int(seconds*16000),samplerate=16000,channels=1,dtype='float32'); sd.wait()
    model=WhisperModel(os.getenv('NEXUS_WHISPER','base'),device='cpu',compute_type='int8')
    segments,_=model.transcribe(audio.flatten(),vad_filter=True)
    return ' '.join(s.text.strip() for s in segments)

def speak(text):
    env=os.environ.copy(); env['NEXUS_SPEECH']=text[:3000]
    script='Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Speak($env:NEXUS_SPEECH)'
    subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env,check=True,timeout=120)
