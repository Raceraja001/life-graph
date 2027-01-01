// Voice interaction for Life Graph World v2:
// - Mic input: local speaches only (/voice/transcribe). No browser SpeechRecognition: it can send audio
//   to a cloud service, and voice audio stays on the machine (CHARTER invariant 7).
// - Spoken replies: local speaches Kokoro (/voice/speak) when up, else an on-device browser voice.
// - Honesty rules: never pretends to listen when mic is blocked; labels which engine handled speech.

const AUTO_KEY = 'lg_world_voice_auto';
const MAX_SPOKEN_CHARS = 2000; // same cap as clean_for_speech in scripts/world_server.py

export function parseVoiceCommand(raw) {
  const t = (raw || '').trim().toLowerCase().replace(/[?.!,]+$/g, '');
  if (!t) return null;
  if (/^(walk|walk mode|start walking)$/.test(t)) return { type: 'mode', mode: 'walk' };
  if (/^(fly|fly mode|start flying)$/.test(t)) return { type: 'mode', mode: 'fly' };
  if (/^(overview|go home|reset view|show all)$/.test(t)) return { type: 'overview' };
  if (/^(quiz|quiz me|start quiz)$/.test(t)) return { type: 'quiz' };
  if (/^(what changed|show changes|change heat|toggle heat)$/.test(t)) return { type: 'heat' };
  if (/^(stop|stop speaking|be quiet|mute)$/.test(t)) return { type: 'stop_speak' };
  const tour = t.match(/^(?:start |run )?tour (store|recall|night|agent|approve)$/);
  if (tour) return { type: 'tour', id: tour[1] };
  const go = t.match(/^(?:go to|fly to|walk to|find|open|show) (.+)$/);
  if (go) {
    const query = go[1].trim();
    const words = query.split(/\s+/);
    const looksLikeQuestion = words.length > 4 || /\b(how|what|why|where|when|who|does|do|is|are|can)\b/.test(query);
    if (query.length >= 2 && !looksLikeQuestion) {
      return { type: 'find', query };
    }
  }
  return null;
}

function stripForSpeech(text) {
  return String(text || '')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\*\*(.+?)\*\*/g, '$1')
    .replace(/[#*_~]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function safeStorageGet(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function safeStorageSet(key, val) {
  try {
    localStorage.setItem(key, val);
  } catch {}
}

export function initVoice(actions) {
  const btnMic = document.getElementById('askm');
  const btnSpk = document.getElementById('askv');
  const statusEl = document.getElementById('vstat');
  const ansEl = document.getElementById('ans');
  const askInput = document.getElementById('askq');
  const askForm = document.getElementById('askf');
  if (!btnMic || !btnSpk || !askInput || !askForm) {
    return { onAnswer() {}, stopSpeaking() {} };
  }

  let serverVoice = { speaches: false, stt: false, tts: false };
  let autoSpeak = safeStorageGet(AUTO_KEY) === '1';

  // Mic state machine: 'idle' | 'starting' | 'listening' | 'transcribing'
  let micState = 'idle';
  let startSeq = 0; // bumped on every start and cancel, so a late mic grant is dropped
  let recorder = null;
  let recStream = null;
  let recChunks = [];

  // Speech output state with abort + sequence guard to prevent overlap & URL leaks
  let currentAudio = null;
  let currentAudioUrl = null;
  let speakAbort = null;
  let speakSeq = 0;
  let lastAnswerText = '';

  const setStatus = (msg, isWarn = false) => {
    if (!statusEl) return;
    statusEl.textContent = msg || '';
    statusEl.className = isWarn ? 'sim' : 'dim';
    statusEl.style.display = msg ? 'block' : 'none';
  };

  const syncMicBtn = () => {
    const active = micState === 'listening' || micState === 'starting';
    btnMic.classList.toggle('on', active);
    btnMic.textContent = active ? '⏹' : '🎤';
    btnMic.disabled = micState === 'transcribing';
  };

  const syncSpeakBtn = () => {
    btnSpk.classList.toggle('on', autoSpeak);
    btnSpk.title = autoSpeak
      ? 'Auto-read answers is ON (click to turn off)'
      : 'Auto-read answers is OFF (click to turn on)';
  };
  syncMicBtn();
  syncSpeakBtn();

  const stopSpeaking = () => {
    speakSeq++;
    if (speakAbort) {
      speakAbort.abort();
      speakAbort = null;
    }
    if (currentAudio) {
      currentAudio.onended = null;
      currentAudio.onerror = null;
      currentAudio.pause();
      currentAudio = null;
    }
    if (currentAudioUrl) {
      URL.revokeObjectURL(currentAudioUrl);
      currentAudioUrl = null;
    }
    if ('speechSynthesis' in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {}
    }
  };

  // Only on-device voices: a remote one would send the answer text to its provider.
  // Chrome fills the voice list late, so wait briefly for it.
  async function localBrowserVoice() {
    const synth = window.speechSynthesis;
    if (!synth) return null;
    if (!synth.getVoices().length) {
      await new Promise((done) => {
        synth.addEventListener('voiceschanged', done, { once: true });
        setTimeout(done, 1000);
      });
    }
    const local = synth.getVoices().filter((v) => v.localService);
    return local.find((v) => v.lang.startsWith('en')) || local[0] || null;
  }

  async function speakText(text) {
    const clean = stripForSpeech(text).slice(0, MAX_SPOKEN_CHARS);
    if (!clean) return;
    stopSpeaking();
    const mySeq = speakSeq;

    if (!serverVoice.tts) await probe();
    if (mySeq !== speakSeq) return;
    if (serverVoice.tts) {
      const ac = new AbortController();
      speakAbort = ac;
      const timer = setTimeout(() => ac.abort(), 150000);
      const slow = setTimeout(() => {
        if (mySeq === speakSeq) setStatus('Loading the local voice. The first time takes about a minute…');
      }, 4000);
      try {
        setStatus('Synthesizing (local Kokoro)…');
        const r = await fetch('../voice/speak', {
          method: 'POST',
          signal: ac.signal,
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: clean }),
        });
        clearTimeout(timer);
        clearTimeout(slow);
        if (mySeq !== speakSeq) return;
        if (r.ok) {
          const blob = await r.blob();
          if (mySeq !== speakSeq) return;
          const url = URL.createObjectURL(blob);
          const audio = new Audio(url);
          currentAudio = audio;
          currentAudioUrl = url;
          audio.onended = audio.onerror = () => {
            if (currentAudioUrl === url) {
              URL.revokeObjectURL(url);
              currentAudioUrl = null;
            }
            if (currentAudio === audio) currentAudio = null;
            if (mySeq === speakSeq) setStatus('');
          };
          setStatus('Speaking (local Kokoro)…');
          await audio.play();
          return;
        }
      } catch (err) {
        clearTimeout(timer);
        if (mySeq !== speakSeq) return;
        if (err?.name === 'AbortError') {
          setStatus('The local voice took too long. Try Read aloud again.', true);
          return;
        }
        // Clean up any leaked URL if audio.play() rejected
        if (currentAudioUrl) {
          URL.revokeObjectURL(currentAudioUrl);
          currentAudioUrl = null;
          currentAudio = null;
        }
        // Fall through honestly to browser speech synthesis
      } finally {
        clearTimeout(slow);
        if (speakAbort === ac) speakAbort = null;
      }
    }

    if (mySeq !== speakSeq) return;
    const voice = await localBrowserVoice();
    if (mySeq !== speakSeq) return;
    if (voice) {
      setStatus('Speaking (on-device browser voice)…');
      const u = new SpeechSynthesisUtterance(clean);
      u.voice = voice;
      u.lang = voice.lang;
      u.rate = 1.03;
      u.onend = u.onerror = () => {
        if (mySeq === speakSeq) setStatus('');
      };
      window.speechSynthesis.speak(u);
    } else {
      setStatus('No local voice available: start speaches to hear answers.', true);
    }
  }

  function handleTranscript(text, engineLabel) {
    const clean = (text || '').trim();
    if (!clean) {
      setStatus(`Heard nothing (${engineLabel}).`);
      return;
    }
    const cmd = parseVoiceCommand(clean);
    if (cmd) {
      if (cmd.type === 'find') {
        const hit = actions.findAndGo?.(cmd.query);
        if (hit) {
          setStatus(`Voice command (${engineLabel}): "${clean}"`);
          return;
        }
        // If no house matched, fall through to Ask so natural queries still get answered
      } else {
        setStatus(`Voice command (${engineLabel}): "${clean}"`);
        if (cmd.type === 'mode') actions.setMode?.(cmd.mode);
        else if (cmd.type === 'overview') actions.overview?.();
        else if (cmd.type === 'quiz') actions.startQuiz?.();
        else if (cmd.type === 'heat') actions.toggleHeat?.();
        else if (cmd.type === 'stop_speak') stopSpeaking();
        else if (cmd.type === 'tour') actions.startTour?.(cmd.id);
        return;
      }
    }
    setStatus(`Heard (${engineLabel}): "${clean}"`);
    askInput.value = clean;
    askForm.requestSubmit();
  }

  function releaseStream() {
    if (recStream) {
      recStream.getTracks().forEach((t) => t.stop());
      recStream = null;
    }
  }

  function stopListening() {
    if (micState === 'starting') {
      startSeq++;
    }
    const wasRecording = recorder && recorder.state !== 'inactive';
    if (wasRecording) {
      try {
        recorder.stop();
      } catch {}
    } else {
      releaseStream();
      recorder = null;
      micState = 'idle';
      syncMicBtn();
      setStatus('');
    }
  }

  async function startListening() {
    if (micState !== 'idle') return;
    stopSpeaking();

    if (!window.isSecureContext) {
      setStatus(
        'Mic blocked by browser on plain HTTP. Use localhost/HTTPS or allow this origin in chrome://flags/#unsafely-treat-insecure-origin-as-secure.',
        true
      );
      return;
    }

    if (navigator.mediaDevices?.getUserMedia && window.MediaRecorder) {
      const mine = ++startSeq;
      micState = 'starting';
      syncMicBtn();
      if (!serverVoice.stt) {
        setStatus('Checking local speaches…');
        await probe();
        if (mine !== startSeq) return;
      }
      if (!serverVoice.stt) {
        micState = 'idle';
        syncMicBtn();
        setStatus('Local speech server (speaches) is not running. Start it, then try again.', true);
        return;
      }
      setStatus('Requesting microphone (local speaches)…');
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        if (mine !== startSeq) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        recStream = stream;
        recChunks = [];
        const mime = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
          ? 'audio/webm;codecs=opus'
          : MediaRecorder.isTypeSupported('audio/ogg;codecs=opus')
            ? 'audio/ogg;codecs=opus'
            : '';
        const rec = mime ? new MediaRecorder(recStream, { mimeType: mime }) : new MediaRecorder(recStream);
        recorder = rec;
        rec.ondataavailable = (e) => {
          if (e.data && e.data.size > 0) recChunks.push(e.data);
        };
        rec.onerror = () => {
          releaseStream();
          recorder = null;
          micState = 'idle';
          syncMicBtn();
          setStatus('Recording failed.', true);
        };
        rec.onstop = async () => {
          releaseStream();
          const ct = (rec.mimeType || 'audio/webm').split(';')[0];
          const blob = new Blob(recChunks, { type: ct });
          recChunks = [];
          recorder = null;
          if (blob.size < 200) {
            micState = 'idle';
            syncMicBtn();
            setStatus('Recording too short.');
            return;
          }
          micState = 'transcribing';
          syncMicBtn();
          setStatus('Transcribing on local speaches…');
          try {
            const r = await fetch('../voice/transcribe', {
              method: 'POST',
              signal: AbortSignal.timeout(60000),
              headers: { 'Content-Type': ct },
              body: blob,
            });
            const j = await r.json().catch(() => ({ error: 'bad reply' }));
            if (!r.ok) throw new Error(j.error || r.status);
            micState = 'idle';
            syncMicBtn();
            handleTranscript(j.text, 'speaches');
          } catch (err) {
            micState = 'idle';
            syncMicBtn();
            setStatus(`Local transcribe failed: ${err.message}`, true);
          }
        };
        rec.start();
        micState = 'listening';
        syncMicBtn();
        setStatus('Listening (local speaches)… click ⏹ when done.');
        return;
      } catch (err) {
        if (mine !== startSeq) return;
        releaseStream();
        recorder = null;
        micState = 'idle';
        syncMicBtn();
        if (err && ['NotAllowedError', 'PermissionDeniedError', 'NotFoundError'].includes(err.name)) {
          setStatus(`Mic unavailable (${err.name}): check browser microphone permission.`, true);
          return;
        }
        setStatus(`Mic unavailable: ${err?.message || err}`, true);
        return;
      }
    }

    setStatus('Voice input is not supported in this browser.', true);
  }

  btnMic.addEventListener('click', () => {
    if (micState === 'listening' || micState === 'starting') stopListening();
    else startListening();
  });

  btnSpk.addEventListener('click', () => {
    autoSpeak = !autoSpeak;
    safeStorageSet(AUTO_KEY, autoSpeak ? '1' : '0');
    syncSpeakBtn();
    if (!autoSpeak) {
      stopSpeaking();
      setStatus('');
    }
    else if (lastAnswerText) speakText(lastAnswerText);
  });

  // Keyboard shortcut: M to toggle mic when not typing (ignore key repeat)
  window.addEventListener('keydown', (e) => {
    if (e.repeat) return;
    const t = e.target;
    if (t && (['INPUT', 'TEXTAREA', 'SELECT'].includes(t.tagName) || t.isContentEditable)) return;
    if (e.key.toLowerCase() === 'm' && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      if (micState === 'listening' || micState === 'starting') stopListening();
      else startListening();
    }
  });

  // Ask whether speaches is up: on load, and again on use while it was down
  function probe() {
    return fetch('../voice/status', { signal: AbortSignal.timeout(3000) })
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => {
        if (j) serverVoice = j;
      })
      .catch(() => {});
  }
  probe();

  return {
    onAnswer(answerText) {
      const text = answerText || '';
      lastAnswerText = text;
      if (ansEl && text) {
        ansEl.querySelectorAll('.voice-bar').forEach((el) => el.remove());
        const bar = document.createElement('div');
        bar.className = 'voice-bar';
        bar.style.marginTop = '6px';
        bar.style.display = 'flex';
        bar.style.gap = '6px';
        const bRead = document.createElement('button');
        bRead.type = 'button';
        bRead.textContent = '🔊 Read aloud';
        bRead.onclick = () => speakText(text);
        const bStop = document.createElement('button');
        bStop.type = 'button';
        bStop.textContent = '⏹ Stop';
        bStop.onclick = () => {
          stopSpeaking();
          setStatus('');
        };
        bar.append(bRead, bStop);
        ansEl.appendChild(bar);
      }
      if (autoSpeak && text) {
        speakText(text);
      }
    },
    stopSpeaking,
  };
}
