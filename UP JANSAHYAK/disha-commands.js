/* ==========================================
   UP JANSAHAYAK - DISHA AI
   SEVEN LANGUAGE SMART ACTION CONTROLLER
========================================== */

(() => {

    "use strict";

    if (window.DishaCommands) return;

    const $ = id => document.getElementById(id);

    const languages = {

        en: ["English", "en-IN"],
        hi: ["हिन्दी", "hi-IN"],
        hinglish: ["Hinglish", "hi-IN"],
        bho: ["भोजपुरी", "hi-IN"],
        pa: ["ਪੰਜਾਬੀ", "pa-IN"],
        awa: ["अवधी", "hi-IN"],
        braj: ["ब्रज भाषा", "hi-IN"]

    };

    let currentLanguage =
        localStorage.getItem("janNavigationLanguage")
        || "en";

    if (!languages[currentLanguage]) {

        currentLanguage = "en";
    }

    let lastScheme = null;
    let recognition = null;

    const t = (en, hi) =>

        ["en", "hinglish"].includes(currentLanguage)

            ? en : hi;

    const locale = () =>

        languages[currentLanguage][1];

    const behavior = () =>

        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches ? "auto" : "smooth";


    // ================= TEXT NORMALIZATION =================

    function normalize(value) {

        return String(value ?? "")

            .normalize("NFKC")

            .toLowerCase()

            .replace(/[^\p{L}\p{M}\p{N}]+/gu, " ")

            .replace(
                /प्रधान मंत्री|प्रधानमंत्री|पी एम|पीएम|p m|pradhan mantri|ਪ੍ਰਧਾਨ ਮੰਤਰੀ|ਪੀਐਮ/g,
                "pm"
            )

            .replace(/किसान|ਕਿਸਾਨ|kisaan/g, "kisan")

            .replace(/सम्मान निधि|ਸਨਮਾਨ ਨਿਧੀ/g,
                "samman nidhi")

            .replace(/योजना|योजनाएं|ਯੋਜਨਾ|yojna/g,
                "yojana")

            .replace(/आयुष्मान|ਆਯੁਸ਼ਮਾਨ|ਆਯੁਸ਼ਮਾਨ/g,
                "ayushman")

            .replace(/भारत|ਭਾਰਤ/g, "bharat")

            .replace(/उज्ज्वला|ਉੱਜਵਲਾ/g, "ujjwala")

            .replace(/आवास|ਆਵਾਸ/g, "awas")

            .replace(/छात्रवृत्ति|ਵਜ਼ੀਫ਼ਾ/g,
                "scholarship")

            .replace(/कन्या सुमंगला/g,
                "kanya sumangala")

            .replace(/टैबलेट|ਟੈਬਲੇਟ/g, "tablet")

            .replace(/स्मार्टफोन/g, "smartphone")

            .replace(/पोर्टल|ਪੋਰਟਲ/g, "portal")

            .replace(/वेबसाइट|ਵੈੱਬਸਾਈਟ|ਵੈਬਸਾਈਟ/g,
                "website")

            .replace(/ऑफिशियल|ਆਫੀਸ਼ੀਅਲ/g, "official")

            .replace(/ओपन|ਓਪਨ/g, "open")

            .replace(/\s+/g, " ")

            .trim();
    }


    // ================= GET ALL BACKEND SCHEMES =================

    function getSchemes() {

        const catalog =
            window.JanCatalog?.getRecords?.();

        if (catalog?.length) {

            return catalog;
        }

        return window.JanSchemes?.getRecords?.()
            || [];
    }

    function schemeName(scheme) {

        return window.JanSchemes
            ?.schemeName?.(scheme)

            || scheme.name

            || scheme.scheme_name

            || "Government Scheme";
    }

    function schemeNames(scheme) {

        const aliases = Array.isArray(scheme.aliases)

            ? scheme.aliases

            : String(scheme.aliases || "")
                .split(/[,;|]/);

        return [

            scheme.name,

            scheme.name_hindi,

            scheme.name_hi,

            scheme.scheme_name,

            scheme.scheme_name_hindi,

            scheme.scheme_name_hi,

            scheme.scheme_id,

            scheme.id,

            ...aliases

        ].filter(Boolean).map(normalize);
    }


    // ================= SCHEME SEARCH ENGINE =================

    function findSchemes(query) {

        const q = normalize(query);

        if (!q) return [];

        const records = getSchemes();

        const exact = records.filter(scheme =>

            schemeNames(scheme).includes(q)

        );

        if (exact.length) return exact;

        if (/^pm kisan( yojana)?$/.test(q)) {

            const matches = records.filter(scheme =>

                schemeNames(scheme).some(name =>

                    /kisan samman nidhi/.test(name)

                )
            );

            if (matches.length) return matches;
        }

        const special = [

            [/^pm awas( yojana)?$/, /pm awas|awas yojana/],

            [/^ayushman( bharat)?$/, /ayushman bharat/],

            [/^pm ujjwala( yojana)?$/, /ujjwala/],

            [/^(free )?(tablet|smartphone)( yojana)?$/,
                /tablet|smartphone|digishakti|digi shakti/]

        ];

        for (const [request, target] of special) {

            if (request.test(q)) {

                const matches = records.filter(scheme =>

                    schemeNames(scheme).some(name =>

                        target.test(name)

                    )
                );

                if (matches.length) return matches;
            }
        }

        const words = q.split(" ").filter(Boolean);

        if (q.length < 3) return [];

        const results = records.map(scheme => {

            const names = schemeNames(scheme);

            let score = 0;

            names.forEach(name => {

                if (name === q) {

                    score = Math.max(score, 100);

                } else if (
                    (" " + name + " ")
                        .includes(" " + q + " ")
                ) {

                    score = Math.max(score, 80);

                } else if (

                    words.every(word =>

                        name.split(" ").includes(word)

                    )

                ) {

                    score = Math.max(score, 60);
                }

            });

            return { scheme, score };

        }).filter(item => item.score > 0);

        results.sort(
            (a, b) => b.score - a.score
        );

        if (!results.length) return [];

        return results.filter(item =>

            item.score === results[0].score

        ).map(item => item.scheme);
    }


    // ================= DISHA FLOATING PANEL =================

    const panel = document.createElement("div");

    panel.id = "dishaCommands";

    panel.style.cssText = `
        position:fixed;
        left:18px;
        bottom:18px;
        z-index:10000;
        background:#08743e;
        color:white;
        border-radius:16px;
        padding:9px;
        max-width:min(350px,calc(100vw - 36px));
        box-shadow:0 8px 30px #071c3340;
    `;

    panel.innerHTML = `

        <button id="dishaToggle"
                type="button"
                aria-expanded="false">

            🎙 Disha AI

        </button>

        <span id="dishaStatus"
              role="status"
              aria-live="polite"></span>

        <form id="dishaForm" hidden>

            <strong id="dishaHeading">
                Smart Website Assistant
            </strong>

            <select id="dishaLanguage"
                    aria-label="Disha language">
            </select>

            <button id="dishaMic"
                    type="button">

                🎤 Speak

            </button>

            <input id="dishaInput"
                   type="text"
                   maxlength="240"
                   autocomplete="off"
                   aria-label="Website command"
                   placeholder="Open PM Kisan">

            <button id="dishaRun"
                    type="submit">

                Go

            </button>

            <div id="dishaQuickCommands"></div>

            <div id="dishaResults"></div>

        </form>

    `;

    document.body.append(panel);

    const toggle = $("dishaToggle");

    const form = $("dishaForm");

    const languageSelect = $("dishaLanguage");

    const mic = $("dishaMic");

    const input = $("dishaInput");

    const status = $("dishaStatus");

    const results = $("dishaResults");

    const modal = $("schemeModal");


    // ================= PANEL DESIGN =================

    const style = document.createElement("style");

    style.textContent = `

        #janHandsFree {
            display:none !important;
        }

        #dishaCommands button {
            border:1px solid #ffffff35;
            border-radius:8px;
            padding:8px 11px;
            font:inherit;
            font-size:.8rem;
            font-weight:650;
            cursor:pointer;
        }

        #dishaToggle {
            background:white;
            color:#075a35;
        }

        #dishaStatus {
            display:block;
            font-size:.75rem;
            overflow-wrap:anywhere;
        }

        #dishaStatus:empty {
            display:none;
        }

        #dishaForm:not([hidden]) {
            display:flex;
            flex-direction:column;
            gap:9px;
            width:100%;
            padding:10px 3px 3px;
        }

        #dishaForm[hidden] {
            display:none !important;
        }

        #dishaForm select,
        #dishaForm input {
            width:100%;
            max-width:100%;
            min-width:0;
            padding:10px;
            color:var(--text);
            background:var(--surface);
            border:1px solid var(--border);
            border-radius:8px;
        }

        #dishaMic,
        #dishaRun {
            background:white;
            color:#075a35;
        }

        #dishaQuickCommands {
            display:grid;
            grid-template-columns:repeat(2,minmax(0,1fr));
            gap:6px;
        }

        #dishaQuickCommands button {
            background:#ffffff18;
            color:white;
            white-space:normal;
        }

        #dishaResults {
            display:grid;
            gap:7px;
            max-height:27vh;
            overflow-y:auto;
        }

        #dishaResults button,
        #dishaResults a {
            width:100%;
            background:white;
            color:#075a35;
            text-align:left;
        }

        #dishaPortal {
            margin:0 0 15px;
        }

        #schemeModal > #dishaCommands {
            position:sticky !important;
            top:0 !important;
            bottom:auto !important;
            left:auto !important;
            margin:0;
            max-width:100%;
            z-index:10;
        }

    `;

    document.head.append(style);


    // ================= PANEL POSITION =================

    function mount() {

        if (modal?.open) {

            if (panel.parentNode !== modal) {

                modal.prepend(panel);
            }

            panel.style.position = "sticky";

            panel.style.top = "0";

            panel.style.bottom = "auto";

        } else {

            if (panel.parentNode !== document.body) {

                document.body.append(panel);
            }

            panel.style.position = "fixed";

            panel.style.top = "auto";

            panel.style.bottom = "18px";

            panel.style.left = "18px";
        }
    }

    if (modal) {

        new MutationObserver(mount).observe(

            modal,

            {

                attributes: true,

                attributeFilter: ["open"]

            }
        );
    }


    // ================= STATUS AND CONTROLS =================

    function report(message = "") {

        status.textContent = message;
    }

    function expand(open) {

        form.hidden = !open;

        toggle.setAttribute(

            "aria-expanded",

            String(open)

        );
    }

    toggle.addEventListener("click", () => {

        expand(form.hidden);

    });

    function stopRecognition() {

        if (!recognition) return;

        const active = recognition;

        recognition = null;

        try {

            active.abort();

        } catch {

            // Already stopped.
        }

        languageSelect.disabled = false;

        mic.textContent = t(

            "🎤 Speak",

            "🎤 बोलें"

        );
    }


    // ================= LANGUAGE SUPPORT =================

    Object.entries(languages).forEach(([code, data]) => {

        languageSelect.add(

            new Option(data[0], code)

        );

    });

    function changeLanguage(code) {

        if (!languages[code]) return false;

        stopRecognition();

        currentLanguage = code;

        languageSelect.value = code;

        localStorage.setItem(

            "janNavigationLanguage",

            code

        );

        const nav = $("navVoiceLang");

        if (nav) {

            nav.value = code;
        }

        paint();

        return true;
    }

    languageSelect.addEventListener("change", () => {

        changeLanguage(languageSelect.value);

    });

    function paint() {

        $("dishaHeading").textContent = t(

            "Smart Website Assistant",

            "स्मार्ट वेबसाइट सहायक"

        );

        $("dishaRun").textContent = t(

            "Go",

            "चलाएँ"

        );

        mic.textContent = t(

            "🎤 Speak",

            "🎤 बोलें"

        );

        input.placeholder = t(

            "Open PM Kisan",

            "पीएम किसान खोलो"

        );

        const quick = $("dishaQuickCommands");

        quick.replaceChildren();

        const commands = [

            ["All Schemes", "सभी योजनाएँ", "all schemes"],

            ["Eligibility", "पात्रता जांचें", "check eligibility"],

            ["Dashboard", "डैशबोर्ड", "open dashboard"],

            ["Applications", "आवेदन", "open applications"],

            ["Tracking", "आवेदन स्थिति", "track application"],

            ["Documents", "दस्तावेज़", "document checklist"],

            ["Official Portal", "आधिकारिक पोर्टल", "open portal"],

            ["Close Popup", "पॉपअप बंद करें", "close popup"]

        ];

        commands.forEach(([en, hi, command]) => {

            const control = document.createElement("button");

            control.type = "button";

            control.textContent = t(en, hi);

            control.addEventListener("click", () => {

                run(command);

            });

            quick.append(control);

        });
    }


    // ================= CLOSE SCHEME MODAL =================

    function closeModal() {

        if (modal?.open) {

            modal.close();
        }

        mount();
    }


    // ================= GET SELECTED SCHEME =================

    function selectedScheme() {

        if (modal?.open) {

            const heading =

                $("schemeModalContent")

                    ?.querySelector("h2")

                    ?.textContent;

            if (heading) {

                const name = normalize(heading);

                const matched = getSchemes().filter(scheme =>

                    schemeNames(scheme).includes(name)

                    || normalize(schemeName(scheme)) === name

                );

                if (matched.length === 1) {

                    return matched[0];
                }

                if (lastScheme && matched.includes(lastScheme)) {

                    return lastScheme;
                }

                return null;
            }
        }

        return lastScheme;
    }


    // ================= OFFICIAL PORTAL SAFETY =================

    function getOfficialURL(scheme) {

        const addresses = [

            scheme.official_website,

            scheme.rural_website,

            scheme.source_url,

            scheme.official_url,

            scheme.website

        ];

        for (const address of addresses) {

            try {

                const url = new URL(address);

                const validHost =

                    /(?:^|\.)(gov|nic)\.in$/i
                        .test(url.hostname);

                if (

                    url.protocol === "https:"

                    && validHost

                    && !url.username

                    && !url.password

                    && !url.port

                ) {

                    return url.href;
                }

            } catch {

                // Ignore invalid links.
            }
        }

        return null;
    }


    // ================= OPEN OFFICIAL PORTAL =================

    function openPortal(scheme) {

        const url = getOfficialURL(scheme);

        if (!url) {

            report(t(

                "Verified government portal link unavailable.",

                "मान्य सरकारी पोर्टल लिंक उपलब्ध नहीं है।"

            ));

            return;
        }

        const content = $("schemeModalContent");

        $("dishaPortal")?.remove();

        const link = document.createElement("a");

        link.id = "dishaPortal";

        link.className = "btn primary";

        link.href = url;

        link.target = "_blank";

        link.rel = "noopener noreferrer";

        link.textContent = t(

            "Open Official Portal ↗",

            "आधिकारिक पोर्टल खोलें ↗"

        );

        content?.prepend(link);

        let tab = null;

        try {

            tab = window.open("about:blank", "_blank");

            if (tab) {

                tab.opener = null;

                tab.location.replace(url);
            }

        } catch {

            tab?.close();

            tab = null;
        }

        if (tab) {

            report(t(

                "Official portal opened.",

                "आधिकारिक पोर्टल खुल गया।"

            ));

        } else {

            report(t(

                "Tap the green portal button to open.",

                "पोर्टल खोलने के लिए हरा बटन दबाएँ।"

            ));
        }

        link.scrollIntoView({

            behavior: behavior(),

            block: "nearest"

        });
    }


    // ================= OPEN WEBSITE SECTION =================

    function openSection(id) {

        closeModal();

        expand(false);

        if (id === "home") {

            if (window.JanPageNavigation?.home) {

                window.JanPageNavigation.home();

            } else {

                window.scrollTo({

                    top: 0,

                    behavior: behavior()

                });
            }

            history.replaceState(null, "", "#home");

            return true;
        }

        if (id === "janFullCatalog") {

            if (window.JanCatalog?.search) {

                window.JanCatalog.search("");

                return true;
            }
        }

        if (window.JanPageNavigation?.open?.(id)) {

            history.replaceState(null, "", "#" + id);

            return true;
        }

        const target = $(id);

        if (!target) {

            report(t(

                "Section unavailable.",

                "सेक्शन उपलब्ध नहीं है।"

            ));

            return false;
        }

        target.hidden = false;

        target.scrollIntoView({

            behavior: behavior(),

            block: "start"

        });

        return true;
    }


    // ================= SCHEME ACTIONS =================

    function showScheme(scheme, action = "scheme") {

        const engine = window.JanSchemes;

        if (!engine?.openScheme) {

            report(t(

                "Scheme module unavailable.",

                "योजना मॉड्यूल उपलब्ध नहीं है।"

            ));

            return false;
        }

        lastScheme = scheme;

        results.replaceChildren();

        expand(false);

        report("");

        if (action === "apply") {

            if (typeof engine.applyForScheme !== "function") {

                report(t(

                    "Application module unavailable.",

                    "आवेदन मॉड्यूल उपलब्ध नहीं है।"

                ));

                return false;
            }

            engine.applyForScheme(scheme);

            openSection("applicationAssistant");

            return true;
        }

        engine.openScheme(scheme);

        mount();

        if (modal) modal.scrollTop = 0;

        if (action === "portal") {

            openPortal(scheme);

            return true;
        }

        if (action === "scheme") {

            return true;
        }

        const sections = {

            docs: /documents|दस्तावेज/i,

            benefits: /benefits|लाभ/i,

            eligible: /eligibility|पात्रता/i,

            steps: /how to apply|आवेदन प्रक्रिया/i,

            deadline: /deadline|अंतिम तिथि/i,

            help: /helpline|हेल्पलाइन/i

        };

        const pattern = sections[action];

        const heading = [

            ...($("schemeModalContent")

                ?.querySelectorAll("h3, h4") || [])

        ].find(item =>

            pattern?.test(item.textContent)

        );

        if (heading) {

            heading.scrollIntoView({

                behavior: behavior(),

                block: "center"

            });

            heading.animate(

                [

                    { backgroundColor: "#ffd78d" },

                    { backgroundColor: "transparent" }

                ],

                {

                    duration: 1400

                }

            );

        } else {

            report(t(

                "Requested information unavailable.",

                "मांगी गई जानकारी उपलब्ध नहीं है।"

            ));
        }

        return true;
    }


    // ================= MULTIPLE SCHEME RESULTS =================

    function showChoices(matches, action) {

        closeModal();

        lastScheme = null;

        expand(true);

        report(t(

            "Choose the correct scheme:",

            "सही योजना चुनें:"

        ));

        results.replaceChildren();

        matches.forEach(scheme => {

            const control = document.createElement("button");

            control.type = "button";

            control.textContent = schemeName(scheme);

            control.addEventListener("click", () => {

                showScheme(scheme, action);

            });

            results.append(control);

        });
    }


    // ================= WEBSITE COMMAND DICTIONARY =================

    const routeDefinitions = [

        [
            "home",

            [
                "home", "homepage", "main page",
                "होम", "मुख्य पेज", "ਘਰ", "ਮੁੱਖ ਪੰਨਾ"
            ]
        ],

        [
            "janFullCatalog",

            [
                "schemes", "all schemes",
                "all government schemes", "view all",
                "all yojana", "सभी योजनाएँ",
                "सभी योजनाएं", "सारी योजनाएं",
                "सभी सरकारी योजनाएँ",
                "सभी सरकारी योजनाएं",
                "सब योजना", "ऑल स्कीम्स",
                "ਸਾਰੀਆਂ ਯੋਜਨਾਵਾਂ"
            ]
        ],

        [
            "featuredSchemes",

            [
                "featured schemes", "main schemes",
                "प्रमुख योजनाएँ", "मुख्य योजनाएं"
            ]
        ],

        [
            "popularSchemes",

            [
                "popular schemes",
                "लोकप्रिय योजनाएँ", "लोकप्रिय योजनाएं"
            ]
        ],

        [
            "eligibility",

            [
                "eligibility", "check eligibility",
                "eligibility checker", "पात्रता",
                "पात्रता जांचें", "पात्रता जांच",
                "पात्रता जाँचें", "पात्रता चेक",
                "ਯੋਗਤਾ"
            ]
        ],

        [
            "citizenDashboard",

            [
                "dashboard", "citizen dashboard",
                "profile", "my profile", "डैशबोर्ड",
                "मेरा प्रोफाइल", "नागरिक डैशबोर्ड",
                "ਡੈਸ਼ਬੋਰਡ"
            ]
        ],

        [
            "familyRecommendation",

            [
                "family services", "my schemes",
                "family recommendation",
                "family schemes", "मेरी योजनाएँ",
                "परिवार सेवाएँ", "परिवार योजना",
                "ਪਰਿਵਾਰ ਸੇਵਾਵਾਂ"
            ]
        ],

        [
            "applicationAssistant",

            [
                "application", "applications",
                "application assistant",
                "prepare application", "apply",
                "application form",
                "आवेदन", "अर्जी", "आवेदन फॉर्म",
                "ਅਰਜ਼ੀ"
            ]
        ],

        [
            "applicationTracking",

            [
                "tracking", "track application",
                "track my application",
                "application status",
                "आवेदन स्थिति", "आवेदन की स्थिति",
                "अर्जी की स्थिति", "ਅਰਜ਼ੀ ਦੀ ਸਥਿਤੀ"
            ]
        ],

        [
            "documents",

            [
                "documents", "document checklist",
                "checklist", "required documents",
                "दस्तावेज", "दस्तावेज़",
                "दस्तावेज सूची", "कागज",
                "ਦਸਤਾਵੇਜ਼"
            ]
        ],

        [
            "chatbot",

            [
                "chatbot", "ai assistant",
                "chat assistant", "chat",
                "चैटबॉट", "एआई सहायक",
                "चैट", "ਚੈਟ"
            ]
        ],

        [
            "official",

            [
                "official portals", "government portals",
                "आधिकारिक पोर्टल",
                "सरकारी पोर्टल"
            ]
        ]

    ];

    const routes = new Map();

    routeDefinitions.forEach(([id, phrases]) => {

        phrases.forEach(phrase => {

            routes.set(normalize(phrase), id);

        });

    });


    // ================= REMOVE COMMAND WORDS =================

    function cleanRoute(command) {

        return command

            .replace(

                /^(?:(?:please|open|show me|show|go to|navigate to|take me to|खोलो|दिखाओ|ਖੋਲ੍ਹੋ)\s+)+/u,

                ""

            )

            .replace(

                /\s+(?:खोलो|खोलें|खोलिए|खोल|दिखाओ|दिखाएं|दिखाएँ|दिखाइए|दिखावा|खोला|खोल द|खोलौ|खोल दे|पर जाओ|जांचो|जाँचो|करो|करें|kholo|dikhao|karo|ਖੋਲ੍ਹੋ|ਖੋਲੋ|ਦਿਖਾਓ)$/u,

                ""

            )

            .trim();
    }


    // ================= MAIN COMMAND ENGINE =================

    function execute(raw, fromNavigation = false) {

        let q = normalize(raw)

            .replace(

                /^(?:hey disha|disha|दिशा)\s+/u,

                ""

            );

        if (!q) return false;

        results.replaceChildren();

        report("");


        // Close popup

        if (

            /^(close|close popup|close pop up|बंद करो|बंद करें|पॉपअप बंद करो|पॉपअप बंद करें|band karo|ਬੰਦ ਕਰੋ)$/u

                .test(q)

        ) {

            closeModal();

            expand(false);

            return true;
        }


        // Stop voice

        if (

            /^(stop|stop listening|stop voice|सुनना बंद करो|आवाज बंद करो|ਬੰਦ ਕਰੋ)$/u

                .test(q)

        ) {

            stopRecognition();

            window.speechSynthesis?.cancel();

            return true;
        }


        // Dark mode

        if (/dark mode|डार्क मोड|dark theme/u.test(q)) {

            if (!document.body.classList.contains("dark")) {

                $("themeToggle")?.click();
            }

            expand(false);

            return true;
        }


        // Light mode

        if (/light mode|लाइट मोड|light theme/u.test(q)) {

            if (document.body.classList.contains("dark")) {

                $("themeToggle")?.click();
            }

            expand(false);

            return true;
        }


        // Change website language

        if (

            /switch to hindi|change to hindi|हिंदी में|हिन्दी में/u

                .test(q)

        ) {

            if (localStorage.getItem("janLanguage") !== "hi") {

                $("languageToggle")?.click();
            }

            changeLanguage("hi");

            return true;
        }

        if (

            /switch to english|change to english|इंग्लिश में|अंग्रेजी में/u

                .test(q)

        ) {

            if (localStorage.getItem("janLanguage") === "hi") {

                $("languageToggle")?.click();
            }

            changeLanguage("en");

            return true;
        }


        // Font size

        if (/^(increase font size|increase text size|text size बढ़ाओ|अक्षर बड़े करो)$/u.test(q)) {

            $("fontIncrease")?.click();

            return true;
        }

        if (/^(decrease font size|decrease text size|अक्षर छोटे करो)$/u.test(q)) {

            $("fontDecrease")?.click();

            return true;
        }

        if (/^(reset font size|normal text size)$/u.test(q)) {

            $("fontReset")?.click();

            return true;
        }


        // Scroll down

        if (/^(scroll down|नीचे जाओ|नीचे करो|ਹੇਠਾਂ ਜਾਓ)$/u.test(q)) {

            if (modal?.open) {

                modal.scrollBy({

                    top: 500,

                    behavior: behavior()

                });

            } else {

                window.scrollBy({

                    top: window.innerHeight * 0.75,

                    behavior: behavior()

                });
            }

            return true;
        }


        // Scroll up

        if (/^(scroll up|ऊपर जाओ|ऊपर करो|ਉੱਪਰ ਜਾਓ)$/u.test(q)) {

            if (modal?.open) {

                modal.scrollBy({

                    top: -500,

                    behavior: behavior()

                });

            } else {

                window.scrollBy({

                    top: -window.innerHeight * 0.75,

                    behavior: behavior()

                });
            }

            return true;
        }


        // Login

        if (/^(open login|login|demo login|लॉगिन खोलो|लॉगिन)$/u.test(q)) {

            closeModal();

            expand(false);

            $("loginOpen")?.click();

            return true;
        }


        // Live conversation panel

        if (/^(open live ai|live ai|open voice assistant|लाइव एआई खोलो)$/u.test(q)) {

            closeModal();

            expand(false);

            stopRecognition();

            $("openLiveVoice")?.click();

            return true;
        }


        // Open regular website sections

        const route = cleanRoute(q);

        if (routes.has(route)) {

            return openSection(routes.get(route));
        }


        // Detect requested scheme action

        let action = "scheme";

        if (/portal|website|web site/u.test(q)) {

            action = "portal";

        } else if (/how to apply|application process|आवेदन प्रक्रिया/u.test(q)) {

            action = "steps";

        } else if (/apply|prepare application|आवेदन करो|आवेदन तैयार/u.test(q)) {

            action = "apply";

        } else if (/documents?|दस्तावेज|कागज|ਦਸਤਾਵੇਜ਼/u.test(q)) {

            action = "docs";

        } else if (/benefits?|लाभ|फायदे|ਫਾਇਦੇ/u.test(q)) {

            action = "benefits";

        } else if (/eligibility|पात्रता|ਯੋਗਤਾ/u.test(q)) {

            action = "eligible";

        } else if (/deadline|last date|अंतिम तिथि|आखिरी तारीख/u.test(q)) {

            action = "deadline";

        } else if (/helpline|हेल्पलाइन/u.test(q)) {

            action = "help";
        }


        // Remove action words to obtain scheme name

        const ignored = new Set(

            normalize(

                "open show showme me please with its this " +

                "the of for go to official website web site " +

                "portal link documents document required " +

                "benefits benefit eligibility scheme details " +

                "tell read how apply prepare application " +

                "process deadline last date helpline " +

                "खोलो खोल खोलें खोलिए दिखाओ दिखाएं दिखाएँ " +

                "बताओ बताइए इसकी इसका इसके इस की का के " +

                "साथ भी दो दें करो करें आधिकारिक जरूरी " +

                "दस्तावेज दस्तावेज़ कागज लाभ फायदे पात्रता " +

                "आवेदन प्रक्रिया अंतिम तिथि तारीख हेल्पलाइन " +

                "kholo dikhao batao iska iski iske ka ki " +

                "ke sath karo vid खोलौ खोला खोल द दिखावा " +

                "बतावा बताईं बतावौ खोल दे " +

                "ਖੋਲ੍ਹੋ ਖੋਲੋ ਦਿਖਾਓ ਇਸ ਦਾ ਦੀ ਨਾਲ ਦੱਸੋ " +

                "ਦਸਤਾਵੇਜ਼ ਫਾਇਦੇ ਯੋਗਤਾ ਅਰਜ਼ੀ"

            ).split(" ")

        );

        let key = q.split(" ")

            .filter(word => !ignored.has(word))

            .join(" ")

            .trim();

        if (key === "yojana") {

            key = "";
        }


        // Follow-up command:
        // Open its portal, show documents, etc.

        if (!key) {

            if (action === "scheme") {

                return false;
            }

            const scheme = selectedScheme();

            if (!scheme) {

                report(t(

                    "Open a scheme first.",

                    "पहले कोई योजना खोलें।"

                ));

                return false;
            }

            return showScheme(scheme, action);
        }


        // Search all available scheme records

        const matches = findSchemes(key);

        if (matches.length === 1) {

            return showScheme(matches[0], action);
        }

        if (matches.length > 1) {

            showChoices(matches, action);

            return true;
        }


        // Prevent recursive calls from voice_navigation.js

        if (fromNavigation) {

            return false;
        }


        // Search unmatched command in the complete catalog

        if (!getSchemes().length) {

            report(t(

                "Schemes are not loaded. Check the backend.",

                "योजनाएँ लोड नहीं हुई हैं। बैकएंड जांचें।"

            ));

            return false;
        }

        lastScheme = null;

        closeModal();

        window.JanCatalog?.search?.(key);

        report(t(

            "Search opened. Try the full scheme name.",

            "खोज खुल गई है। योजना का पूरा नाम बोलें।"

        ));

        return false;
    }


    // ================= RUN COMMAND =================

    function run(command, fromNavigation = false) {

        try {

            window.speechSynthesis?.cancel();

            return execute(command, fromNavigation);

        } catch (error) {

            console.error("DISHA ERROR:", error);

            report(t(

                "Unable to complete command.",

                "कमांड पूरा नहीं हो सका।"

            ));

            return false;
        }
    }


    // ================= TEXT COMMAND =================

    form.addEventListener("submit", event => {

        event.preventDefault();

        const command = input.value.trim();

        if (command) {

            run(command);
        }

    });


    // ================= VOICE RECOGNITION =================

    function startMicrophone() {

        if (recognition) {

            stopRecognition();

            report(t(

                "Microphone stopped.",

                "माइक्रोफोन बंद है।"

            ));

            return;
        }

        if ($("liveVoiceStart")?.disabled === true) {

            report(t(

                "Stop Live AI before using Disha.",

                "दिशा इस्तेमाल करने से पहले लाइव AI बंद करें।"

            ));

            return;
        }

        const SpeechRecognition =

            window.SpeechRecognition

            || window.webkitSpeechRecognition;

        if (!SpeechRecognition) {

            report(t(

                "Voice recognition unavailable. Type a command.",

                "वॉइस पहचान उपलब्ध नहीं है। कमांड लिखें।"

            ));

            return;
        }

        window.JanVoiceNavigation?.stop?.();

        window.JanSahayak?.stopMicrophone?.();

        window.speechSynthesis?.cancel();

        const instance = new SpeechRecognition();

        recognition = instance;

        instance.lang = locale();

        instance.continuous = false;

        instance.interimResults = false;

        instance.maxAlternatives = 1;

        instance.onstart = () => {

            if (recognition !== instance) return;

            languageSelect.disabled = true;

            mic.textContent = t("Stop", "बंद करें");

            report(t(

                "Listening...",

                "बोलिए..."

            ));
        };

        instance.onresult = event => {

            if (recognition !== instance) return;

            const command =

                event.results[0][0].transcript;

            input.value = command;

            run(command);
        };

        instance.onerror = event => {

            if (recognition !== instance) return;

            report(t(

                "Microphone error: " + event.error,

                "माइक्रोफोन त्रुटि: " + event.error

            ));
        };

        instance.onend = () => {

            if (recognition !== instance) return;

            recognition = null;

            languageSelect.disabled = false;

            mic.textContent = t(

                "🎤 Speak",

                "🎤 बोलें"

            );

            if (["Listening...", "बोलिए..."]
                .includes(status.textContent)) {

                report("");
            }
        };

        try {

            instance.start();

        } catch (error) {

            stopRecognition();

            report(t(

                "Unable to start microphone.",

                "माइक्रोफोन शुरू नहीं हो सका।"

            ));
        }
    }

    mic.addEventListener("click", startMicrophone);


    // ================= LIVE AI COORDINATION =================

    // Stop Disha microphone when Live AI starts.
    // Never block or replace the Live AI button.

    document.addEventListener("click", event => {

        if (

            event.target.closest?.(

                "#liveVoiceStart, #voiceButton"

            )

        ) {

            stopRecognition();
        }

    }, true);

    $("liveVoiceDetails")?.addEventListener("toggle", () => {

        if ($("liveVoiceDetails")?.open) {

            stopRecognition();

            expand(false);
        }

    });


    // ================= SHARED PUBLIC INTERFACE =================

    window.DishaCommands = {

        run,

        change: changeLanguage,

        locale,

        open: () => expand(true),

        close: () => expand(false),

        stop: stopRecognition,

        getSelectedScheme: selectedScheme,

        isListening: () => recognition !== null

    };


    // ================= CLEANUP =================

    window.addEventListener("pagehide", () => {

        stopRecognition();

    });


    // ================= INITIALIZATION =================

    languageSelect.value = currentLanguage;

    paint();

    expand(false);

    mount();

    console.log(

        "DISHA AI SMART ACTION ENGINE READY"

    );

})();