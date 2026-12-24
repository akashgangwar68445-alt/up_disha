(function () {

    "use strict";

    function initializeVoiceNavigation() {

        if (document.getElementById("janHandsFree")) {
            return;
        }

        const $ = id => document.getElementById(id);

        const API = (
            window.JAN_CONFIG?.API_BASE_URL
            || (["localhost", "127.0.0.1"].includes(window.location.hostname)
                ? "http://127.0.0.1:5000"
                : window.location.origin)
        ).replace(/\/+$/, "");

        const Recognition =
            window.SpeechRecognition
            || window.webkitSpeechRecognition;

        let recognition = null;

        let active = false;

        let listening = false;

        let generation = 0;

        let restartTimer = null;

        let lastCommand = "";

        let lastCommandTime = 0;

        const language = () =>
            localStorage.getItem("janLanguage") === "hi"
                ? "hi" : "en";

        const t = (en, hi) =>
            language() === "hi" ? hi : en;


        // ================= HELPERS =================

        function make(tag, className, text) {

            const element = document.createElement(tag);

            if (className) {
                element.className = className;
            }

            if (text !== undefined) {
                element.textContent = text;
            }

            return element;
        }

        function button(text, className, action) {

            const control = make(
                "button",
                className,
                text
            );

            control.type = "button";

            control.onclick = action;

            return control;
        }

        function normalize(value) {

            return String(value || "")

                .normalize("NFKC")

                .toLowerCase()

                .replace(/[.,!?।;:]/g, " ")

                .replace(/\s+/g, " ")

                .trim();
        }


        // ================= PREMIUM DESIGN =================

        const style = make("style");

        style.textContent = `

            #janHandsFree {

                position: fixed;

                bottom: 22px;

                left: 22px;

                width: 310px;

                max-width: calc(100vw - 44px);

                z-index: 790;

                background: var(--surface);

                color: var(--text);

                border: 1px solid var(--border);

                border-radius: 16px;

                box-shadow: 0 12px 40px #0002;
            }

            #janHandsFree > details > summary {

                cursor: pointer;

                list-style: none;

                padding: 15px 18px;

                background: #102c4c;

                color: white;

                font-size: .88rem;

                font-weight: 700;

                border-radius: 15px;
            }

            #janHandsFree details[open] > summary {

                border-radius: 15px 15px 0 0;
            }

            #janHandsFree summary::-webkit-details-marker {

                display: none;
            }

            .nav-voice-body {

                padding: 18px;

                max-height: 65vh;

                overflow-y: auto;
            }

            .nav-voice-description {

                color: var(--muted);

                font-size: .8rem;

                line-height: 1.6;

                margin-bottom: 14px;
            }

            .nav-voice-orb {

                display: grid;

                place-items: center;

                width: 62px;

                height: 62px;

                margin: 8px auto 18px;

                border-radius: 50%;

                background: #13834b;

                color: white;

                font-size: 26px;
            }

            #janHandsFree[data-active="true"]
            .nav-voice-orb {

                animation: navVoicePulse 1.5s
                    ease-in-out infinite;
            }

            @keyframes navVoicePulse {

                0%,100% {

                    box-shadow:
                        0 0 0 0 #13834b44;
                }

                50% {

                    box-shadow:
                        0 0 0 13px #13834b00;
                }
            }

            .nav-voice-label {

                display: block;

                font-size: .8rem;

                font-weight: 600;

                margin: 10px 0 7px;
            }

            #janHandsFree select,

            #janHandsFree input {

                width: 100%;

                padding: 11px;

                border: 1px solid var(--border);

                border-radius: 8px;

                background: var(--background);

                color: var(--text);

                font-size: .85rem;
            }

            .nav-voice-buttons {

                display: flex;

                gap: 8px;

                margin: 14px 0;
            }

            .nav-voice-buttons button {

                flex: 1;

                font-size: .8rem;
            }

            .nav-voice-status {

                padding: 10px;

                border-radius: 8px;

                background: var(--background);

                font-size: .8rem;

                line-height: 1.6;

                overflow-wrap: anywhere;
            }

            .nav-voice-status[data-state="listening"] {

                color: var(--green);
            }

            .nav-voice-status[data-state="error"] {

                color: #dc4545;
            }

            .nav-voice-heard {

                font-size: .8rem;

                color: var(--muted);

                margin: 12px 0;

                overflow-wrap: anywhere;
            }

            .nav-command-help {

                border-top: 1px solid var(--border);

                padding-top: 12px;

                margin-top: 15px;
            }

            .nav-command-help summary {

                cursor: pointer;

                font-size: .8rem;

                font-weight: 700;
            }

            .nav-command-help ul {

                padding-left: 20px;

                margin-top: 10px;

                font-size: .78rem;

                line-height: 1.9;

                color: var(--muted);
            }

            .nav-command-test {

                display: flex;

                gap: 7px;

                margin-top: 10px;
            }

            .nav-command-test input {

                flex: 1;

                min-width: 0;
            }

            .nav-command-test button {

                font-size: .75rem;
            }

            @media(max-width: 600px) {

                #janHandsFree {

                    bottom: 12px;

                    left: 12px;

                    width: 170px;
                }

                #janHandsFree:has(> details[open]) {

                    width: calc(100vw - 24px);

                    bottom: 65px;
                }

                #janHandsFree > details > summary {

                    font-size: .75rem;

                    padding: 13px;
                }
            }

            @media(prefers-reduced-motion: reduce) {

                .nav-voice-orb {

                    animation: none !important;
                }
            }
        `;

        document.head.append(style);


        // ================= CREATE VOICE PANEL =================

        const panel = make("aside");

        panel.id = "janHandsFree";

        panel.dataset.active = "false";

        const details = make("details");

        details.open = false;

        const summary = make("summary");

        const body = make(
            "div",
            "nav-voice-body"
        );

        const orb = make(
            "div",
            "nav-voice-orb",
            "🎙"
        );

        const description = make(
            "p",
            "nav-voice-description"
        );

        const languageLabel = make(
            "label",
            "nav-voice-label"
        );

        languageLabel.htmlFor = "navVoiceLang";

        const languageSelect = make("select");

        languageSelect.id = "navVoiceLang";

        const languageOptions = [

            ["en", "English"],

            ["hi", "हिन्दी"],

            ["hinglish", "Hinglish"],

            ["bho", "भोजपुरी"],

            ["pa", "ਪੰਜਾਬੀ"],

            ["awa", "अवधी"],

            ["braj", "ब्रज भाषा"]
        ];

        languageOptions.forEach(([value, name]) => {

            languageSelect.add(
                new Option(name, value)
            );
        });

        const savedLanguage =
            localStorage.getItem("janNavigationLanguage");

        languageSelect.value =

            languageOptions.some(
                item => item[0] === savedLanguage
            )

                ? savedLanguage

                : language();

        const controls = make(
            "div",
            "nav-voice-buttons"
        );

        const startButton = button(

            "",

            "btn primary",

            startNavigation
        );

        startButton.id = "navActivate";

        const stopButton = button(

            "",

            "btn secondary",

            () => stopNavigation()
        );

        stopButton.id = "navStop";

        stopButton.disabled = true;

        controls.append(
            startButton,
            stopButton
        );

        const status = make(
            "p",
            "nav-voice-status"
        );

        status.id = "navStatus";

        status.setAttribute("role", "status");

        status.setAttribute("aria-live", "polite");

        const heard = make(
            "p",
            "nav-voice-heard"
        );

        heard.id = "navHeard";

        const help = make(
            "details",
            "nav-command-help"
        );

        const helpTitle = make("summary");

        const commandList = make("ul");

        help.append(
            helpTitle,
            commandList
        );

        const testLabel = make(
            "label",
            "nav-voice-label"
        );

        testLabel.htmlFor = "navTestInput";

        const testRow = make(
            "div",
            "nav-command-test"
        );

        const testInput = make("input");

        testInput.id = "navTestInput";

        testInput.type = "text";

        testInput.autocomplete = "off";

        const testButton = button(

            "",

            "btn secondary",

            () => executeCommand(
                testInput.value
            )
        );

        testButton.id = "navTestButton";

        testRow.append(
            testInput,
            testButton
        );

        body.append(

            orb,

            description,

            languageLabel,

            languageSelect,

            controls,

            status,

            heard,

            help,

            testLabel,

            testRow
        );

        details.append(
            summary,
            body
        );

        panel.append(details);

        document.body.append(panel);


        // ================= STATUS =================

        function setStatus(message, state = "idle") {

            status.textContent = message;

            status.dataset.state = state;

            console.log(
                "VOICE NAVIGATION:",
                message
            );
        }

        function updateButtons() {

            startButton.disabled = active;

            stopButton.disabled = !active;

            languageSelect.disabled = active;

            panel.dataset.active = String(active);
        }


        // ================= SCROLL TO SECTION =================

        function openSection(id) {

            const target = $(id);

            if (!target) {

                setStatus(

                    t(

                        "Section unavailable.",

                        "सेक्शन उपलब्ध नहीं है।"
                    ),

                    "error"
                );

                return false;
            }

            target.scrollIntoView({

                behavior: window.matchMedia(

                    "(prefers-reduced-motion: reduce)"

                ).matches ? "auto" : "smooth",

                block: "start"
            });

            return true;
        }


        // ================= COMMAND DICTIONARY =================

        const commands = [

            {

                target: "home",

                en: "Opening homepage",

                hi: "होम पेज खोल रहा हूँ",

                aliases: [

                    "home",

                    "go home",

                    "open home",

                    "homepage",

                    "होम",

                    "होम खोलो",

                    "मुख्य पृष्ठ",

                    "घर चलो",

                    "होम पेज खोलो",

                    "ਮੁੱਖ ਪੰਨਾ"
                ]
            },

            {

                target: "janFullCatalog",

                en: "Opening government schemes",

                hi: "सरकारी योजनाएँ खोल रहा हूँ",

                aliases: [

                    "schemes",

                    "open schemes",

                    "show schemes",

                    "all schemes",

                    "government schemes",

                    "योजना",

                    "योजनाएं",

                    "योजनाएँ",

                    "योजना दिखाओ",

                    "योजनाएं दिखाओ",

                    "सरकारी योजना",

                    "सरकारी योजनाएं दिखाओ",

                    "योजना खोलो",

                    "ਯੋਜਨਾਵਾਂ"
                ]
            },

            {

                target: "eligibility",

                en: "Opening eligibility checker",

                hi: "पात्रता जाँच खोल रहा हूँ",

                aliases: [

                    "eligibility",

                    "check eligibility",

                    "open eligibility",

                    "eligibility checker",

                    "पात्रता",

                    "पात्रता जांचो",

                    "पात्रता जाँच",

                    "योग्यता जांचो",

                    "मैं पात्र हूं",

                    "ਯੋਗਤਾ"
                ]
            },

            {

                target: "familyRecommendation",

                en: "Opening family recommendations",

                hi: "परिवार योजना सुझाव खोल रहा हूँ",

                aliases: [

                    "family",

                    "family id",

                    "open family",

                    "family recommendations",

                    "recommendations",

                    "परिवार",

                    "परिवार आईडी",

                    "परिवार की योजना",

                    "परिवार सुझाव",

                    "ਪਰਿਵਾਰ"
                ]
            },

            {

                target: "applicationAssistant",

                en: "Opening application assistant",

                hi: "आवेदन सहायक खोल रहा हूँ",

                aliases: [

                    "apply",

                    "application",

                    "open application",

                    "application assistant",

                    "apply for scheme",

                    "आवेदन",

                    "आवेदन करो",

                    "आवेदन खोलो",

                    "योजना आवेदन",

                    "फॉर्म खोलो",

                    "ਅਰਜ਼ੀ"
                ]
            },

            {

                target: "applicationTracking",

                en: "Opening application tracking",

                hi: "आवेदन ट्रैकिंग खोल रहा हूँ",

                aliases: [

                    "tracking",

                    "track application",

                    "application status",

                    "open tracking",

                    "आवेदन स्थिति",

                    "आवेदन ट्रैक करो",

                    "आवेदन की स्थिति",

                    "स्टेटस दिखाओ",

                    "ਅਰਜ਼ੀ ਦੀ ਸਥਿਤੀ"
                ]
            },

            {

                target: "documents",

                en: "Opening document checklist",

                hi: "दस्तावेज सूची खोल रहा हूँ",

                aliases: [

                    "documents",

                    "document checklist",

                    "show documents",

                    "open documents",

                    "दस्तावेज",

                    "दस्तावेज दिखाओ",

                    "कागज दिखाओ",

                    "जरूरी कागजात",

                    "ਦਸਤਾਵੇਜ਼"
                ]
            },

            {

                target: "chatbot",

                en: "Opening AI chatbot",

                hi: "AI चैटबॉट खोल रहा हूँ",

                aliases: [

                    "chatbot",

                    "open chatbot",

                    "open chat",

                    "ai chatbot",

                    "चैटबॉट",

                    "चैट खोलो",

                    "सहायक खोलो",

                    "ਏ ਆਈ ਚੈਟ"
                ]
            },

            {

                target: "citizenDashboard",

                en: "Opening citizen dashboard",

                hi: "नागरिक डैशबोर्ड खोल रहा हूँ",

                aliases: [

                    "dashboard",

                    "open dashboard",

                    "citizen dashboard",

                    "डैशबोर्ड",

                    "डैशबोर्ड खोलो",

                    "नागरिक डैशबोर्ड"
                ]
            },

            {

                target: "official",

                en: "Opening official portals",

                hi: "आधिकारिक पोर्टल खोल रहा हूँ",

                aliases: [

                    "official websites",

                    "official portals",

                    "government portals",

                    "सरकारी वेबसाइट",

                    "आधिकारिक पोर्टल"
                ]
            }
        ];


        // ================= LANGUAGE SWITCHING =================

        function changeLanguage(target) {

            if (language() !== target) {

                $("languageToggle")?.click();
            }

            setStatus(

                target === "hi"

                    ? "हिन्दी भाषा चुनी गई।"

                    : "English language selected."
            );
        }


        // ================= THEME SWITCHING =================

        function changeTheme(target) {

            const dark =
                document.body.classList.contains("dark");

            if (

                (target === "dark" && !dark)

                || (target === "light" && dark)

            ) {

                $("themeToggle")?.click();
            }

            setStatus(

                t(

                    target + " mode selected.",

                    target === "dark"

                        ? "डार्क मोड चालू।"

                        : "लाइट मोड चालू।"
                )
            );
        }


        // ================= SCHEME SEARCH =================

        function searchSchemes(query) {

            const value = String(query || "").trim();

            if (!value) {

                setStatus(

                    t(

                        "Say the scheme name after Search.",

                        "खोजें के बाद योजना का नाम बोलें।"
                    )
                );

                return;
            }

            if (window.JanCatalog?.search) {

                window.JanCatalog.search(value);

            } else {

                const input =

                    $("janCatalogSearch")

                    || $("schemeSearch");

                if (input) {

                    input.value = value;

                    input.dispatchEvent(

                        new Event("input", {

                            bubbles: true
                        })
                    );
                }

                openSection("janFullCatalog");
            }

            setStatus(

                t(

                    "Searching schemes: ",

                    "योजना खोज रहा हूँ: "

                ) + value
            );
        }


        // ================= TRACK LATEST APPLICATION =================

        function trackLatest() {

            const id = sessionStorage.getItem(

                "janLastApplicationId"
            );

            openSection("applicationTracking");

            if (!id) {

                setStatus(

                    t(

                        "No recent application ID found.",

                        "हाल की आवेदन आईडी नहीं मिली।"
                    )
                );

                return;
            }

            if (window.JanTracking?.track) {

                window.JanTracking.track(id);

            } else {

                const input = $("janTrackId");

                if (input) input.value = id;

                $("janTrackButton")?.click();
            }

            setStatus(

                t(

                    "Tracking latest demo application.",

                    "नवीनतम डेमो आवेदन ट्रैक कर रहा हूँ।"
                )
            );
        }


        // ================= OPEN DEMO RECEIPT =================

        function openReceipt() {

            const id = sessionStorage.getItem(

                "janLastApplicationId"
            );

            if (

                !id

                || !/^[A-Za-z0-9_-]{1,128}$/.test(id)

            ) {

                setStatus(

                    t(

                        "No valid recent application found.",

                        "कोई सही हाल का आवेदन नहीं मिला।"
                    )
                );

                return;
            }

            stopNavigation();

            window.location.assign(

                API

                + "/api/demo-receipts/"

                + encodeURIComponent(id)
            );
        }


        // ================= EXECUTE VOICE COMMAND =================

        function executeCommand(raw) {

            const command = normalize(raw);

            if (!command) return false;

            heard.textContent =

                t("You said: ", "आपने कहा: ")

                + raw;

            const now = Date.now();

            if (

                command === lastCommand

                && now - lastCommandTime < 1800

            ) {

                return false;
            }

            lastCommand = command;

            lastCommandTime = now;


            // STOP COMMAND

            if ([

                "stop",

                "stop listening",

                "stop navigation",

                "stop voice",

                "बंद करो",

                "सुनना बंद करो",

                "रुक जाओ",

                "बस करो",

                "ਬੰਦ ਕਰੋ"

            ].includes(command)) {

                stopNavigation();

                return true;
            }


            // LANGUAGE COMMANDS

            if ([

                "hindi",

                "switch to hindi",

                "change language to hindi",

                "हिंदी",

                "हिन्दी",

                "हिंदी में करो",

                "हिंदी भाषा",

                "हिंदी में दिखाओ"

            ].includes(command)) {

                changeLanguage("hi");

                return true;
            }

            if ([

                "english",

                "switch to english",

                "change language to english",

                "अंग्रेजी",

                "इंग्लिश",

                "इंग्लिश में करो"

            ].includes(command)) {

                changeLanguage("en");

                return true;
            }


            // THEME COMMANDS

            if ([

                "dark mode",

                "enable dark mode",

                "डार्क मोड",

                "डार्क मोड चालू करो"

            ].includes(command)) {

                changeTheme("dark");

                return true;
            }

            if ([

                "light mode",

                "enable light mode",

                "लाइट मोड",

                "लाइट मोड चालू करो"

            ].includes(command)) {

                changeTheme("light");

                return true;
            }


            // SCROLL COMMANDS

            if ([

                "scroll down",

                "go down",

                "नीचे जाओ",

                "नीचे करो"

            ].includes(command)) {

                window.scrollBy({

                    top: window.innerHeight * 0.75,

                    behavior: "smooth"
                });

                return true;
            }

            if ([

                "scroll up",

                "go up",

                "ऊपर जाओ",

                "ऊपर करो"

            ].includes(command)) {

                window.scrollBy({

                    top: -window.innerHeight * 0.75,

                    behavior: "smooth"
                });

                return true;
            }

            if ([

                "go to top",

                "scroll to top",

                "सबसे ऊपर जाओ"

            ].includes(command)) {

                window.scrollTo({

                    top: 0,

                    behavior: "smooth"
                });

                return true;
            }


            // SEARCH COMMANDS

            const searchPrefixes = [

                "search for ",

                "search scheme ",

                "search ",

                "find scheme ",

                "find ",

                "योजना खोजो ",

                "खोजो ",

                "सर्च करो ",

                "सर्च "

            ];

            const prefix = searchPrefixes.find(

                item => command.startsWith(item)
            );

            if (prefix) {

                searchSchemes(

                    command.slice(prefix.length)
                );

                return true;
            }

            if (command.endsWith(" खोजो")) {

                searchSchemes(

                    command.slice(0, -5).trim()
                );

                return true;
            }


            // LOAD DEMO FAMILY

            if ([

                "load demo family",

                "use demo family",

                "demo family",

                "डेमो परिवार",

                "डेमो परिवार खोलो"

            ].includes(command)) {

                openSection("familyRecommendation");

                const input = $("janFamilyId");

                if (input) {

                    input.value = "DEMO-FAM-001";
                }

                $("janDemoButton")?.click();

                setStatus(

                    t(

                        "Loading demo family.",

                        "डेमो परिवार लोड कर रहा हूँ।"
                    )
                );

                return true;
            }


            // APPLICATION TRACKING

            if ([

                "track latest application",

                "track my application",

                "latest application",

                "मेरा आवेदन ट्रैक करो",

                "नवीनतम आवेदन दिखाओ"

            ].includes(command)) {

                trackLatest();

                return true;
            }


            // APPLICATION HISTORY

            if ([

                "application history",

                "show application history",

                "open history",

                "आवेदन इतिहास",

                "आवेदन इतिहास दिखाओ"

            ].includes(command)) {

                openSection("applicationTracking");

                $("janHistoryButton")?.click();

                return true;
            }


            // RECEIPT

            if ([

                "open receipt",

                "show receipt",

                "application receipt",

                "रसीद खोलो",

                "रसीद दिखाओ"

            ].includes(command)) {

                openReceipt();

                return true;
            }


            // LIVE AI PANEL

            if ([

                "open live ai",

                "open live voice",

                "talk to ai",

                "लाइव एआई खोलो",

                "एआई से बात करो"

            ].includes(command)) {

                stopNavigation();

                details.open = false;

                const liveDetails = $("liveVoiceDetails");

                if (liveDetails) {

                    liveDetails.open = true;

                    $("liveVoiceStart")?.focus();

                } else {

                    window.location.href = "live_voice.html";
                }

                return true;
            }


            // CLOSE SCHEME POPUP

            if ([

                "close details",

                "close popup",

                "विवरण बंद करो",

                "पॉपअप बंद करो"

            ].includes(command)) {

                const modal = $("schemeModal");

                if (modal?.open) {

                    modal.close();
                }

                window.speechSynthesis?.cancel();

                return true;
            }


            // WEBSITE NAVIGATION

            const match = commands.find(item =>

                item.aliases.some(alias =>

                    normalize(alias) === command
                )
            );

            if (match) {

                const success = openSection(match.target);

                if (success) {

                    setStatus(

                        t(match.en, match.hi)
                    );
                }

                return success;
            }


            // UNKNOWN COMMAND

            setStatus(

                t(

                    "Command not recognized. Open the command guide for examples.",

                    "कमांड समझ नहीं आई। उदाहरण के लिए कमांड गाइड देखें।"
                ),

                "error"
            );

            return false;
        }


        // ================= RECOGNITION LANGUAGE =================

        function recognitionLanguage() {

            const languages = {

                en: "en-IN",

                hi: "hi-IN",

                hinglish: "hi-IN",

                bho: "hi-IN",

                pa: "pa-IN",

                awa: "hi-IN",

                braj: "hi-IN"
            };

            return languages[languageSelect.value]

                || "hi-IN";
        }


        // ================= STOP NAVIGATION =================

        function stopNavigation(message = null) {

            generation++;

            active = false;

            listening = false;

            clearTimeout(restartTimer);

            restartTimer = null;

            if (recognition) {

                const oldRecognition = recognition;

                recognition = null;

                oldRecognition.onend = null;

                oldRecognition.onresult = null;

                oldRecognition.onerror = null;

                try {

                    oldRecognition.abort();

                } catch {}
            }

            updateButtons();

            setStatus(

                message || t(

                    "Voice navigation is stopped.",

                    "वॉइस नेविगेशन बंद है।"
                )
            );
        }


        // ================= SPEECH RECOGNITION =================

        function beginRecognition(token) {

            if (

                !active

                || token !== generation

                || document.hidden

            ) {

                return;
            }

            const engine = new Recognition();

            recognition = engine;

            engine.lang = recognitionLanguage();

            engine.continuous = true;

            engine.interimResults = true;

            engine.maxAlternatives = 1;

            engine.onstart = () => {

                if (token !== generation) return;

                listening = true;

                setStatus(

                    t(

                        "Listening... Say a navigation command.",

                        "सुन रहा हूँ... कोई कमांड बोलिए।"
                    ),

                    "listening"
                );
            };

            engine.onresult = event => {

                if (

                    token !== generation

                    || !active

                ) {

                    return;
                }

                if (

                    window.speechSynthesis?.speaking

                    || window.JanLiveVoice?.isActive?.()

                ) {

                    return;
                }

                for (

                    let i = event.resultIndex;

                    i < event.results.length;

                    i++

                ) {

                    const result = event.results[i];

                    const transcript =

                        result[0]?.transcript || "";

                    heard.textContent =

                        t("You said: ", "आपने कहा: ")

                        + transcript;

                    if (result.isFinal) {

                        executeCommand(transcript);
                    }
                }
            };

            engine.onerror = event => {

                if (token !== generation) return;

                console.error(

                    "VOICE RECOGNITION ERROR:",

                    event.error
                );

                if ([

                    "not-allowed",

                    "service-not-allowed",

                    "audio-capture",

                    "language-not-supported"

                ].includes(event.error)) {

                    stopNavigation(

                        t(

                            "Microphone or speech recognition unavailable. Check browser permissions and language support.",

                            "माइक्रोफोन या वॉइस पहचान उपलब्ध नहीं है। ब्राउज़र अनुमति और भाषा समर्थन जाँचें।"
                        )
                    );

                    status.dataset.state = "error";

                } else if (event.error === "network") {

                    stopNavigation(

                        t(

                            "Speech recognition network error. Try again.",

                            "वॉइस पहचान नेटवर्क त्रुटि। पुनः प्रयास करें।"
                        )
                    );

                    status.dataset.state = "error";
                }
            };

            engine.onend = () => {

                if (token !== generation) return;

                listening = false;

                recognition = null;

                if (

                    active

                    && !document.hidden

                    && !window.JanLiveVoice?.isActive?.()

                ) {

                    restartTimer = setTimeout(

                        () => beginRecognition(token),

                        900
                    );

                } else {

                    stopNavigation();
                }
            };

            try {

                engine.start();

            } catch (error) {

                console.error(

                    "VOICE START ERROR:",

                    error
                );

                stopNavigation(

                    t(

                        "Unable to start microphone.",

                        "माइक्रोफोन शुरू नहीं हुआ।"
                    )
                );

                status.dataset.state = "error";
            }
        }


        // ================= START NAVIGATION =================

        function startNavigation() {

            if (active) return;

            if (!Recognition) {

                setStatus(

                    t(

                        "Speech recognition is unavailable. Try Google Chrome or use the command test box.",

                        "वॉइस पहचान उपलब्ध नहीं है। Google Chrome या कमांड टेस्ट बॉक्स उपयोग करें।"
                    ),

                    "error"
                );

                return;
            }

            if (!window.isSecureContext) {

                setStatus(

                    t(

                        "Microphone requires HTTPS or localhost.",

                        "माइक्रोफोन के लिए HTTPS या localhost आवश्यक है।"
                    ),

                    "error"
                );

                return;
            }

            if (window.JanLiveVoice?.isActive?.()) {

                setStatus(

                    t(

                        "Stop Live AI before starting Voice Navigation.",

                        "वॉइस नेविगेशन शुरू करने से पहले Live AI बंद करें।"
                    ),

                    "error"
                );

                return;
            }

            window.speechSynthesis?.cancel();

            window.JanSahayak?.stopSpeech?.();

            window.JanSahayak?.stopMicrophone?.();

            const liveDetails = $("liveVoiceDetails");

            if (liveDetails) {

                liveDetails.open = false;
            }

            active = true;

            const token = ++generation;

            updateButtons();

            setStatus(

                t(

                    "Starting microphone...",

                    "माइक्रोफोन शुरू हो रहा है..."
                )
            );

            beginRecognition(token);
        }


        // ================= LANGUAGE UI =================

        function updateLanguage() {

            summary.textContent = t(

                "🎙 Smart Voice Navigation",

                "🎙 स्मार्ट वॉइस नेविगेशन"
            );

            description.textContent = t(

                "Activate the microphone and navigate the website using simple voice commands.",

                "माइक्रोफोन चालू करें और बोलकर वेबसाइट चलाएँ।"
            );

            languageLabel.textContent = t(

                "Recognition Language",

                "वॉइस पहचान भाषा"
            );

            startButton.textContent = t(

                "Activate",

                "चालू करें"
            );

            stopButton.textContent = t(

                "Stop",

                "बंद करें"
            );

            helpTitle.textContent = t(

                "View Voice Commands",

                "वॉइस कमांड देखें"
            );

            testLabel.textContent = t(

                "Test Command Without Microphone",

                "बिना माइक्रोफोन कमांड जाँचें"
            );

            testInput.placeholder = t(

                "Example: Open schemes",

                "उदाहरण: योजना दिखाओ"
            );

            testButton.textContent = t(

                "Run",

                "चलाएँ"
            );

            commandList.replaceChildren();

            const examples = [

                t("Open home", "होम खोलो"),

                t("Open schemes", "योजना दिखाओ"),

                t("Search PM Kisan", "खोजो पीएम किसान"),

                t("Check eligibility", "पात्रता जांचो"),

                t("Load demo family", "डेमो परिवार खोलो"),

                t("Open application", "आवेदन खोलो"),

                t("Track latest application", "मेरा आवेदन ट्रैक करो"),

                t("Application history", "आवेदन इतिहास"),

                t("Open receipt", "रसीद खोलो"),

                t("Show documents", "दस्तावेज दिखाओ"),

                t("Open dashboard", "डैशबोर्ड खोलो"),

                t("Open chatbot", "चैट खोलो"),

                t("Open live AI", "लाइव एआई खोलो"),

                t("Switch to Hindi", "हिंदी में करो"),

                t("Switch to English", "इंग्लिश में करो"),

                t("Dark mode", "डार्क मोड"),

                t("Light mode", "लाइट मोड"),

                t("Scroll down", "नीचे जाओ"),

                t("Stop listening", "सुनना बंद करो")
            ];

            examples.forEach(example => {

                commandList.append(

                    make("li", "", example)
                );
            });

            if (!active) {

                setStatus(

                    t(

                        "Ready. Activate voice navigation.",

                        "तैयार। वॉइस नेविगेशन चालू करें।"
                    )
                );
            }
        }


        // ================= MICROPHONE CONFLICT PREVENTION =================

        document.addEventListener(

            "click",

            event => {

                const target = event.target.closest?.(

                    "#liveVoiceStart, #voiceButton"
                );

                if (target && active) {

                    stopNavigation();
                }
            },

            true
        );

        window.addEventListener(

            "jan:livevoicestart",

            () => {

                if (active) {

                    stopNavigation();
                }
            }
        );

        details.addEventListener(

            "toggle",

            () => {

                if (!details.open && active) {

                    stopNavigation();
                }
            }
        );


        // ================= OTHER EVENTS =================

        languageSelect.addEventListener(

            "change",

            () => {

                localStorage.setItem(

                    "janNavigationLanguage",

                    languageSelect.value
                );
            }
        );

        testInput.addEventListener(

            "keydown",

            event => {

                if (event.key === "Enter") {

                    event.preventDefault();

                    executeCommand(

                        testInput.value
                    );
                }
            }
        );

        window.addEventListener(

            "jan:languagechange",

            updateLanguage
        );

        document.addEventListener(

            "visibilitychange",

            () => {

                if (document.hidden && active) {

                    stopNavigation();
                }
            }
        );

        window.addEventListener(

            "pagehide",

            () => stopNavigation()
        );


        // ================= PUBLIC INTERFACE =================

        window.JanVoiceNavigation = {

            start: startNavigation,

            stop: stopNavigation,

            execute: executeCommand,

            isActive: () => active,

            isListening: () => listening,

            open: () => {

                details.open = true;
            }
        };


        // ================= INITIALIZATION =================

        updateLanguage();

        updateButtons();

        console.log(

            "JANSAHAYAK SMART VOICE NAVIGATION READY"
        );
    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            initializeVoiceNavigation
        );

    } else {

        initializeVoiceNavigation();
    }

})();