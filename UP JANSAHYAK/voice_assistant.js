(function () {

    "use strict";

    function initializeVoiceAssistant() {

        const startButton =
            document.getElementById("liveVoiceStart");

        const stopButton =
            document.getElementById("liveVoiceStop");

        const status =
            document.getElementById("liveVoiceStatus");

        const languageSelect =
            document.getElementById("liveVoiceLanguage");

        if (!startButton || !stopButton || !status) {
            return;
        }

        if (startButton.dataset.initialized === "true") {
            return;
        }

        startButton.dataset.initialized = "true";


        // ================= DEPLOYMENT CONFIG =================

        const localHost = ["localhost", "127.0.0.1"].includes(window.location.hostname);
        const API = (
            window.JAN_CONFIG?.API_BASE_URL
            || (localHost
                ? window.location.protocol + "//" + window.location.hostname + ":5000"
                : window.location.origin)
        ).replace(/\/+$/, "");

        const WS_BASE = (
            window.JAN_CONFIG?.WS_BASE_URL
            || API.replace(/^https:/, "wss:").replace(/^http:/, "ws:")
        ).replace(/\/+$/, "");

        const INPUT_RATE = 16000;

        const OUTPUT_RATE = 24000;

        const CONNECTION_TIMEOUT = 40000;

        const MAX_BUFFER = 262144;

        const supportedLanguages = [
            "en",
            "hi",
            "hinglish",
            "bho",
            "pa",
            "awa",
            "braj"
        ];


        // ================= CONNECTION STATE =================

        let socket = null;

        let audioContext = null;

        let microphone = null;

        let processor = null;

        let source = null;

        let mute = null;

        let active = false;

        let connected = false;

        let generation = 0;

        let connectionTimer = null;

        let nextPlayTime = 0;

        let pendingSamples = new Float32Array(0);

        let resamplePosition = 0;

        const players = new Set();


        // ================= LANGUAGE =================

        const language = () =>
            localStorage.getItem("janLanguage") === "hi"
                ? "hi" : "en";

        const t = (en, hi) =>
            language() === "hi" ? hi : en;

        function selectedLanguage() {

            const value =
                languageSelect?.value || language();

            return supportedLanguages.includes(value)
                ? value : "hi";
        }


        // ================= STATUS =================

        function setStatus(message, state = "idle") {

            status.textContent = message;

            status.dataset.state = state;

            status.setAttribute("role", "status");

            status.setAttribute("aria-live", "polite");

            const panel =
                document.getElementById("liveVoicePanel");

            if (panel) {

                panel.dataset.voiceState = state;
            }

            console.log("LIVE VOICE:", message);

            window.dispatchEvent(

                new CustomEvent("jan:livevoicestatus", {

                    detail: {

                        active,

                        connected,

                        state,

                        message
                    }
                })
            );
        }

        function updateButtons() {

            startButton.disabled = active;

            stopButton.disabled = !active;

            if (languageSelect) {

                languageSelect.disabled = active;
            }

            startButton.setAttribute(
                "aria-pressed",
                String(active)
            );
        }


        // ================= VISUAL STATES =================

        const style = document.createElement("style");

        style.textContent = `

            #liveVoiceStatus[data-state="connected"] {
                color: #13834b;
            }

            #liveVoiceStatus[data-state="error"] {
                color: #dc4545;
            }

            #liveVoiceStatus[data-state="connecting"] {
                color: #b7791f;
            }

            #liveVoicePanel[data-voice-state="connected"]
            .voice-orb {

                animation: janVoicePulse 1.6s
                    ease-in-out infinite;
            }

            #liveVoicePanel[data-voice-state="speaking"]
            .voice-orb {

                animation: janVoicePulse .7s
                    ease-in-out infinite;
            }

            @keyframes janVoicePulse {

                0%, 100% {

                    transform: scale(1);

                    box-shadow:
                        0 0 0 0 rgba(19,131,75,.3);
                }

                50% {

                    transform: scale(1.08);

                    box-shadow:
                        0 0 0 15px rgba(19,131,75,0);
                }
            }

            @media(prefers-reduced-motion: reduce) {

                .voice-orb {
                    animation: none !important;
                }
            }
        `;

        document.head.append(style);


        // ================= AUDIO RESAMPLING =================

        function resample(input, inputRate) {

            if (inputRate === INPUT_RATE) {

                return new Float32Array(input);
            }

            const ratio = inputRate / INPUT_RATE;

            const combined = new Float32Array(
                pendingSamples.length + input.length
            );

            combined.set(pendingSamples, 0);

            combined.set(
                input,
                pendingSamples.length
            );

            const output = [];

            let position = resamplePosition;

            while (position + 1 < combined.length) {

                const index = Math.floor(position);

                const fraction = position - index;

                const value =

                    combined[index] * (1 - fraction)

                    + combined[index + 1] * fraction;

                output.push(value);

                position += ratio;
            }

            const consumed = Math.min(
                Math.floor(position),
                combined.length
            );

            pendingSamples = combined.slice(consumed);

            resamplePosition = position - consumed;

            return Float32Array.from(output);
        }


        // ================= PCM16 CONVERSION =================

        function floatToPCM16(samples) {

            const buffer = new ArrayBuffer(
                samples.length * 2
            );

            const view = new DataView(buffer);

            for (let i = 0; i < samples.length; i++) {

                const sample = Math.max(
                    -1,
                    Math.min(1, samples[i])
                );

                const value = sample < 0
                    ? sample * 32768
                    : sample * 32767;

                view.setInt16(
                    i * 2,
                    value,
                    true
                );
            }

            return buffer;
        }


        // ================= DECODE SERVER AUDIO =================

        function decodeBase64Audio(base64) {

            const binary = atob(base64);

            const bytes = new Uint8Array(
                binary.length
            );

            for (let i = 0; i < binary.length; i++) {

                bytes[i] = binary.charCodeAt(i);
            }

            const sampleCount = Math.floor(
                bytes.length / 2
            );

            const samples = new Float32Array(
                sampleCount
            );

            const view = new DataView(
                bytes.buffer
            );

            for (let i = 0; i < sampleCount; i++) {

                samples[i] =

                    view.getInt16(i * 2, true)

                    / 32768;
            }

            return samples;
        }


        // ================= STOP AUDIO PLAYBACK =================

        function clearPlayback() {

            players.forEach(player => {

                try {

                    player.onended = null;

                    player.stop();

                    player.disconnect();

                } catch {}
            });

            players.clear();

            nextPlayTime = audioContext
                ? audioContext.currentTime
                : 0;
        }


        // ================= PLAY AI AUDIO =================

        function playAudio(base64, token) {

            if (
                !active
                || !connected
                || !audioContext
                || token !== generation
                || typeof base64 !== "string"
            ) {

                return;
            }

            try {

                const samples =
                    decodeBase64Audio(base64);

                if (!samples.length) return;

                const buffer =
                    audioContext.createBuffer(

                        1,

                        samples.length,

                        OUTPUT_RATE
                    );

                buffer.copyToChannel(samples, 0);

                const player =
                    audioContext.createBufferSource();

                player.buffer = buffer;

                player.connect(
                    audioContext.destination
                );

                const playAt = Math.max(

                    audioContext.currentTime + 0.03,

                    nextPlayTime
                );

                nextPlayTime =
                    playAt + buffer.duration;

                players.add(player);

                player.onended = () => {

                    players.delete(player);

                    try {

                        player.disconnect();

                    } catch {}

                    if (
                        active
                        && connected
                        && token === generation
                        && players.size === 0
                    ) {

                        setStatus(

                            t(
                                "Listening... Speak naturally.",
                                "सुन रहा हूँ... बोलिए।"
                            ),

                            "connected"
                        );
                    }
                };

                player.start(playAt);

                setStatus(

                    t(
                        "AI is speaking...",
                        "AI जवाब दे रहा है..."
                    ),

                    "speaking"
                );

            } catch (error) {

                console.error(
                    "AUDIO PLAYBACK ERROR:",
                    error
                );
            }
        }


        // ================= CONNECTION CLEANUP =================

        function stopVoice(
            message = null,
            state = "idle"
        ) {

            generation++;

            active = false;

            connected = false;

            clearTimeout(connectionTimer);

            connectionTimer = null;

            clearPlayback();

            if (processor) {

                processor.onaudioprocess = null;

                try {

                    processor.disconnect();

                } catch {}

                processor = null;
            }

            if (source) {

                try {

                    source.disconnect();

                } catch {}

                source = null;
            }

            if (mute) {

                try {

                    mute.disconnect();

                } catch {}

                mute = null;
            }

            if (microphone) {

                microphone.getTracks()
                    .forEach(track => track.stop());

                microphone = null;
            }

            if (socket) {

                const oldSocket = socket;

                socket = null;

                oldSocket.onopen = null;

                oldSocket.onmessage = null;

                oldSocket.onerror = null;

                oldSocket.onclose = null;

                try {

                    if (
                        oldSocket.readyState
                        === WebSocket.OPEN
                    ) {

                        oldSocket.send(
                            JSON.stringify({
                                type: "stop"
                            })
                        );
                    }

                    oldSocket.close();

                } catch {}
            }

            if (audioContext) {

                const oldContext = audioContext;

                audioContext = null;

                if (oldContext.state !== "closed") {

                    oldContext.close().catch(() => {});
                }
            }

            pendingSamples = new Float32Array(0);

            resamplePosition = 0;

            nextPlayTime = 0;

            updateButtons();

            setStatus(

                message || t(

                    "Ready to start conversation",

                    "बातचीत शुरू करने के लिए तैयार"
                ),

                state
            );
        }


        // ================= SERVER MESSAGE HANDLING =================

        function handleMessage(event, token) {

            if (
                token !== generation
                || !active
            ) {

                return;
            }

            if (typeof event.data !== "string") {

                return;
            }

            let data;

            try {

                data = JSON.parse(event.data);

            } catch {

                console.warn(
                    "Invalid server message"
                );

                return;
            }

            switch (data.type) {

                case "connected":

                    connected = true;

                    clearTimeout(connectionTimer);

                    connectionTimer = null;

                    setStatus(

                        t(

                            "Connected! Speak naturally.",

                            "कनेक्ट हो गया! अब बोलिए।"
                        ),

                        "connected"
                    );

                    break;


                case "audio": {

                    const audio =

                        data.audio

                        || data.data

                        || data.audio_data;

                    if (typeof audio === "string") {

                        playAudio(audio, token);
                    }

                    break;
                }


                case "interrupted":

                    clearPlayback();

                    setStatus(

                        t(

                            "Listening...",

                            "सुन रहा हूँ..."
                        ),

                        "connected"
                    );

                    break;


                case "turn_complete":

                    if (players.size === 0) {

                        setStatus(

                            t(

                                "Your turn. Speak now.",

                                "अब आप बोलिए।"
                            ),

                            "connected"
                        );
                    }

                    break;


                case "error": {

                    const errorMessage = String(

                        data.message

                        || data.error

                        || "Live AI request failed"
                    );

                    console.error(

                        "LIVE SERVER ERROR:",

                        errorMessage
                    );

                    if (
                        /429|quota|resource.exhausted/i
                            .test(errorMessage)
                    ) {

                        stopVoice(

                            t(

                                "API quota reached. Try again later.",

                                "API सीमा पूरी हो गई। बाद में प्रयास करें।"
                            ),

                            "error"
                        );

                    } else {

                        stopVoice(

                            t(

                                "Live AI unavailable. Check backend logs.",

                                "Live AI उपलब्ध नहीं है। बैकएंड लॉग जाँचें।"
                            ),

                            "error"
                        );
                    }

                    break;
                }


                default:

                    console.log(

                        "LIVE EVENT:",

                        data.type
                    );
            }
        }


        // ================= MICROPHONE PROCESSOR =================

        function setupMicrophone(token) {

            source =
                audioContext.createMediaStreamSource(
                    microphone
                );

            processor =
                audioContext.createScriptProcessor(

                    4096,

                    1,

                    1
                );

            mute = audioContext.createGain();

            mute.gain.value = 0;

            processor.onaudioprocess = event => {

                if (

                    token !== generation

                    || !active

                    || !connected

                    || !socket

                    || socket.readyState
                        !== WebSocket.OPEN

                ) {

                    return;
                }

                if (
                    socket.bufferedAmount > MAX_BUFFER
                ) {

                    pendingSamples =
                        new Float32Array(0);

                    resamplePosition = 0;

                    return;
                }

                const input =
                    event.inputBuffer.getChannelData(0);

                const samples = resample(

                    input,

                    audioContext.sampleRate
                );

                if (!samples.length) return;

                const pcm = floatToPCM16(samples);

                try {

                    socket.send(pcm);

                } catch (error) {

                    console.error(

                        "MICROPHONE SEND ERROR:",

                        error
                    );
                }
            };

            source.connect(processor);

            processor.connect(mute);

            mute.connect(
                audioContext.destination
            );
        }


        // ================= START LIVE AI =================

        async function startVoice() {

            if (active) return;

            if (
                !window.isSecureContext
                || !navigator.mediaDevices?.getUserMedia
            ) {

                setStatus(

                    t(

                        "Microphone requires HTTPS or localhost.",

                        "माइक्रोफोन के लिए HTTPS या localhost आवश्यक है।"
                    ),

                    "error"
                );

                return;
            }

            const AudioContextClass =

                window.AudioContext

                || window.webkitAudioContext;

            if (!AudioContextClass) {

                setStatus(

                    t(

                        "Audio is not supported by this browser.",

                        "इस ब्राउज़र में ऑडियो समर्थित नहीं है।"
                    ),

                    "error"
                );

                return;
            }

            active = true;

            connected = false;

            const token = ++generation;

            updateButtons();

            try {

                // Stop other speech systems.

                window.speechSynthesis?.cancel();

                window.JanSahayak?.stopSpeech?.();

                window.JanSahayak?.stopMicrophone?.();

                window.JanVoiceNavigation?.stop?.();

                window.dispatchEvent(

                    new CustomEvent("jan:livevoicestart")
                );

                setStatus(

                    t(

                        "Requesting microphone permission...",

                        "माइक्रोफोन अनुमति प्राप्त हो रही है..."
                    ),

                    "connecting"
                );

                audioContext = new AudioContextClass();

                await audioContext.resume();

                if (token !== generation) return;

                const stream =
                    await navigator.mediaDevices.getUserMedia({

                        audio: {

                            channelCount: 1,

                            echoCancellation: true,

                            noiseSuppression: true,

                            autoGainControl: true
                        },

                        video: false
                    });

                if (
                    token !== generation
                    || !active
                ) {

                    stream.getTracks()
                        .forEach(track => track.stop());

                    return;
                }

                microphone = stream;

                setupMicrophone(token);

                setStatus(

                    t(

                        "Connecting to Live AI...",

                        "Live AI से कनेक्ट हो रहा है..."
                    ),

                    "connecting"
                );

                const url =

                    WS_BASE

                    + "/ws/voice?lang="

                    + encodeURIComponent(
                        selectedLanguage()
                    );

                socket = new WebSocket(url);

                socket.binaryType = "arraybuffer";

                connectionTimer = setTimeout(() => {

                    if (

                        token === generation

                        && !connected

                    ) {

                        stopVoice(

                            t(

                                "Connection timed out. Check Flask and Gemini Live configuration.",

                                "कनेक्शन समय समाप्त। Flask और Gemini Live सेटिंग जाँचें।"
                            ),

                            "error"
                        );
                    }

                }, CONNECTION_TIMEOUT);

                socket.onopen = () => {

                    if (token !== generation) return;

                    setStatus(

                        t(

                            "Server connected. Waiting for AI...",

                            "सर्वर कनेक्ट है। AI की प्रतीक्षा..."
                        ),

                        "connecting"
                    );
                };

                socket.onmessage = event => {

                    handleMessage(event, token);
                };

                socket.onerror = error => {

                    if (token !== generation) return;

                    console.error(

                        "WEBSOCKET ERROR:",

                        error
                    );

                    stopVoice(

                        t(

                            "Connection failed. Check the backend and WebSocket configuration.",

                            "कनेक्शन विफल। बैकएंड और WebSocket सेटिंग जाँचें।"
                        ),

                        "error"
                    );
                };

                socket.onclose = event => {

                    if (token !== generation) return;

                    console.log(

                        "WEBSOCKET CLOSED:",

                        event.code,

                        event.reason
                    );

                    stopVoice(

                        t(

                            "Live AI disconnected. Press Start to reconnect.",

                            "Live AI डिस्कनेक्ट हो गया। पुनः Start दबाएँ।"
                        ),

                        "idle"
                    );
                };

            } catch (error) {

                if (token !== generation) return;

                console.error(

                    "LIVE VOICE START ERROR:",

                    error
                );

                if (
                    error.name === "NotAllowedError"
                    || error.name === "PermissionDeniedError"
                ) {

                    stopVoice(

                        t(

                            "Microphone permission denied. Allow microphone access in browser settings.",

                            "माइक्रोफोन अनुमति नहीं मिली। ब्राउज़र सेटिंग में अनुमति दें।"
                        ),

                        "error"
                    );

                } else if (
                    error.name === "NotFoundError"
                ) {

                    stopVoice(

                        t(

                            "No microphone detected.",

                            "माइक्रोफोन नहीं मिला।"
                        ),

                        "error"
                    );

                } else {

                    stopVoice(

                        t(

                            "Unable to start Live AI. Check browser and backend.",

                            "Live AI शुरू नहीं हुआ। ब्राउज़र और बैकएंड जाँचें।"
                        ),

                        "error"
                    );
                }
            }
        }


        // ================= BUTTON EVENTS =================

        startButton.addEventListener(

            "click",

            startVoice
        );

        stopButton.addEventListener(

            "click",

            () => stopVoice()
        );


        // ================= PANEL CLEANUP =================

        const details =
            document.getElementById("liveVoiceDetails");

        details?.addEventListener("toggle", () => {

            if (!details.open && active) {

                stopVoice();
            }
        });

        window.addEventListener("pagehide", () => {

            stopVoice();
        });

        document.addEventListener(

            "visibilitychange",

            () => {

                if (document.hidden && active) {

                    stopVoice(

                        t(

                            "Conversation stopped because the page is hidden.",

                            "पेज छिपने के कारण बातचीत बंद हो गई।"
                        )
                    );
                }
            }
        );

        window.addEventListener(

            "jan:languagechange",

            () => {

                if (active) {

                    stopVoice(

                        t(

                            "Language changed. Start again to continue.",

                            "भाषा बदल गई। जारी रखने के लिए पुनः Start दबाएँ।"
                        )
                    );

                } else {

                    setStatus(

                        t(

                            "Ready to start conversation",

                            "बातचीत शुरू करने के लिए तैयार"
                        )
                    );
                }
            }
        );


        // ================= PUBLIC INTERFACE =================

        window.JanLiveVoice = {

            start: startVoice,

            stop: stopVoice,

            isActive: () => active,

            isConnected: () => connected,

            getLanguage: selectedLanguage
        };


        // ================= INITIALIZATION =================

        updateButtons();

        setStatus(

            t(

                "Ready to start conversation",

                "बातचीत शुरू करने के लिए तैयार"
            )
        );

        console.log(

            "JANSAHAYAK LIVE VOICE INITIALIZED"
        );
    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            initializeVoiceAssistant
        );

    } else {

        initializeVoiceAssistant();
    }

})();