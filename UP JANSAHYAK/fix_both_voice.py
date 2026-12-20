from pathlib import Path
from datetime import datetime
import ast
import re
import shutil


VOICE_JS = r"""
(() => {

  'use strict';

  const $ = id => document.getElementById(id);

  let speechGeneration = 0;
  let currentUtterance = null;

  const languageTag = {
    en: 'en-IN',
    hi: 'hi-IN',
    hinglish: 'hi-IN',
    bho: 'bho-IN',
    awa: 'awa-IN',
    braj: 'bra-IN',
    pa: 'pa-IN'
  };

  // ==========================================
  // TEXT TO SPEECH - COMPLETE ANSWER
  // ==========================================

  function setTextStatus(s) {
    if ($('voiceStatus')) {
      $('voiceStatus').textContent = s;
    }
  }

  window.JanSpeakFull = function(text, language) {

    if (!window.speechSynthesis ||
        !window.SpeechSynthesisUtterance) {

      setTextStatus(
        'Speech output is not supported in this browser.'
      );

      return;
    }

    const synth = window.speechSynthesis;
    const token = ++speechGeneration;

    synth.cancel();

    const clean = String(text || '')
      .replace(/https?:\/\/[^\s)]+/gi, '')
      .replace(/[*#`_]/g, '')
      .replace(/\s+/g, ' ')
      .trim();

    if (!clean) return;

    let tag = languageTag[language]
      || language
      || 'en-IN';

    if (tag === 'hi-IN' &&
        !/[\u0900-\u097f]/.test(clean)) {

      tag = 'en-IN';
    }

    const voices = synth.getVoices();

    const exact = voices.find(
      v => v.lang.toLowerCase() === tag.toLowerCase()
    );

    const same = voices.find(
      v => v.lang.split('-')[0].toLowerCase()
      === tag.split('-')[0].toLowerCase()
    );

    const dialect = /^(bho|awa|bra)-/.test(tag);

    const fallback = dialect
      ? voices.find(v => /^hi(-|$)/i.test(v.lang))
      : null;

    const voice = exact || same || fallback;

    if (fallback && !exact && !same) {
      setTextStatus(
        'Regional voice unavailable; using Hindi pronunciation.'
      );
    }

    // Split long answers into smaller segments.

    const chunks = [];
    let rest = clean;

    while (rest.length > 155) {

      let end = Math.max(
        rest.lastIndexOf('à¥¤', 155),
        rest.lastIndexOf('.', 155),
        rest.lastIndexOf('?', 155),
        rest.lastIndexOf('!', 155)
      );

      if (end >= 60) {
        end += 1;
      } else {
        end = rest.lastIndexOf(' ', 155);
      }

      if (end < 1) end = 155;

      chunks.push(rest.slice(0, end).trim());

      rest = rest.slice(end).trim();
    }

    if (rest) chunks.push(rest);

    let i = 0;

    function next() {

      if (token !== speechGeneration) return;

      if (i >= chunks.length) {

        currentUtterance = null;

        setTextStatus('Voice answer complete');

        return;
      }

      const u = new SpeechSynthesisUtterance(
        chunks[i++]
      );

      currentUtterance = u;

      u.lang = voice ? voice.lang : tag;

      if (voice) u.voice = voice;

      u.rate = 0.95;
      u.pitch = 1;
      u.volume = 1;

      u.onstart = () => {

        if (token === speechGeneration) {

          setTextStatus(
            `Speaking ${i}/${chunks.length}` +
            (fallback && !exact && !same
              ? ' (Hindi voice fallback)'
              : '')
          );
        }
      };

      u.onend = next;

      u.onerror = e => {

        if (token !== speechGeneration) return;

        currentUtterance = null;

        setTextStatus(
          e.error === 'canceled' ||
          e.error === 'interrupted'
            ? 'Voice stopped'
            : 'Speech error: ' + e.error
        );
      };

      synth.speak(u);
      synth.resume();
    }

    next();
  };

  if (window.speechSynthesis) {
    window.speechSynthesis.getVoices();
  }


  // ==========================================
  // LIVE VOICE ASSISTANT
  // ==========================================

  function init() {

    const start = $('liveVoiceStart');
    const stop = $('liveVoiceStop');
    const status = $('liveVoiceStatus');

    if (!start || !stop || !status) return;

    if (start.dataset.janRepair === '1') return;

    start.dataset.janRepair = '1';

    let ws, ctx, mic, input, proc, silent, out;

    let running = false;
    let ready = false;
    let nextTime = 0;
    let generation = 0;

    let received = 0;
    let turnAudio = 0;
    let lastSpeech = 0;
    let awaiting = false;
    let complete = false;

    let timer = null;
    let connectionTimer = null;

    const sources = new Set();

    const say = s => {

      status.textContent = s;

      console.info('JAN LIVE:', s);
    };


    // ==========================================
    // RESET AUDIO QUEUE
    // ==========================================

    const resetOutput = () => {

      for (const p of sources) {

        p.onended = null;

        try {
          p.stop();
        } catch (_) {}
      }

      sources.clear();

      nextTime = ctx ? ctx.currentTime : 0;
    };


    // ==========================================
    // STOP CONVERSATION
    // ==========================================

    function end(message) {

      running = false;
      ready = false;

      generation++;

      clearInterval(timer);
      clearTimeout(connectionTimer);

      resetOutput();

      if (proc) {

        proc.onaudioprocess = null;

        try {
          proc.disconnect();
        } catch (_) {}
      }

      for (const n of [input, silent, out]) {

        if (n) {

          try {
            n.disconnect();
          } catch (_) {}
        }
      }

      if (mic) {

        mic.getTracks().forEach(
          t => t.stop()
        );
      }

      if (ws) {

        try {

          if (ws.readyState === 1) {

            ws.send(JSON.stringify({
              type: 'stop'
            }));
          }

          ws.close();

        } catch (_) {}
      }

      if (ctx) {
        ctx.close().catch(() => {});
      }

      ws = ctx = mic = input = proc = silent = out = null;

      start.disabled = false;
      stop.disabled = true;

      say(message || 'Conversation ended');
    }


    // ==========================================
    // MICROPHONE AUDIO CONVERSION
    // ==========================================

    function toPCM(data, rate) {

      const ratio = rate / 16000;

      const count = Math.floor(
        data.length / ratio
      );

      const buf = new ArrayBuffer(count * 2);
      const view = new DataView(buf);

      for (let i = 0; i < count; i++) {

        const a = Math.floor(i * ratio);

        const b = Math.min(
          data.length,
          Math.max(a + 1, Math.floor((i + 1) * ratio))
        );

        let sum = 0;

        for (let j = a; j < b; j++) {
          sum += data[j];
        }

        const s = Math.max(
          -1,
          Math.min(1, sum / (b - a))
        );

        view.setInt16(
          i * 2,
          s < 0 ? s * 32768 : s * 32767,
          true
        );
      }

      return buf;
    }


    // ==========================================
    // PLAY GEMINI AUDIO RESPONSE
    // ==========================================

    async function play(data, rate, g) {

      if (!ctx || !running || g !== generation) {
        return;
      }

      if (ctx.state !== 'running') {
        await ctx.resume();
      }

      if (!ctx || !running || g !== generation) {
        return;
      }

      const raw = atob(data);

      const length = Math.floor(
        raw.length / 2
      );

      if (!length) return;

      const bytes = new Uint8Array(length * 2);

      for (let i = 0; i < bytes.length; i++) {
        bytes[i] = raw.charCodeAt(i);
      }

      const view = new DataView(bytes.buffer);

      const audio = ctx.createBuffer(
        1,
        length,
        rate
      );

      const samples = audio.getChannelData(0);

      for (let i = 0; i < length; i++) {

        samples[i] =
          view.getInt16(i * 2, true) / 32768;
      }

      const p = ctx.createBufferSource();

      p.buffer = audio;

      p.connect(out);

      const at = Math.max(
        ctx.currentTime + 0.045,
        nextTime
      );

      nextTime = at + audio.duration;

      sources.add(p);

      turnAudio++;
      received++;

      awaiting = false;

      p.onended = () => {

        sources.delete(p);

        try {
          p.disconnect();
        } catch (_) {}

        if (running && !sources.size && complete) {

          complete = false;
          turnAudio = 0;
          lastSpeech = 0;

          say('Listeningâ€¦');
        }
      };

      p.start(at);

      say('Speaking â€” audio playing');

      if (received === 1) {

        console.info(
          'JAN LIVE: first PCM audio chunk',
          length,
          'samples at',
          rate,
          'Hz'
        );
      }
    }


    // ==========================================
    // START LIVE CONVERSATION
    // ==========================================

    start.addEventListener('click', async () => {

      if (running) return;

      running = true;
      ready = false;

      received = 0;
      turnAudio = 0;
      lastSpeech = 0;

      awaiting = false;
      complete = false;

      nextTime = 0;

      const g = ++generation;

      start.disabled = true;
      stop.disabled = false;

      try {

        if (window.speechSynthesis) {
          window.speechSynthesis.cancel();
        }

        const AC = window.AudioContext
          || window.webkitAudioContext;

        if (!AC || !navigator.mediaDevices?.getUserMedia) {

          throw Error(
            'Open Chrome on localhost and allow microphone access.'
          );
        }

        ctx = new AC();

        await ctx.resume();

        if (!running || g !== generation) {
          return;
        }

        out = ctx.createGain();

        out.gain.value = 1;

        out.connect(ctx.destination);

        say('Allow microphone accessâ€¦');

        const stream =
          await navigator.mediaDevices.getUserMedia({

            audio: {
              channelCount: 1,
              echoCancellation: true,
              noiseSuppression: true,
              autoGainControl: true
            }
          });

        if (!running || g !== generation) {

          stream.getTracks().forEach(
            t => t.stop()
          );

          return;
        }

        mic = stream;

        input = ctx.createMediaStreamSource(mic);

        proc = ctx.createScriptProcessor(
          4096,
          1,
          1
        );

        silent = ctx.createGain();

        silent.gain.value = 0;

        input.connect(proc);
        proc.connect(silent);
        silent.connect(ctx.destination);

        const lang =
          $('liveVoiceLanguage')?.value || 'hi';

        const host =
          location.port === '5000' ||
          location.port === '5001'
            ? location.host
            : '127.0.0.1:5000';

        const protocol =
          location.protocol === 'https:'
            ? 'wss:'
            : 'ws:';

        ws = new WebSocket(
          `${protocol}//${host}/ws/voice?lang=${encodeURIComponent(lang)}`
        );

        say('Connecting to voice backendâ€¦');

        connectionTimer = setTimeout(() => {

          if (running && !ready) {

            end(
              'Voice backend did not confirm connection. Check terminal.'
            );
          }

        }, 20000);

        let playback = Promise.resolve();


        // ==========================================
        // WEBSOCKET MESSAGE HANDLING
        // ==========================================

        ws.onmessage = e => {

          if (g !== generation || !running) return;

          try {

            const m = JSON.parse(e.data);

            if (
              m.type === 'connected' ||
              m.type === 'ready'
            ) {

              ready = true;

              clearTimeout(connectionTimer);

              say('Listeningâ€¦');

            } else if (m.type === 'audio') {

              const mimeRate = String(
                m.mime_type || m.mimeType || ''
              ).match(/rate=(\d+)/);

              const rate = Number(
                m.sample_rate ||
                m.sampleRate ||
                (mimeRate && mimeRate[1]) ||
                24000
              );

              playback = playback

                .then(() => play(
                  m.data || m.audio,
                  rate,
                  g
                ))

                .catch(err => {

                  if (g === generation) {

                    console.error(err);

                    end(
                      'Audio playback failed: ' +
                      err.message
                    );
                  }
                });

            } else if (m.type === 'interrupted') {

              resetOutput();

              complete = false;
              turnAudio = 0;
              lastSpeech = 0;
              awaiting = false;

              say('Listeningâ€¦');

            } else if (
              m.type === 'turn_complete' ||
              m.type === 'turnComplete'
            ) {

              playback = playback.then(() => {

                if (g !== generation) return;

                complete = true;
                awaiting = false;
                lastSpeech = 0;

                if (!sources.size) {

                  say(
                    turnAudio
                      ? 'Listeningâ€¦'
                      : 'No audio received for this turn. Check backend terminal.'
                  );

                  turnAudio = 0;
                  complete = false;
                }
              });

            } else if (m.type === 'error') {

              end(
                m.message || 'Voice server error'
              );
            }

          } catch (err) {

            console.error(
              'JAN LIVE message error',
              err
            );

            end('Invalid voice message from backend');
          }
        };

        ws.onerror = () => {

          if (g === generation) {

            end(
              'WebSocket error. Check backend port and terminal.'
            );
          }
        };

        ws.onclose = e => {

          if (g === generation && running) {

            end(
              'Voice disconnected (' +
              e.code +
              '). Check backend terminal.'
            );
          }
        };


        // ==========================================
        // SEND MICROPHONE AUDIO
        // ==========================================

        proc.onaudioprocess = e => {

          if (
            !ready ||
            !ws ||
            ws.readyState !== 1 ||
            ws.bufferedAmount > 262144
          ) {
            return;
          }

          const data =
            e.inputBuffer.getChannelData(0);

          // Prevent assistant audio from being
          // captured again by the microphone.

          if (sources.size) {

            ws.send(new ArrayBuffer(
              Math.floor(
                data.length / (ctx.sampleRate / 16000)
              ) * 2
            ));

            return;
          }

          let rms = 0;

          for (let i = 0; i < data.length; i++) {
            rms += data[i] * data[i];
          }

          rms = Math.sqrt(rms / data.length);

          if (rms > 0.025) {

            if (!awaiting && !turnAudio) {
              say('Listeningâ€¦');
            }

            lastSpeech = Date.now();
            awaiting = true;
          }

          ws.send(
            toPCM(data, ctx.sampleRate)
          );
        };


        // ==========================================
        // RESPONSE TIME AND STATUS
        // ==========================================

        timer = setInterval(() => {

          if (
            !running ||
            !ready ||
            sources.size
          ) return;

          if (
            awaiting &&
            lastSpeech &&
            Date.now() - lastSpeech > 15000
          ) {

            awaiting = false;
            lastSpeech = 0;

            say(
              'No audio received after 15 seconds. Check backend terminal.'
            );

          } else if (
            awaiting &&
            lastSpeech &&
            Date.now() - lastSpeech > 1100 &&
            !status.textContent.startsWith('Processing')
          ) {

            say('Processing â€” waiting for audioâ€¦');

          } else if (
            turnAudio &&
            ctx &&
            ctx.currentTime > nextTime + 0.7
          ) {

            turnAudio = 0;
            complete = false;
            lastSpeech = 0;

            say('Listeningâ€¦');
          }

        }, 350);

      } catch (err) {

        if (g === generation) {

          end(
            err.message || 'Could not start microphone'
          );
        }
      }
    });


    stop.addEventListener(
      'click',
      () => end()
    );

    window.addEventListener('pagehide', () => {

      if (running) end();
    });

    if ($('chatLiveVoice')) {

      $('chatLiveVoice').addEventListener(
        'click',
        () => {

          const details = start.closest('details');

          if (details) details.open = true;

          start.focus();
        }
      );
    }
  }

  if (document.readyState === 'loading') {

    document.addEventListener(
      'DOMContentLoaded',
      init
    );

  } else {

    init();
  }

})();
"""


# ==============================================
# PYTHON AUTOMATIC REPAIR SYSTEM
# ==============================================

def read(path):

    return path.read_text(
        encoding="utf-8-sig"
    )


# ==============================================
# FIND PROJECT FOLDER
# ==============================================

def find_root():

    for start in (
        Path.cwd(),
        Path(__file__).resolve().parent
    ):

        for root in (start, start.parent):

            if (
                (root / "backend" / "app.py").is_file()
                and
                (root / "UP JANSAHYAK" / "index.html").is_file()
            ):

                return root

    raise SystemExit(
        "Run from your UP JanSahayak project folder. "
        "No files changed."
    )


# ==============================================
# MAIN REPAIR FUNCTION
# ==============================================

def main():

    root = find_root()

    app = root / "backend" / "app.py"

    js = root / "UP JANSAHYAK" / "voice_assistant.js"

    script = root / "UP JANSAHYAK" / "script.js"

    html = read(root / "UP JANSAHYAK" / "index.html")

    required = (
        "liveVoiceStart",
        "liveVoiceStop",
        "liveVoiceStatus",
        "voice_assistant.js",
        "script.js"
    )

    if (
        not js.is_file()
        or not script.is_file()
        or not all(x in html for x in required)
    ):

        raise SystemExit(
            "Unexpected frontend structure. "
            "No files changed. "
            "Share your latest project files."
        )


    # ==========================================
    # UPDATE TEXT TO SPEECH
    # ==========================================

    old_script = read(script)

    marker = "/* JAN FULL SPEECH REPAIR */"

    new_script = old_script

    if marker not in old_script:

        match = list(re.finditer(

            r"\bfunction\s+speakText\s*\("
            r"\s*([A-Za-z_$][\w$]*)[^)]*\)\s*\{",

            old_script

        ))

        if len(match) != 1:

            raise SystemExit(
                "Could not identify speakText() "
                "in script.js. No files changed."
            )

        m = match[0]

        first = m.group(1)

        addition = """

    /* JAN FULL SPEECH REPAIR */

    if (typeof window.JanSpeakFull === "function") {

      if (
        typeof voiceReplies !== "undefined" &&
        !voiceReplies &&
        arguments[1] !== true
      ) {
        return;
      }

      const speechLanguage =
        typeof arguments[1] === "string"
          ? arguments[1]
          : (
            typeof currentLanguage === "string"
              ? currentLanguage
              : localStorage.getItem("janLanguage") || "en"
          );

      return window.JanSpeakFull(
        FIRST_ARGUMENT,
        speechLanguage
      );
    }

"""

        addition = addition.replace(
            "FIRST_ARGUMENT",
            first
        )

        new_script = (
            old_script[:m.end()]
            + addition
            + old_script[m.end():]
        )


    # ==========================================
    # UPDATE AI ANSWER QUALITY
    # ==========================================

    old_app = read(app)

    new_app = old_app.replace(

        "Answer concisely in the requested language",

        "Answer clearly and in the requested language, "
        "with useful detail"
    )

    detail = (

        "For a general question about a scheme, "

        "explain its purpose, benefits, eligibility, "

        "documents, application steps and official source, "

        "when those facts are present in the reference data. "

        "For a specific question, answer it directly "

        "with enough detail. "

        "Use simple headings or numbered steps. "

        "Do not invent missing information. "

        "State which information is unavailable. "
    )

    marker2 = "# JAN DETAILED ANSWERS REPAIR"

    if marker2 not in new_app:

        tree = ast.parse(new_app)

        assigns = [

            n for n in tree.body

            if isinstance(n, ast.Assign)

            and any(

                isinstance(t, ast.Name)
                and t.id == "SYSTEM"

                for t in n.targets
            )
        ]

        if len(assigns) == 1:

            lines = new_app.splitlines(
                keepends=True
            )

            i = assigns[0].end_lineno

            lines.insert(

                i,

                "\n"
                + marker2
                + "\nSYSTEM += "
                + repr(" " + detail)
                + "\n"
            )

            new_app = "".join(lines)

        else:

            anchor = "Use only this reference data."

            if anchor in new_app:

                new_app = new_app.replace(

                    anchor,

                    anchor + " " + detail,

                    1
                )

            else:

                raise SystemExit(
                    "Unfamiliar app.py prompt structure. "
                    "No files changed. Share app.py."
                )


    # ==========================================
    # INCREASE RESPONSE TOKEN LIMIT
    # ==========================================

    replacements = [

        (
            "'max_completion_tokens': 700",
            "'max_completion_tokens': 1200"
        ),

        (
            "'maxOutputTokens': 700",
            "'maxOutputTokens': 1200"
        ),

        (
            '"max_completion_tokens": 700',
            '"max_completion_tokens": 1200'
        ),

        (
            '"maxOutputTokens": 700',
            '"maxOutputTokens": 1200'
        ),

        (
            "max_output_tokens=700",
            "max_output_tokens=1200"
        )
    ]

    for old, new in replacements:

        new_app = new_app.replace(
            old,
            new
        )


    # ==========================================
    # IMPROVE LIVE VOICE PROMPT
    # ==========================================

    live_old = "Keep replies short and clear."

    live_new = (

        "Give clear spoken answers with useful details "

        "when available. Do not invent facts; say when "

        "scheme information is not verified."
    )

    changes = {

        js: VOICE_JS,

        script: new_script,

        app: new_app.replace(
            live_old,
            live_new
        )
    }

    for filename in (
        "live_voice.py",
        "voice_agent.py"
    ):

        path = root / "backend" / filename

        if path.is_file():

            original = read(path)

            modified = original.replace(
                live_old,
                live_new
            )

            if modified != original:

                changes[path] = modified


    # ==========================================
    # VALIDATE PYTHON SYNTAX
    # ==========================================

    for path, content in changes.items():

        if path.suffix == ".py":

            ast.parse(content)


    # ==========================================
    # CREATE AUTOMATIC BACKUP
    # ==========================================

    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup = root / (
        "voice_backup_" + stamp
    )

    changed = [

        (path, content)

        for path, content in changes.items()

        if read(path) != content
    ]

    if not changed:

        print(
            "Already patched. Restart backend "
            "and reload browser."
        )

        return

    backup.mkdir()

    for path, content in changed:

        target = backup / path.relative_to(root)

        target.parent.mkdir(

            parents=True,

            exist_ok=True
        )

        shutil.copy2(path, target)


    # ==========================================
    # APPLY ALL CHANGES
    # ==========================================

    try:

        for path, content in changed:

            path.write_text(

                content,

                encoding="utf-8"
            )

    except Exception:

        for path, content in changed:

            shutil.copy2(

                backup / path.relative_to(root),

                path
            )

        raise


    # ==========================================
    # SUCCESS MESSAGE
    # ==========================================

    print("\n" + "=" * 50)

    print("PATCH APPLIED.")

    print("=" * 50)

    print("Backups:", backup)

    for path, content in changed:

        print(
            "Updated:",
            path.relative_to(root)
        )

    print("\nRestart backend and refresh Chrome.")

    print(
        "No API keys, billing or scheme data "
        "were changed."
    )

    print(
        "Native Live Voice requires /ws/voice "
        "to return valid PCM audio."
    )

    print(
        "Check Console for: "
        "JAN LIVE: first PCM audio chunk"
    )

    if not any(

        "Give clear spoken answers with useful details"
        in content

        for path, content in changes.items()

        if path.suffix == ".py"
    ):

        print(
            "NOTE: Existing Live prompt did not match "
            "the old wording. It was left unchanged."
        )


if __name__ == "__main__":

    main()
