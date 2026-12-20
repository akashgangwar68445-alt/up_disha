/* ==========================================
   UP JANSAHAYAK - MAIN WEBSITE CONTROLLER
   PREMIUM UI + RAG + SMART NAVIGATION
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const API_BASE_URL = "http://127.0.0.1:5000";

    const $ = id => document.getElementById(id);

    const body = document.body;

    let currentLanguage =
        localStorage.getItem("janLanguage") === "hi"
            ? "hi" : "en";

    let voiceReplies = true;
    let isProcessing = false;
    let lastBotReply = "";

    let recognition = null;
    let recognitionActive = false;
    let recognitionGeneration = 0;

    const t = (en, hi) =>
        currentLanguage === "hi" ? hi : en;

    const scrollBehavior = () =>
        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches ? "auto" : "smooth";


    // ================= SESSION MEMORY =================

    function createSessionId() {

        if (window.crypto?.randomUUID) {

            return crypto.randomUUID()
                .replace(/-/g, "");
        }

        const bytes = new Uint8Array(16);

        crypto.getRandomValues(bytes);

        return Array.from(bytes)
            .map(byte =>
                byte.toString(16).padStart(2, "0")
            )
            .join("");
    }

    function validSessionId(value) {

        return typeof value === "string"
            && /^[a-zA-Z0-9_-]{16,128}$/.test(value);
    }

    let sessionId =
        sessionStorage.getItem("janSessionId");

    if (!validSessionId(sessionId)) {

        sessionId = createSessionId();

        sessionStorage.setItem(
            "janSessionId",
            sessionId
        );
    }


    // ================= SHARED CONFIGURATION =================

    window.JanSahayak = {

        api: API_BASE_URL,

        getLanguage: () => currentLanguage,

        translate: t,

        getSessionId: () => sessionId,

        stopSpeech: () => stopSpeaking(),

        stopMicrophone: () => stopRecognition()

    };


    // ================= API REQUEST =================

    async function apiRequest(
        path,
        options = {},
        timeout = 15000
    ) {

        const controller = new AbortController();

        const timer = setTimeout(
            () => controller.abort(),
            timeout
        );

        try {

            const response = await fetch(

                API_BASE_URL + path,

                {
                    ...options,
                    signal: controller.signal
                }

            );

            if (!response.ok) {

                throw new Error(
                    "HTTP " + response.status
                );
            }

            return await response.json();

        } finally {

            clearTimeout(timer);
        }
    }

    window.JanSahayak.request = apiRequest;


    // ================= DARK / LIGHT MODE =================

    const themeToggle = $("themeToggle");

    function updateTheme() {

        const dark = body.classList.contains("dark");

        if (themeToggle) {

            themeToggle.textContent =
                dark ? "☀️" : "🌙";

            themeToggle.setAttribute(
                "aria-label",
                dark
                    ? "Switch to light mode"
                    : "Switch to dark mode"
            );

            themeToggle.setAttribute(
                "aria-pressed",
                String(dark)
            );
        }

        localStorage.setItem(
            "janTheme",
            dark ? "dark" : "light"
        );
    }

    body.classList.toggle(
        "dark",
        localStorage.getItem("janTheme") === "dark"
    );

    themeToggle?.addEventListener("click", () => {

        body.classList.toggle("dark");

        updateTheme();

        window.dispatchEvent(

            new CustomEvent("jan:themechange", {

                detail: {

                    theme: body.classList.contains("dark")
                        ? "dark" : "light"
                }
            })
        );
    });

    updateTheme();


    // ================= ACCESSIBILITY =================

    let fontScale = Number(
        localStorage.getItem("janFontScale") || 1
    );

    if (!Number.isFinite(fontScale)) {

        fontScale = 1;
    }

    function applyFontScale(value) {

        fontScale = Math.max(
            0.9,
            Math.min(1.3, value)
        );

        document.documentElement.style.setProperty(
            "--font-scale",
            fontScale
        );

        localStorage.setItem(
            "janFontScale",
            fontScale
        );
    }

    $("fontIncrease")?.addEventListener(
        "click",
        () => applyFontScale(fontScale + 0.1)
    );

    $("fontDecrease")?.addEventListener(
        "click",
        () => applyFontScale(fontScale - 0.1)
    );

    $("fontReset")?.addEventListener(
        "click",
        () => applyFontScale(1)
    );

    applyFontScale(fontScale);


    // ================= LANGUAGE SYSTEM =================

    function updateLanguage() {

        document.documentElement.lang =
            currentLanguage;

        localStorage.setItem(
            "janLanguage",
            currentLanguage
        );

        document.querySelectorAll(
            "[data-en][data-hi]"
        ).forEach(element => {

            element.textContent =
                element.dataset[currentLanguage];

        });

        if ($("languageToggle")) {

            $("languageToggle").textContent =
                currentLanguage === "hi"
                    ? "English" : "हिंदी";
        }

        const placeholders = {

            heroSearchInput: [
                "Search government schemes...",
                "सरकारी योजनाएँ खोजें..."
            ],

            schemeSearch: [
                "Search schemes...",
                "योजनाएँ खोजें..."
            ],

            chatInput: [
                "Ask about government schemes...",
                "सरकारी योजनाओं के बारे में पूछें..."
            ]
        };

        Object.entries(placeholders)
            .forEach(([id, values]) => {

                if ($(id)) {

                    $(id).placeholder =
                        t(values[0], values[1]);
                }
            });

        const labels = {

            voiceButton: [
                "🎙️ Speak",
                "🎙️ बोलें"
            ],

            stopVoice: [
                "Stop",
                "बंद करें"
            ],

            repeatVoice: [
                "Repeat",
                "दोबारा सुनें"
            ],

            chatLiveVoice: [
                "Live AI",
                "लाइव AI"
            ],

            searchButton: [
                "Search",
                "खोजें"
            ],

            loginTitle: [
                "Demo Citizen Login",
                "डेमो नागरिक लॉगिन"
            ],

            openLiveVoice: [
                "🎙️ JanSahayak Live AI",
                "🎙️ जनसहायक लाइव AI"
            ]
        };

        Object.entries(labels)
            .forEach(([id, values]) => {

                if ($(id)) {

                    $(id).textContent =
                        t(values[0], values[1]);
                }
            });

        const categoryLabels = {

            student: ["Student", "विद्यार्थी"],

            farmer: ["Farmer", "किसान"],

            women: ["Woman", "महिला"],

            senior: [
                "Senior Citizen",
                "वरिष्ठ नागरिक"
            ],

            worker: ["Worker", "श्रमिक"],

            other: ["Other", "अन्य"]
        };

        $("userCategory")
            ?.querySelectorAll("option")
            .forEach(option => {

                const label =
                    categoryLabels[option.value];

                if (label) {

                    option.textContent =
                        t(label[0], label[1]);
                }
            });

        updateVoiceButton();

        updateProgress();

        if (!recognitionActive && !isProcessing) {

            setVoiceStatus(
                t("Ready", "तैयार")
            );
        }

        if (backendConnected !== null) {

            renderBackendStatus();
        }

        window.dispatchEvent(

            new CustomEvent("jan:languagechange", {

                detail: {
                    language: currentLanguage
                }
            })

        );
    }

    $("languageToggle")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            stopRecognition();

            currentLanguage =
                currentLanguage === "en"
                    ? "hi" : "en";

            updateLanguage();
        }
    );


    // ================= MOBILE NAVIGATION =================

    const navigation = $("navigation");
    const menuToggle = $("menuToggle");

    function closeMenu() {

        navigation?.classList.remove("open");

        menuToggle?.setAttribute(
            "aria-expanded",
            "false"
        );
    }

    menuToggle?.addEventListener("click", () => {

        if (!navigation) return;

        const open =
            navigation.classList.toggle("open");

        menuToggle.setAttribute(
            "aria-expanded",
            String(open)
        );
    });

    navigation?.querySelectorAll("a")
        .forEach(link => {

            link.addEventListener(
                "click",
                closeMenu
            );
        });

    document.addEventListener("click", event => {

        if (
            navigation?.classList.contains("open")
            && !navigation.contains(event.target)
            && !menuToggle?.contains(event.target)
        ) {

            closeMenu();
        }
    });


    // ================= HERO SEARCH =================

    $("heroSearchForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            // The updated jan-catalog.js handles
            // this form when the catalog is available.

            if (
                typeof window.JanCatalog?.search
                    === "function"
            ) {

                return;
            }

            const query =
                $("heroSearchInput")?.value.trim() || "";

            const catalog = $("janFullCatalog");

            const catalogSearch =
                catalog?.querySelector(
                    'input[type="search"]'
                );

            if (catalogSearch) {

                catalog.hidden = false;

                catalogSearch.value = query;

                catalogSearch.dispatchEvent(

                    new Event("input", {
                        bubbles: true
                    })

                );

                catalog.scrollIntoView({

                    behavior: scrollBehavior(),
                    block: "start"

                });

                return;
            }

            const fallback = $("schemes");

            if (fallback) {

                fallback.hidden = false;

                if ($("schemeSearch")) {

                    $("schemeSearch").value = query;

                    $("schemeSearch").dispatchEvent(

                        new Event("input", {
                            bubbles: true
                        })

                    );
                }

                fallback.scrollIntoView({

                    behavior: scrollBehavior(),
                    block: "start"

                });
            }

        }
    );


    // ================= FALLBACK SCHEME FILTER =================

    let activeCategory = "all";

    function filterSchemes() {

        const search =
            $("schemeSearch")?.value
                .toLowerCase()
                .trim() || "";

        const cards = document.querySelectorAll(
            "#schemeGrid .scheme-card"
        );

        let visible = 0;

        const aliases = {

            agriculture: "farmer",
            education: "student",
            healthcare: "health",
            farmers: "farmer",
            students: "student"
        };

        cards.forEach(card => {

            const originalCategory =
                (card.dataset.category || "")
                    .toLowerCase();

            const category =
                aliases[originalCategory] ||
                originalCategory;

            const text =
                card.textContent.toLowerCase();

            const categoryMatch =
                activeCategory === "all"
                || category === activeCategory;

            const searchMatch = search
                .split(/\s+/)
                .every(word => text.includes(word));

            const show =
                categoryMatch && searchMatch;

            card.classList.toggle(
                "hidden",
                !show
            );

            if (show) visible++;
        });

        $("noResults")?.classList.toggle(
            "hidden",
            visible !== 0
        );
    }

    $("schemeSearch")?.addEventListener(
        "input",
        filterSchemes
    );

    $("searchButton")?.addEventListener(
        "click",
        filterSchemes
    );

    document.querySelectorAll(
        "#schemes .filter"
    ).forEach(button => {

        button.addEventListener("click", () => {

            activeCategory =
                button.dataset.category || "all";

            document.querySelectorAll(
                "#schemes .filter"
            ).forEach(item => {

                item.classList.toggle(
                    "active",
                    item === button
                );
            });

            filterSchemes();
        });
    });

    window.addEventListener(
        "jan:schemesloaded",
        filterSchemes
    );


    // ================= ELIGIBILITY CHECKER =================

    $("eligibilityForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            const age = Number($("userAge").value);

            const income = Number($("userIncome").value);

            const category = $("userCategory").value;

            const result = $("eligibilityResult");

            if (!result) return;

            if (
                !Number.isFinite(age)
                || age < 1
                || age > 120
                || !Number.isFinite(income)
                || income < 0
            ) {

                result.textContent = t(

                    "Please enter valid information.",

                    "कृपया सही जानकारी दर्ज करें।"

                );

                result.classList.add("show");

                return;
            }

            const suggestions = [];

            if (category === "student") {

                suggestions.push(

                    t(
                        "UP Scholarship",
                        "यूपी छात्रवृत्ति"
                    ),

                    t(
                        "National Scholarship Portal",
                        "राष्ट्रीय छात्रवृत्ति पोर्टल"
                    )

                );
            }

            if (category === "farmer") {

                suggestions.push(

                    t(
                        "PM Kisan Samman Nidhi",
                        "पीएम किसान सम्मान निधि"
                    ),

                    t(
                        "PM Fasal Bima Yojana",
                        "प्रधानमंत्री फसल बीमा योजना"
                    )

                );
            }

            if (category === "women") {

                suggestions.push(

                    t(
                        "PM Ujjwala Yojana",
                        "प्रधानमंत्री उज्ज्वला योजना"
                    ),

                    t(
                        "Women Welfare Schemes",
                        "महिला कल्याण योजनाएँ"
                    )

                );
            }

            if (age >= 60) {

                suggestions.push(

                    t(
                        "Old Age Pension Schemes",
                        "वृद्धावस्था पेंशन योजनाएँ"
                    )

                );
            }

            if (age < 18) {

                suggestions.push(

                    t(
                        "Child Welfare and Education Schemes",
                        "बाल कल्याण एवं शिक्षा योजनाएँ"
                    )

                );
            }

            if (category === "worker") {

                suggestions.push(

                    t(
                        "Labour Welfare Schemes",
                        "श्रमिक कल्याण योजनाएँ"
                    )

                );
            }

            if (income <= 250000) {

                suggestions.push(

                    t(
                        "Explore income-based welfare schemes",
                        "आय आधारित कल्याण योजनाएँ देखें"
                    )

                );
            }

            result.replaceChildren();

            const title =
                document.createElement("strong");

            title.textContent = t(

                "Suggested schemes to explore:",

                "देखने के लिए सुझाई गई योजनाएँ:"

            );

            result.append(title);

            const list =
                document.createElement("ul");

            const unique = [...new Set(suggestions)];

            if (!unique.length) {

                unique.push(

                    t(
                        "Explore the complete scheme directory.",
                        "संपूर्ण योजना निर्देशिका देखें।"
                    )

                );
            }

            unique.forEach(name => {

                const li =
                    document.createElement("li");

                li.textContent = name;

                list.append(li);
            });

            result.append(list);

            const note =
                document.createElement("p");

            note.textContent = t(

                "These are suggestions, not confirmed eligibility. Check official scheme rules.",

                "ये केवल सुझाव हैं, पात्रता की पुष्टि नहीं। आधिकारिक नियम देखें।"

            );

            result.append(note);

            const link =
                document.createElement("a");

            link.href = "#janFullCatalog";

            link.className = "btn primary";

            link.textContent = t(
                "Explore Schemes",
                "योजनाएँ देखें"
            );

            result.append(link);

            result.classList.add("show");

        }
    );


    // ================= DOCUMENT CHECKLIST =================

    const checklist = Array.from(

        document.querySelectorAll(
            '#checklist input[type="checkbox"]'
        )

    );

    function updateProgress() {

        const completed = checklist.filter(
            checkbox => checkbox.checked
        ).length;

        const percentage = checklist.length

            ? Math.round(
                completed / checklist.length * 100
            )

            : 0;

        if ($("progressBar")) {

            $("progressBar").style.width =
                percentage + "%";
        }

        if ($("progressText")) {

            $("progressText").textContent = t(

                `${percentage}% completed (${completed}/${checklist.length})`,

                `${percentage}% पूर्ण (${completed}/${checklist.length})`

            );
        }

        localStorage.setItem(

            "janChecklist",

            JSON.stringify(
                checklist.map(item => item.checked)
            )
        );

        window.dispatchEvent(

            new CustomEvent("jan:checklistchange", {

                detail: {

                    completed,
                    total: checklist.length,
                    percentage
                }
            })
        );
    }

    try {

        const saved = JSON.parse(
            localStorage.getItem("janChecklist")
            || "[]"
        );

        if (Array.isArray(saved)) {

            checklist.forEach((item, index) => {

                item.checked = saved[index] === true;

            });
        }

    } catch {

        // Ignore invalid stored data.
    }

    checklist.forEach(item => {

        item.addEventListener(
            "change",
            updateProgress
        );
    });

    $("resetChecklist")?.addEventListener(
        "click",
        () => {

            checklist.forEach(item => {

                item.checked = false;

            });

            updateProgress();
        }
    );


    // ================= CHAT MESSAGE RENDERING =================

    const chatMessages = $("chatMessages");

    function safeURL(value) {

        try {

            const url = new URL(value);

            if (url.username || url.password) {

                return null;
            }

            return ["http:", "https:"]
                .includes(url.protocol)
                ? url.href : null;

        } catch {

            return null;
        }
    }

    function addMessage(
        message,
        role = "bot",
        sources = []
    ) {

        const bubble =
            document.createElement("div");

        bubble.className = "message " +

            (role === "user"
                ? "user-message"
                : "bot-message");

        const text =
            document.createElement("div");

        text.textContent = String(message);

        bubble.append(text);

        if (Array.isArray(sources) && sources.length) {

            const sourceBox =
                document.createElement("div");

            sourceBox.className = "chat-sources";

            sourceBox.style.marginTop = "15px";

            const title =
                document.createElement("strong");

            title.textContent = t(

                "Official Sources",
                "आधिकारिक स्रोत"

            );

            sourceBox.append(title);

            const list =
                document.createElement("ul");

            const seen = new Set();

            sources.forEach(source => {

                const url = safeURL(source?.url);

                if (!url || seen.has(url)) return;

                seen.add(url);

                const item =
                    document.createElement("li");

                const link =
                    document.createElement("a");

                link.href = url;

                link.target = "_blank";

                link.rel = "noopener noreferrer";

                link.textContent =
                    source.name || url;

                item.append(link);

                list.append(item);
            });

            if (list.children.length) {

                sourceBox.append(list);

                bubble.append(sourceBox);
            }
        }

        chatMessages?.append(bubble);

        if (chatMessages) {

            chatMessages.scrollTop =
                chatMessages.scrollHeight;
        }

        return bubble;
    }


    // ================= OFFLINE FAQ =================

    function offlineFAQ(question) {

        const q = question.toLowerCase();

        const has = words =>
            words.some(word => q.includes(word));

        if (has(["kisan", "farmer", "किसान"])) {

            return {

                reply: t(

                    "PM Kisan provides financial assistance to eligible farmer families. Check current eligibility and registration requirements on the official portal.",

                    "पीएम किसान योजना पात्र किसान परिवारों को आर्थिक सहायता प्रदान करती है। पात्रता और पंजीकरण की जानकारी आधिकारिक पोर्टल पर देखें।"

                ),

                sources: [

                    {
                        name: "PM Kisan",
                        url: "https://pmkisan.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "scholarship",
            "student",
            "छात्रवृत्ति",
            "विद्यार्थी"
        ])) {

            return {

                reply: t(

                    "Eligible students can explore UP Scholarship and National Scholarship Portal schemes. Requirements depend on education, income and category.",

                    "पात्र विद्यार्थी यूपी छात्रवृत्ति और राष्ट्रीय छात्रवृत्ति पोर्टल की योजनाएँ देख सकते हैं। पात्रता शिक्षा, आय और श्रेणी पर निर्भर करती है।"

                ),

                sources: [

                    {
                        name: "UP Scholarship",
                        url: "https://scholarship.up.gov.in/"
                    },

                    {
                        name: "NSP",
                        url: "https://scholarships.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "ayushman",
            "health",
            "hospital",
            "आयुष्मान",
            "स्वास्थ्य"
        ])) {

            return {

                reply: t(

                    "Ayushman Bharat provides healthcare assistance to eligible beneficiaries. Verify eligibility through the official portal.",

                    "आयुष्मान भारत पात्र लाभार्थियों को स्वास्थ्य सहायता प्रदान करता है। आधिकारिक पोर्टल पर पात्रता जांचें।"

                ),

                sources: [

                    {
                        name: "Ayushman Bharat",
                        url: "https://pmjay.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "awas",
            "housing",
            "house",
            "आवास"
        ])) {

            return {

                reply: t(

                    "PM Awas Yojana provides housing assistance under applicable rural and urban scheme rules.",

                    "प्रधानमंत्री आवास योजना ग्रामीण और शहरी योजना के लागू नियमों के अनुसार आवास सहायता प्रदान करती है।"

                ),

                sources: [

                    {
                        name: "PMAY Urban",
                        url: "https://pmay-urban.gov.in/"
                    },

                    {
                        name: "PMAY Gramin",
                        url: "https://pmayg.nic.in/"
                    }

                ]
            };
        }

        if (has([
            "ujjwala",
            "lpg",
            "उज्ज्वला",
            "गैस"
        ])) {

            return {

                reply: t(

                    "PM Ujjwala Yojana provides LPG connection assistance to eligible households. Verify current requirements on the official website.",

                    "प्रधानमंत्री उज्ज्वला योजना पात्र परिवारों को एलपीजी कनेक्शन सहायता प्रदान करती है। वर्तमान नियम आधिकारिक वेबसाइट पर देखें।"

                ),

                sources: [

                    {
                        name: "PM Ujjwala",
                        url: "https://www.pmuy.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "document",
            "दस्तावेज",
            "कागज"
        ])) {

            return {

                reply: t(

                    "Common documents may include identity proof, income certificate, residence certificate and scheme-specific documents. Use the document checklist.",

                    "सामान्य दस्तावेजों में पहचान प्रमाण, आय प्रमाण पत्र, निवास प्रमाण पत्र और योजना संबंधी दस्तावेज शामिल हो सकते हैं। दस्तावेज सूची देखें।"

                ),

                sources: []
            };
        }

        if (
            /^(hello|hi|hey|namaste|नमस्ते)[ !.?]*$/i
                .test(q.trim())
        ) {

            return {

                reply: t(

                    "Namaste! I am UP JanSahayak. Ask me about government schemes.",

                    "नमस्ते! मैं यूपी जनसहायक हूँ। सरकारी योजनाओं के बारे में पूछें।"

                ),

                sources: []
            };
        }

        return {

            reply: t(

                "Detailed information is currently unavailable offline. Please start the backend or visit the official scheme directory.",

                "विस्तृत जानकारी अभी ऑफलाइन उपलब्ध नहीं है। बैकएंड शुरू करें या आधिकारिक योजना निर्देशिका देखें।"

            ),

            sources: [

                {
                    name: "MyScheme",
                    url: "https://www.myscheme.gov.in/"
                }

            ]
        };
    }


    // ================= TEXT TO SPEECH =================

    function stopSpeaking() {

        window.speechSynthesis?.cancel();
    }

    function liveVoiceActive() {

        return $("liveVoiceStart")?.disabled === true;
    }

    function speakText(text) {

        if (
            !voiceReplies
            || !("speechSynthesis" in window)
            || !text
            || liveVoiceActive()
        ) {

            return;
        }

        window.JanVoiceNavigation?.stop?.();

        stopRecognition();

        stopSpeaking();

        const cleaned = String(text)

            .replace(/https?:\/\/\S+/g, "")

            .replace(/[*#`]/g, "")

            .trim();

        if (!cleaned) return;

        const speech =
            new SpeechSynthesisUtterance(cleaned);

        const hindi =
            /[\u0900-\u097F]/.test(cleaned);

        speech.lang = hindi ? "hi-IN" : "en-IN";

        speech.rate = 0.95;

        const voices =
            speechSynthesis.getVoices();

        const preferred = voices.find(

            voice =>
                voice.lang.toLowerCase()
                === speech.lang.toLowerCase()

        );

        if (preferred) {

            speech.voice = preferred;
        }

        speech.onstart = () => {

            setVoiceStatus(
                t("Speaking...", "बोल रहा है...")
            );
        };

        speech.onend = () => {

            setVoiceStatus(
                t("Ready", "तैयार")
            );
        };

        speech.onerror = () => {

            setVoiceStatus(
                t(
                    "Voice playback stopped.",
                    "आवाज बंद है।"
                )
            );
        };

        speechSynthesis.speak(speech);
    }

    function updateVoiceButton() {

        if (!$("speakToggle")) return;

        $("speakToggle").textContent = voiceReplies

            ? t("Voice ON", "आवाज चालू")

            : t("Voice OFF", "आवाज बंद");

        $("speakToggle").setAttribute(

            "aria-pressed",

            String(voiceReplies)

        );
    }

    $("speakToggle")?.addEventListener(
        "click",
        () => {

            voiceReplies = !voiceReplies;

            if (!voiceReplies) {

                stopSpeaking();
            }

            updateVoiceButton();
        }
    );

    $("stopVoice")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            setVoiceStatus(

                t(
                    "Voice stopped.",
                    "आवाज बंद कर दी गई।"
                )

            );
        }
    );

    $("repeatVoice")?.addEventListener(
        "click",
        () => {

            if (!lastBotReply) return;

            voiceReplies = true;

            updateVoiceButton();

            speakText(lastBotReply);
        }
    );


    // ================= RAG CHAT API =================

    function setVoiceStatus(message) {

        if ($("voiceStatus")) {

            $("voiceStatus").textContent = message;
        }
    }

    function setProcessing(value) {

        isProcessing = value;

        const sendButton = $("chatForm")

            ?.querySelector('button[type="submit"]');

        if (sendButton) {

            sendButton.disabled = value;
        }

        if ($("voiceButton")) {

            $("voiceButton").disabled = value;
        }

        if ($("resetChat")) {

            $("resetChat").disabled = value;
        }
    }

    async function sendChatMessage(question) {

        const message = String(question).trim();

        if (
            !message
            || isProcessing
            || message.length > 4000
        ) {

            return;
        }

        stopSpeaking();

        stopRecognition();

        setProcessing(true);

        addMessage(message, "user");

        if ($("chatInput")) {

            $("chatInput").value = "";
        }

        const requestLanguage = currentLanguage;

        const loading = addMessage(

            t(

                "Finding relevant information...",

                "संबंधित जानकारी खोज रहा है..."

            )
        );

        const progressTimer = setTimeout(() => {

            loading.textContent = t(

                "Checking scheme information...",

                "योजना की जानकारी जांची जा रही है..."

            );

        }, 10000);

        try {

            const data = await apiRequest(

                "/api/chat",

                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        message,

                        language: requestLanguage,

                        session_id: sessionId

                    })
                },

                30000

            );

            if (
                data.status !== "success"
                || typeof data.reply !== "string"
                || !data.reply.trim()
            ) {

                throw new Error(
                    "Invalid chatbot response"
                );
            }

            if (validSessionId(data.session_id)) {

                sessionId = data.session_id;

                sessionStorage.setItem(
                    "janSessionId",
                    sessionId
                );
            }

            loading.remove();

            lastBotReply = data.reply;

            addMessage(

                data.reply,

                "bot",

                data.sources || []

            );

            console.log(

                "JANSAHAYAK RESPONSE",

                {

                    source: data.source,

                    model: data.model,

                    responseTime: data.response_time,

                    memoryUsed: data.memory_used

                }
            );

            window.dispatchEvent(

                new CustomEvent("jan:chatresponse", {

                    detail: {

                        source: data.source,

                        responseTime:
                            data.response_time

                    }
                })
            );

            speakText(data.reply);

        } catch (error) {

            loading.remove();

            console.error("CHAT ERROR:", error);

            const fallback = offlineFAQ(message);

            const reply = t(

                "Offline assistance:\n\n",

                "ऑफलाइन सहायता:\n\n"

            ) + fallback.reply;

            lastBotReply = fallback.reply;

            addMessage(

                reply,

                "bot",

                fallback.sources

            );

            speakText(fallback.reply);

        } finally {

            clearTimeout(progressTimer);

            setProcessing(false);
        }
    }

    window.JanSahayak.ask = sendChatMessage;

    $("chatForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            sendChatMessage(
                $("chatInput")?.value || ""
            );
        }
    );


    // ================= SPEECH RECOGNITION =================

    const SpeechRecognition =

        window.SpeechRecognition ||

        window.webkitSpeechRecognition;

    function stopRecognition() {

        recognitionGeneration++;

        recognitionActive = false;

        if (recognition) {

            try {

                recognition.abort();

            } catch {

                // Recognition already stopped.
            }

            recognition = null;
        }
    }

    function startRecognition() {

        if (isProcessing) return;

        if (recognitionActive) {

            stopRecognition();

            setVoiceStatus(

                t(
                    "Microphone stopped.",
                    "माइक्रोफोन बंद है।"
                )
            );

            return;
        }

        if (!SpeechRecognition) {

            setVoiceStatus(

                t(

                    "Speech recognition unavailable. Try Chrome or Edge.",

                    "वॉइस पहचान उपलब्ध नहीं है। Chrome या Edge इस्तेमाल करें।"

                )
            );

            return;
        }

        if (liveVoiceActive()) {

            setVoiceStatus(

                t(

                    "Stop Live AI before using the chatbot microphone.",

                    "चैटबॉट माइक्रोफोन इस्तेमाल करने से पहले लाइव AI बंद करें।"

                )
            );

            return;
        }

        window.JanVoiceNavigation?.stop?.();

        $("navStop")?.click();

        stopSpeaking();

        stopRecognition();

        const generation =
            recognitionGeneration;

        const instance =
            new SpeechRecognition();

        recognition = instance;

        instance.lang =

            currentLanguage === "hi"

                ? "hi-IN" : "en-IN";

        instance.continuous = false;

        instance.interimResults = true;

        instance.maxAlternatives = 1;

        let finalTranscript = "";
        let recognitionFailed = false;

        instance.onstart = () => {

            if (
                generation !== recognitionGeneration
            ) return;

            recognitionActive = true;

            setVoiceStatus(

                t(
                    "Listening... Speak now.",
                    "सुन रहा है... अब बोलें।"
                )
            );
        };

        instance.onresult = event => {

            if (
                generation !== recognitionGeneration
            ) return;

            let interim = "";

            finalTranscript = "";

            for (let i = 0;
                i < event.results.length;
                i++) {

                const transcript =
                    event.results[i][0].transcript;

                if (event.results[i].isFinal) {

                    finalTranscript += transcript + " ";

                } else {

                    interim += transcript;
                }
            }

            if ($("chatInput")) {

                $("chatInput").value =

                    (finalTranscript + interim).trim();
            }
        };

        instance.onerror = event => {

            if (
                generation !== recognitionGeneration
            ) return;

            finalTranscript = "";

            recognitionActive = false;

            recognitionFailed = true;

            setVoiceStatus(

                t(

                    "Microphone error: " + event.error,

                    "माइक्रोफोन त्रुटि: " + event.error

                )
            );
        };

        instance.onend = () => {

            if (
                generation !== recognitionGeneration
            ) return;

            recognitionActive = false;

            recognition = null;

            if (recognitionFailed) return;

            if (finalTranscript.trim()) {

                sendChatMessage(
                    finalTranscript.trim()
                );

            } else {

                setVoiceStatus(
                    t("Ready", "तैयार")
                );
            }
        };

        try {

            recognitionActive = true;

            instance.start();

        } catch {

            recognitionActive = false;

            recognition = null;

            setVoiceStatus(

                t(

                    "Unable to start microphone.",

                    "माइक्रोफोन शुरू नहीं हो सका।"

                )
            );
        }
    }

    $("voiceButton")?.addEventListener(
        "click",
        startRecognition
    );


    // ================= RESET CONVERSATION =================

    $("resetChat")?.addEventListener(
        "click",
        async () => {

            if (isProcessing) return;

            stopSpeaking();

            stopRecognition();

            setProcessing(true);

            try {

                const data = await apiRequest(

                    "/api/chat/reset",

                    {

                        method: "POST",

                        headers: {

                            "Content-Type":
                                "application/json"

                        },

                        body: JSON.stringify({

                            session_id: sessionId

                        })
                    },

                    5000
                );

                sessionId =

                    validSessionId(data.session_id)

                        ? data.session_id

                        : createSessionId();

            } catch {

                sessionId = createSessionId();

            } finally {

                sessionStorage.setItem(

                    "janSessionId",

                    sessionId

                );

                chatMessages?.replaceChildren();

                lastBotReply = "";

                addMessage(

                    t(

                        "Namaste! A new conversation has started. How can I help you?",

                        "नमस्ते! नई बातचीत शुरू हो गई है। मैं आपकी क्या सहायता कर सकता हूँ?"

                    )
                );

                setProcessing(false);
            }
        }
    );


    // ================= LIVE AI PANEL =================

    const liveDetails = $("liveVoiceDetails");

    function stopNavigationVoice() {

        window.JanVoiceNavigation?.stop?.();

        $("navStop")?.click();
    }

    function openLivePanel() {

        stopSpeaking();

        stopRecognition();

        stopNavigationVoice();

        const navDetails =

            $("janHandsFree")

                ?.querySelector("details");

        if (navDetails) {

            navDetails.open = false;
        }

        if (liveDetails) {

            liveDetails.open = true;

            $("liveVoiceStart")?.focus({

                preventScroll: true

            });
        }
    }

    $("openLiveVoice")?.addEventListener(
        "click",
        openLivePanel
    );

    $("chatLiveVoice")?.addEventListener(
        "click",
        openLivePanel
    );

    liveDetails?.addEventListener("toggle", () => {

        if (!liveDetails.open) {

            if (liveVoiceActive()) {

                $("liveVoiceStop")?.click();
            }

        } else {

            stopNavigationVoice();

            stopSpeaking();

            stopRecognition();

            const navDetails =

                $("janHandsFree")

                    ?.querySelector("details");

            if (navDetails) {

                navDetails.open = false;
            }
        }
    });

    $("liveVoiceStart")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            stopRecognition();

            stopNavigationVoice();

        },
        true
    );


    // ================= MICROPHONE COORDINATION =================

    function initializeVoiceCoordination() {

        const navDetails =

            $("janHandsFree")

                ?.querySelector("details");

        if (!navDetails) return;

        if (navDetails.dataset.janCoordinated) return;

        navDetails.dataset.janCoordinated = "true";

        navDetails.open = false;

        navDetails.addEventListener("toggle", () => {

            if (navDetails.open) {

                if (liveDetails?.open) {

                    liveDetails.open = false;
                }

                stopSpeaking();

                stopRecognition();

            } else {

                stopNavigationVoice();
            }
        });

        $("navActivate")?.addEventListener(
            "click",
            () => {

                stopSpeaking();

                stopRecognition();

            },
            true
        );
    }

    initializeVoiceCoordination();

    const panelObserver = new MutationObserver(() => {

        if ($("janHandsFree")) {

            initializeVoiceCoordination();

            panelObserver.disconnect();
        }
    });

    if (!$("janHandsFree")) {

        panelObserver.observe(body, {

            childList: true,

            subtree: true

        });
    }


    // ================= SCHEME DETAILS MODAL =================

    const schemeModal = $("schemeModal");

    $("schemeModalClose")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            if (schemeModal?.open) {

                schemeModal.close();
            }
        }
    );

    schemeModal?.addEventListener(
        "click",
        event => {

            if (event.target === schemeModal) {

                schemeModal.close();
            }
        }
    );

    schemeModal?.addEventListener(
        "close",
        stopSpeaking
    );


    // ================= DEMO LOGIN =================

    const loginModal = $("loginModal");

    let previousFocus = null;

    function openLogin() {

        previousFocus = document.activeElement;

        loginModal?.classList.remove("hidden");

        $("loginEmail")?.focus();
    }

    function closeLogin() {

        loginModal?.classList.add("hidden");

        previousFocus?.focus();
    }

    $("loginOpen")?.addEventListener(
        "click",
        openLogin
    );

    $("loginClose")?.addEventListener(
        "click",
        closeLogin
    );

    loginModal?.addEventListener(
        "click",
        event => {

            if (event.target === loginModal) {

                closeLogin();
            }
        }
    );

    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {

            closeMenu();

            if (
                loginModal &&
                !loginModal.classList.contains("hidden")
            ) {

                closeLogin();
            }
        }
    });

    $("loginForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            // Demo session only.
            // No real credentials are transmitted.

            sessionStorage.setItem(

                "janDemoLogin",

                "true"

            );

            if ($("loginPassword")) {

                $("loginPassword").value = "";
            }

            if ($("loginMessage")) {

                $("loginMessage").textContent = t(

                    "Demo session started. No real authentication or government login was performed.",

                    "डेमो सत्र शुरू हो गया है। वास्तविक सरकारी लॉगिन नहीं किया गया है।"

                );
            }

            closeLogin();

            window.dispatchEvent(

                new CustomEvent("jan:demologin")

            );

            if (!window.JanPageNavigation) {

                $("citizenDashboard")?.scrollIntoView({

                    behavior: scrollBehavior(),

                    block: "start"

                });
            }
        }
    );


    // ================= BACKEND HEALTH =================

    let backendConnected = null;

    function renderBackendStatus() {

        const status = $("chatConnectionStatus");

        if (!status) return;

        status.textContent = backendConnected

            ? t(

                "Citizen Assistance Connected",

                "नागरिक सहायता कनेक्टेड"

            )

            : t(

                "Offline FAQ mode available",

                "ऑफलाइन सहायता उपलब्ध है"

            );
    }

    async function checkBackend() {

        try {

            const data = await apiRequest(

                "/api/health",

                {},

                5000

            );

            const healthy =

                data.status === "healthy"

                || data.status === "success";

            if (!healthy) {

                throw new Error(
                    "Backend unavailable"
                );
            }

            backendConnected = true;

            renderBackendStatus();

            window.dispatchEvent(

                new CustomEvent("jan:backendstatus", {

                    detail: {

                        connected: true,

                        data

                    }
                })
            );

        } catch {

            backendConnected = false;

            renderBackendStatus();

            window.dispatchEvent(

                new CustomEvent("jan:backendstatus", {

                    detail: {

                        connected: false

                    }
                })
            );
        }
    }

    window.JanSahayak.checkBackend = checkBackend;


    // ================= SCHEME COUNT =================

    async function updateSchemeCount() {

        try {

            const data = await apiRequest(

                "/",

                {},

                5000

            );

            if (

                Number.isInteger(
                    data.knowledge_base_schemes
                )

                && $("schemeCount")

            ) {

                $("schemeCount").textContent =

                    data.knowledge_base_schemes;
            }

        } catch {

            // Catalog module can update count later.
        }
    }


    // ================= FOOTER =================

    if ($("year")) {

        $("year").textContent =

            new Date().getFullYear();
    }


    // ================= CLEANUP =================

    window.addEventListener("pagehide", () => {

        stopSpeaking();

        stopRecognition();

        stopNavigationVoice();

        if (liveVoiceActive()) {

            $("liveVoiceStop")?.click();
        }

        panelObserver.disconnect();
    });


    // ================= INITIALIZATION =================

    updateLanguage();

    updateVoiceButton();

    checkBackend();

    updateSchemeCount();

    console.log(

        "UP JANSAHAYAK MAIN CONTROLLER READY"

    );

});


/* ==========================================
   PREMIUM HOMEPAGE NAVIGATION
   SAME PAGE SERVICES + DISHA AI SUPPORT
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const $ = id => document.getElementById(id);

    const serviceIds = [

        "janFullCatalog",

        "eligibility",

        "familyRecommendation",

        "applicationAssistant",

        "applicationTracking",

        "documents",

        "chatbot",

        "citizenDashboard",

        "official"

    ];

    let activeService = null;

    const boundSections = new WeakSet();

    const nativeScroll =
        Element.prototype.scrollIntoView;

    const scrollBehavior = () =>

        window.matchMedia(

            "(prefers-reduced-motion: reduce)"

        ).matches ? "auto" : "smooth";


    // ================= HIDE REDUNDANT ITEMS =================

    const style = document.createElement("style");

    style.textContent = `

        #janHandsFree {
            display: none !important;
        }

        .service-stats,
        .hero-person {
            display: none !important;
        }

    `;

    document.head.append(style);


    // ================= SMART SCROLL OFFSET =================

    function updateScrollOffset() {

        const header =
            document.querySelector(".main-header");

        const offset = header

            ? Math.ceil(
                header.getBoundingClientRect().height
            ) + 15

            : 120;

        serviceIds.forEach(id => {

            const section = $(id);

            if (section) {

                section.style.scrollMarginTop =
                    offset + "px";
            }
        });

        const resultBar = document.querySelector(

            "#janFullCatalog .jc-result-bar"

        );

        if (resultBar) {

            resultBar.style.scrollMarginTop =
                offset + "px";
        }
    }

    updateScrollOffset();

    window.addEventListener(
        "resize",
        updateScrollOffset
    );

    window.addEventListener(
        "jan:languagechange",
        updateScrollOffset
    );

    window.addEventListener(
        "jan:schemesloaded",
        updateScrollOffset
    );

    const header =
        document.querySelector(".main-header");

    let headerObserver = null;

    if (header && "ResizeObserver" in window) {

        headerObserver = new ResizeObserver(

            updateScrollOffset

        );

        headerObserver.observe(header);
    }


    // ================= SERVICE VISIBILITY =================

    function hideServices(except = null) {

        serviceIds.forEach(id => {

            const section = $(id);

            if (section) {

                section.hidden = id !== except;
            }
        });
    }

    function revealService(id) {

        const target = $(id);

        if (!target) return null;

        activeService = id;

        hideServices(id);

        target.hidden = false;

        updateScrollOffset();

        return target;
    }


    // ================= OPEN SERVICE =================

    function openService(id) {

        if (id === "schemes") {

            id = "janFullCatalog";
        }

        if (id === "home") {

            showHome();

            return true;
        }

        if (!serviceIds.includes(id)) {

            return false;
        }

        const target = revealService(id);

        if (!target) return false;

        requestAnimationFrame(() => {

            if (activeService !== id) return;

            nativeScroll.call(target, {

                behavior: scrollBehavior(),

                block: "start"

            });

        });

        return true;
    }


    // ================= HOMEPAGE =================

    function showHome() {

        activeService = null;

        hideServices();

        window.scrollTo({

            top: 0,

            behavior: scrollBehavior()

        });
    }


    // ================= UPDATE OLD DIRECTORY LINKS =================

    function updateDirectoryLinks() {

        document.querySelectorAll(

            'a[href="all-schemes.html"]'

        ).forEach(link => {

            link.setAttribute(

                "href",

                "#janFullCatalog"

            );
        });
    }

    updateDirectoryLinks();


    // ================= DIRECT SCROLL COMPATIBILITY =================

    function bindSectionScrolling() {

        serviceIds.forEach(id => {

            const section = $(id);

            if (!section) return;

            if (boundSections.has(section)) return;

            boundSections.add(section);

            section.hidden = id !== activeService;

            section.scrollIntoView = function(options) {

                if (section.hidden) {

                    revealService(id);
                }

                nativeScroll.call(

                    section,

                    options ?? {

                        behavior: scrollBehavior(),

                        block: "start"

                    }

                );
            };

        });
    }

    bindSectionScrolling();


    // ================= NAVIGATION LINKS =================

    document.addEventListener("click", event => {

        if (!(event.target instanceof Element)) {

            return;
        }

        if (

            event.button !== 0

            || event.ctrlKey

            || event.metaKey

            || event.shiftKey

            || event.altKey

        ) {

            return;
        }

        const link = event.target.closest(

            'a[href^="#"], a[href="all-schemes.html"]'

        );

        if (!link) return;

        // The catalog's own View All handler
        // already reveals and scrolls its section.

        if (event.defaultPrevented) return;

        const href = link.getAttribute("href");

        let id = href === "all-schemes.html"

            ? "janFullCatalog"

            : href.slice(1);

        if (id === "schemes") {

            id = "janFullCatalog";
        }

        if (id === "home") {

            event.preventDefault();

            showHome();

            history.replaceState(

                null,

                "",

                "#home"

            );

        } else if (serviceIds.includes(id)) {

            if (!openService(id)) return;

            event.preventDefault();

            history.replaceState(

                null,

                "",

                "#" + id

            );

        } else {

            return;
        }

        $("navigation")?.classList.remove("open");

        $("menuToggle")?.setAttribute(

            "aria-expanded",

            "false"

        );

    });


    // ================= APPLICATION NAVIGATION =================

    window.addEventListener(

        "jan:schemeapply",

        () => openService("applicationAssistant")

    );

    window.addEventListener(

        "jan:trackapplication",

        () => openService("applicationTracking")

    );

    window.addEventListener(

        "jan:demologin",

        () => openService("citizenDashboard")

    );


    // ================= DYNAMIC MODULE SUPPORT =================

    const serviceObserver = new MutationObserver(

        mutations => {

            const addedNodes = mutations.some(

                item => item.addedNodes.length > 0

            );

            if (!addedNodes) return;

            bindSectionScrolling();

            if (

                !activeService &&

                serviceIds.includes(location.hash.slice(1)) &&

                $(location.hash.slice(1))

            ) {

                handleHash();
            }
        }

    );

    const main = document.querySelector("main");

    if (main) {

        serviceObserver.observe(main, {

            childList: true,

            subtree: true

        });
    }


    // ================= DIRECT HASH SUPPORT =================

    function handleHash() {

        let id = location.hash.slice(1);

        if (id === "schemes") {

            id = "janFullCatalog";
        }

        if (!id || id === "home") {

            showHome();

            return;
        }

        if (serviceIds.includes(id)) {

            openService(id);
        }
    }

    window.addEventListener(

        "hashchange",

        handleHash

    );


    // ================= SHARED DISHA NAVIGATION =================

    window.JanPageNavigation = {

        open: openService,

        home: showHome,

        reveal: id => Boolean(revealService(id)),

        getActive: () => activeService

    };


    // ================= INITIAL HOMEPAGE =================

    hideServices();

    handleHash();

    window.addEventListener("pagehide", event => {

        if (!event.persisted) {

            serviceObserver.disconnect();

            headerObserver?.disconnect();
        }

    });

    console.log(

        "JANSAHAYAK PREMIUM NAVIGATION READY"

    );

});

/* ==========================================
   END OF MAIN WEBSITE CONTROLLER
========================================== *//* ==========================================
   UP JANSAHAYAK - MAIN WEBSITE CONTROLLER
   PREMIUM UI + RAG + SMART NAVIGATION
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const API_BASE_URL = "http://127.0.0.1:5000";

    const $ = id => document.getElementById(id);

    const body = document.body;

    let currentLanguage =
        localStorage.getItem("janLanguage") === "hi"
            ? "hi" : "en";

    let voiceReplies = true;
    let isProcessing = false;
    let lastBotReply = "";

    let recognition = null;
    let recognitionActive = false;
    let recognitionGeneration = 0;

    const t = (en, hi) =>
        currentLanguage === "hi" ? hi : en;

    const scrollBehavior = () =>
        window.matchMedia(
            "(prefers-reduced-motion: reduce)"
        ).matches ? "auto" : "smooth";


    // ================= SESSION MEMORY =================

    function createSessionId() {

        if (window.crypto?.randomUUID) {

            return crypto.randomUUID()
                .replace(/-/g, "");
        }

        const bytes = new Uint8Array(16);

        crypto.getRandomValues(bytes);

        return Array.from(bytes)
            .map(byte =>
                byte.toString(16).padStart(2, "0")
            )
            .join("");
    }

    function validSessionId(value) {

        return typeof value === "string"
            && /^[a-zA-Z0-9_-]{16,128}$/.test(value);
    }

    let sessionId =
        sessionStorage.getItem("janSessionId");

    if (!validSessionId(sessionId)) {

        sessionId = createSessionId();

        sessionStorage.setItem(
            "janSessionId",
            sessionId
        );
    }


    // ================= SHARED CONFIGURATION =================

    window.JanSahayak = {

        api: API_BASE_URL,

        getLanguage: () => currentLanguage,

        translate: t,

        getSessionId: () => sessionId,

        stopSpeech: () => stopSpeaking(),

        stopMicrophone: () => stopRecognition()

    };


    // ================= API REQUEST =================

    async function apiRequest(
        path,
        options = {},
        timeout = 15000
    ) {

        const controller = new AbortController();

        const timer = setTimeout(
            () => controller.abort(),
            timeout
        );

        try {

            const response = await fetch(

                API_BASE_URL + path,

                {
                    ...options,
                    signal: controller.signal
                }

            );

            if (!response.ok) {

                throw new Error(
                    "HTTP " + response.status
                );
            }

            return await response.json();

        } finally {

            clearTimeout(timer);
        }
    }

    window.JanSahayak.request = apiRequest;


    // ================= DARK / LIGHT MODE =================

    const themeToggle = $("themeToggle");

    function updateTheme() {

        const dark = body.classList.contains("dark");

        if (themeToggle) {

            themeToggle.textContent =
                dark ? "☀️" : "🌙";

            themeToggle.setAttribute(
                "aria-label",
                dark
                    ? "Switch to light mode"
                    : "Switch to dark mode"
            );

            themeToggle.setAttribute(
                "aria-pressed",
                String(dark)
            );
        }

        localStorage.setItem(
            "janTheme",
            dark ? "dark" : "light"
        );
    }

    body.classList.toggle(
        "dark",
        localStorage.getItem("janTheme") === "dark"
    );

    themeToggle?.addEventListener("click", () => {

        body.classList.toggle("dark");

        updateTheme();

        window.dispatchEvent(

            new CustomEvent("jan:themechange", {

                detail: {

                    theme: body.classList.contains("dark")
                        ? "dark" : "light"
                }
            })
        );
    });

    updateTheme();


    // ================= ACCESSIBILITY =================

    let fontScale = Number(
        localStorage.getItem("janFontScale") || 1
    );

    if (!Number.isFinite(fontScale)) {

        fontScale = 1;
    }

    function applyFontScale(value) {

        fontScale = Math.max(
            0.9,
            Math.min(1.3, value)
        );

        document.documentElement.style.setProperty(
            "--font-scale",
            fontScale
        );

        localStorage.setItem(
            "janFontScale",
            fontScale
        );
    }

    $("fontIncrease")?.addEventListener(
        "click",
        () => applyFontScale(fontScale + 0.1)
    );

    $("fontDecrease")?.addEventListener(
        "click",
        () => applyFontScale(fontScale - 0.1)
    );

    $("fontReset")?.addEventListener(
        "click",
        () => applyFontScale(1)
    );

    applyFontScale(fontScale);


    // ================= LANGUAGE SYSTEM =================

    function updateLanguage() {

        document.documentElement.lang =
            currentLanguage;

        localStorage.setItem(
            "janLanguage",
            currentLanguage
        );

        document.querySelectorAll(
            "[data-en][data-hi]"
        ).forEach(element => {

            element.textContent =
                element.dataset[currentLanguage];

        });

        if ($("languageToggle")) {

            $("languageToggle").textContent =
                currentLanguage === "hi"
                    ? "English" : "हिंदी";
        }

        const placeholders = {

            heroSearchInput: [
                "Search government schemes...",
                "सरकारी योजनाएँ खोजें..."
            ],

            schemeSearch: [
                "Search schemes...",
                "योजनाएँ खोजें..."
            ],

            chatInput: [
                "Ask about government schemes...",
                "सरकारी योजनाओं के बारे में पूछें..."
            ]
        };

        Object.entries(placeholders)
            .forEach(([id, values]) => {

                if ($(id)) {

                    $(id).placeholder =
                        t(values[0], values[1]);
                }
            });

        const labels = {

            voiceButton: [
                "🎙️ Speak",
                "🎙️ बोलें"
            ],

            stopVoice: [
                "Stop",
                "बंद करें"
            ],

            repeatVoice: [
                "Repeat",
                "दोबारा सुनें"
            ],

            chatLiveVoice: [
                "Live AI",
                "लाइव AI"
            ],

            searchButton: [
                "Search",
                "खोजें"
            ],

            loginTitle: [
                "Demo Citizen Login",
                "डेमो नागरिक लॉगिन"
            ],

            openLiveVoice: [
                "🎙️ JanSahayak Live AI",
                "🎙️ जनसहायक लाइव AI"
            ]
        };

        Object.entries(labels)
            .forEach(([id, values]) => {

                if ($(id)) {

                    $(id).textContent =
                        t(values[0], values[1]);
                }
            });

        const categoryLabels = {

            student: ["Student", "विद्यार्थी"],

            farmer: ["Farmer", "किसान"],

            women: ["Woman", "महिला"],

            senior: [
                "Senior Citizen",
                "वरिष्ठ नागरिक"
            ],

            worker: ["Worker", "श्रमिक"],

            other: ["Other", "अन्य"]
        };

        $("userCategory")
            ?.querySelectorAll("option")
            .forEach(option => {

                const label =
                    categoryLabels[option.value];

                if (label) {

                    option.textContent =
                        t(label[0], label[1]);
                }
            });

        updateVoiceButton();

        updateProgress();

        if (!recognitionActive && !isProcessing) {

            setVoiceStatus(
                t("Ready", "तैयार")
            );
        }

        if (backendConnected !== null) {

            renderBackendStatus();
        }

        window.dispatchEvent(

            new CustomEvent("jan:languagechange", {

                detail: {
                    language: currentLanguage
                }
            })

        );
    }

    $("languageToggle")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            stopRecognition();

            currentLanguage =
                currentLanguage === "en"
                    ? "hi" : "en";

            updateLanguage();
        }
    );


    // ================= MOBILE NAVIGATION =================

    const navigation = $("navigation");
    const menuToggle = $("menuToggle");

    function closeMenu() {

        navigation?.classList.remove("open");

        menuToggle?.setAttribute(
            "aria-expanded",
            "false"
        );
    }

    menuToggle?.addEventListener("click", () => {

        if (!navigation) return;

        const open =
            navigation.classList.toggle("open");

        menuToggle.setAttribute(
            "aria-expanded",
            String(open)
        );
    });

    navigation?.querySelectorAll("a")
        .forEach(link => {

            link.addEventListener(
                "click",
                closeMenu
            );
        });

    document.addEventListener("click", event => {

        if (
            navigation?.classList.contains("open")
            && !navigation.contains(event.target)
            && !menuToggle?.contains(event.target)
        ) {

            closeMenu();
        }
    });


    // ================= HERO SEARCH =================

    $("heroSearchForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            // The updated jan-catalog.js handles
            // this form when the catalog is available.

            if (
                typeof window.JanCatalog?.search
                    === "function"
            ) {

                return;
            }

            const query =
                $("heroSearchInput")?.value.trim() || "";

            const catalog = $("janFullCatalog");

            const catalogSearch =
                catalog?.querySelector(
                    'input[type="search"]'
                );

            if (catalogSearch) {

                catalog.hidden = false;

                catalogSearch.value = query;

                catalogSearch.dispatchEvent(

                    new Event("input", {
                        bubbles: true
                    })

                );

                catalog.scrollIntoView({

                    behavior: scrollBehavior(),
                    block: "start"

                });

                return;
            }

            const fallback = $("schemes");

            if (fallback) {

                fallback.hidden = false;

                if ($("schemeSearch")) {

                    $("schemeSearch").value = query;

                    $("schemeSearch").dispatchEvent(

                        new Event("input", {
                            bubbles: true
                        })

                    );
                }

                fallback.scrollIntoView({

                    behavior: scrollBehavior(),
                    block: "start"

                });
            }

        }
    );


    // ================= FALLBACK SCHEME FILTER =================

    let activeCategory = "all";

    function filterSchemes() {

        const search =
            $("schemeSearch")?.value
                .toLowerCase()
                .trim() || "";

        const cards = document.querySelectorAll(
            "#schemeGrid .scheme-card"
        );

        let visible = 0;

        const aliases = {

            agriculture: "farmer",
            education: "student",
            healthcare: "health",
            farmers: "farmer",
            students: "student"
        };

        cards.forEach(card => {

            const originalCategory =
                (card.dataset.category || "")
                    .toLowerCase();

            const category =
                aliases[originalCategory] ||
                originalCategory;

            const text =
                card.textContent.toLowerCase();

            const categoryMatch =
                activeCategory === "all"
                || category === activeCategory;

            const searchMatch = search
                .split(/\s+/)
                .every(word => text.includes(word));

            const show =
                categoryMatch && searchMatch;

            card.classList.toggle(
                "hidden",
                !show
            );

            if (show) visible++;
        });

        $("noResults")?.classList.toggle(
            "hidden",
            visible !== 0
        );
    }

    $("schemeSearch")?.addEventListener(
        "input",
        filterSchemes
    );

    $("searchButton")?.addEventListener(
        "click",
        filterSchemes
    );

    document.querySelectorAll(
        "#schemes .filter"
    ).forEach(button => {

        button.addEventListener("click", () => {

            activeCategory =
                button.dataset.category || "all";

            document.querySelectorAll(
                "#schemes .filter"
            ).forEach(item => {

                item.classList.toggle(
                    "active",
                    item === button
                );
            });

            filterSchemes();
        });
    });

    window.addEventListener(
        "jan:schemesloaded",
        filterSchemes
    );


    // ================= ELIGIBILITY CHECKER =================

    $("eligibilityForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            const age = Number($("userAge").value);

            const income = Number($("userIncome").value);

            const category = $("userCategory").value;

            const result = $("eligibilityResult");

            if (!result) return;

            if (
                !Number.isFinite(age)
                || age < 1
                || age > 120
                || !Number.isFinite(income)
                || income < 0
            ) {

                result.textContent = t(

                    "Please enter valid information.",

                    "कृपया सही जानकारी दर्ज करें।"

                );

                result.classList.add("show");

                return;
            }

            const suggestions = [];

            if (category === "student") {

                suggestions.push(

                    t(
                        "UP Scholarship",
                        "यूपी छात्रवृत्ति"
                    ),

                    t(
                        "National Scholarship Portal",
                        "राष्ट्रीय छात्रवृत्ति पोर्टल"
                    )

                );
            }

            if (category === "farmer") {

                suggestions.push(

                    t(
                        "PM Kisan Samman Nidhi",
                        "पीएम किसान सम्मान निधि"
                    ),

                    t(
                        "PM Fasal Bima Yojana",
                        "प्रधानमंत्री फसल बीमा योजना"
                    )

                );
            }

            if (category === "women") {

                suggestions.push(

                    t(
                        "PM Ujjwala Yojana",
                        "प्रधानमंत्री उज्ज्वला योजना"
                    ),

                    t(
                        "Women Welfare Schemes",
                        "महिला कल्याण योजनाएँ"
                    )

                );
            }

            if (age >= 60) {

                suggestions.push(

                    t(
                        "Old Age Pension Schemes",
                        "वृद्धावस्था पेंशन योजनाएँ"
                    )

                );
            }

            if (age < 18) {

                suggestions.push(

                    t(
                        "Child Welfare and Education Schemes",
                        "बाल कल्याण एवं शिक्षा योजनाएँ"
                    )

                );
            }

            if (category === "worker") {

                suggestions.push(

                    t(
                        "Labour Welfare Schemes",
                        "श्रमिक कल्याण योजनाएँ"
                    )

                );
            }

            if (income <= 250000) {

                suggestions.push(

                    t(
                        "Explore income-based welfare schemes",
                        "आय आधारित कल्याण योजनाएँ देखें"
                    )

                );
            }

            result.replaceChildren();

            const title =
                document.createElement("strong");

            title.textContent = t(

                "Suggested schemes to explore:",

                "देखने के लिए सुझाई गई योजनाएँ:"

            );

            result.append(title);

            const list =
                document.createElement("ul");

            const unique = [...new Set(suggestions)];

            if (!unique.length) {

                unique.push(

                    t(
                        "Explore the complete scheme directory.",
                        "संपूर्ण योजना निर्देशिका देखें।"
                    )

                );
            }

            unique.forEach(name => {

                const li =
                    document.createElement("li");

                li.textContent = name;

                list.append(li);
            });

            result.append(list);

            const note =
                document.createElement("p");

            note.textContent = t(

                "These are suggestions, not confirmed eligibility. Check official scheme rules.",

                "ये केवल सुझाव हैं, पात्रता की पुष्टि नहीं। आधिकारिक नियम देखें।"

            );

            result.append(note);

            const link =
                document.createElement("a");

            link.href = "#janFullCatalog";

            link.className = "btn primary";

            link.textContent = t(
                "Explore Schemes",
                "योजनाएँ देखें"
            );

            result.append(link);

            result.classList.add("show");

        }
    );


    // ================= DOCUMENT CHECKLIST =================

    const checklist = Array.from(

        document.querySelectorAll(
            '#checklist input[type="checkbox"]'
        )

    );

    function updateProgress() {

        const completed = checklist.filter(
            checkbox => checkbox.checked
        ).length;

        const percentage = checklist.length

            ? Math.round(
                completed / checklist.length * 100
            )

            : 0;

        if ($("progressBar")) {

            $("progressBar").style.width =
                percentage + "%";
        }

        if ($("progressText")) {

            $("progressText").textContent = t(

                `${percentage}% completed (${completed}/${checklist.length})`,

                `${percentage}% पूर्ण (${completed}/${checklist.length})`

            );
        }

        localStorage.setItem(

            "janChecklist",

            JSON.stringify(
                checklist.map(item => item.checked)
            )
        );

        window.dispatchEvent(

            new CustomEvent("jan:checklistchange", {

                detail: {

                    completed,
                    total: checklist.length,
                    percentage
                }
            })
        );
    }

    try {

        const saved = JSON.parse(
            localStorage.getItem("janChecklist")
            || "[]"
        );

        if (Array.isArray(saved)) {

            checklist.forEach((item, index) => {

                item.checked = saved[index] === true;

            });
        }

    } catch {

        // Ignore invalid stored data.
    }

    checklist.forEach(item => {

        item.addEventListener(
            "change",
            updateProgress
        );
    });

    $("resetChecklist")?.addEventListener(
        "click",
        () => {

            checklist.forEach(item => {

                item.checked = false;

            });

            updateProgress();
        }
    );


    // ================= CHAT MESSAGE RENDERING =================

    const chatMessages = $("chatMessages");

    function safeURL(value) {

        try {

            const url = new URL(value);

            if (url.username || url.password) {

                return null;
            }

            return ["http:", "https:"]
                .includes(url.protocol)
                ? url.href : null;

        } catch {

            return null;
        }
    }

    function addMessage(
        message,
        role = "bot",
        sources = []
    ) {

        const bubble =
            document.createElement("div");

        bubble.className = "message " +

            (role === "user"
                ? "user-message"
                : "bot-message");

        const text =
            document.createElement("div");

        text.textContent = String(message);

        bubble.append(text);

        if (Array.isArray(sources) && sources.length) {

            const sourceBox =
                document.createElement("div");

            sourceBox.className = "chat-sources";

            sourceBox.style.marginTop = "15px";

            const title =
                document.createElement("strong");

            title.textContent = t(

                "Official Sources",
                "आधिकारिक स्रोत"

            );

            sourceBox.append(title);

            const list =
                document.createElement("ul");

            const seen = new Set();

            sources.forEach(source => {

                const url = safeURL(source?.url);

                if (!url || seen.has(url)) return;

                seen.add(url);

                const item =
                    document.createElement("li");

                const link =
                    document.createElement("a");

                link.href = url;

                link.target = "_blank";

                link.rel = "noopener noreferrer";

                link.textContent =
                    source.name || url;

                item.append(link);

                list.append(item);
            });

            if (list.children.length) {

                sourceBox.append(list);

                bubble.append(sourceBox);
            }
        }

        chatMessages?.append(bubble);

        if (chatMessages) {

            chatMessages.scrollTop =
                chatMessages.scrollHeight;
        }

        return bubble;
    }


    // ================= OFFLINE FAQ =================

    function offlineFAQ(question) {

        const q = question.toLowerCase();

        const has = words =>
            words.some(word => q.includes(word));

        if (has(["kisan", "farmer", "किसान"])) {

            return {

                reply: t(

                    "PM Kisan provides financial assistance to eligible farmer families. Check current eligibility and registration requirements on the official portal.",

                    "पीएम किसान योजना पात्र किसान परिवारों को आर्थिक सहायता प्रदान करती है। पात्रता और पंजीकरण की जानकारी आधिकारिक पोर्टल पर देखें।"

                ),

                sources: [

                    {
                        name: "PM Kisan",
                        url: "https://pmkisan.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "scholarship",
            "student",
            "छात्रवृत्ति",
            "विद्यार्थी"
        ])) {

            return {

                reply: t(

                    "Eligible students can explore UP Scholarship and National Scholarship Portal schemes. Requirements depend on education, income and category.",

                    "पात्र विद्यार्थी यूपी छात्रवृत्ति और राष्ट्रीय छात्रवृत्ति पोर्टल की योजनाएँ देख सकते हैं। पात्रता शिक्षा, आय और श्रेणी पर निर्भर करती है।"

                ),

                sources: [

                    {
                        name: "UP Scholarship",
                        url: "https://scholarship.up.gov.in/"
                    },

                    {
                        name: "NSP",
                        url: "https://scholarships.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "ayushman",
            "health",
            "hospital",
            "आयुष्मान",
            "स्वास्थ्य"
        ])) {

            return {

                reply: t(

                    "Ayushman Bharat provides healthcare assistance to eligible beneficiaries. Verify eligibility through the official portal.",

                    "आयुष्मान भारत पात्र लाभार्थियों को स्वास्थ्य सहायता प्रदान करता है। आधिकारिक पोर्टल पर पात्रता जांचें।"

                ),

                sources: [

                    {
                        name: "Ayushman Bharat",
                        url: "https://pmjay.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "awas",
            "housing",
            "house",
            "आवास"
        ])) {

            return {

                reply: t(

                    "PM Awas Yojana provides housing assistance under applicable rural and urban scheme rules.",

                    "प्रधानमंत्री आवास योजना ग्रामीण और शहरी योजना के लागू नियमों के अनुसार आवास सहायता प्रदान करती है।"

                ),

                sources: [

                    {
                        name: "PMAY Urban",
                        url: "https://pmay-urban.gov.in/"
                    },

                    {
                        name: "PMAY Gramin",
                        url: "https://pmayg.nic.in/"
                    }

                ]
            };
        }

        if (has([
            "ujjwala",
            "lpg",
            "उज्ज्वला",
            "गैस"
        ])) {

            return {

                reply: t(

                    "PM Ujjwala Yojana provides LPG connection assistance to eligible households. Verify current requirements on the official website.",

                    "प्रधानमंत्री उज्ज्वला योजना पात्र परिवारों को एलपीजी कनेक्शन सहायता प्रदान करती है। वर्तमान नियम आधिकारिक वेबसाइट पर देखें।"

                ),

                sources: [

                    {
                        name: "PM Ujjwala",
                        url: "https://www.pmuy.gov.in/"
                    }

                ]
            };
        }

        if (has([
            "document",
            "दस्तावेज",
            "कागज"
        ])) {

            return {

                reply: t(

                    "Common documents may include identity proof, income certificate, residence certificate and scheme-specific documents. Use the document checklist.",

                    "सामान्य दस्तावेजों में पहचान प्रमाण, आय प्रमाण पत्र, निवास प्रमाण पत्र और योजना संबंधी दस्तावेज शामिल हो सकते हैं। दस्तावेज सूची देखें।"

                ),

                sources: []
            };
        }

        if (
            /^(hello|hi|hey|namaste|नमस्ते)[ !.?]*$/i
                .test(q.trim())
        ) {

            return {

                reply: t(

                    "Namaste! I am UP JanSahayak. Ask me about government schemes.",

                    "नमस्ते! मैं यूपी जनसहायक हूँ। सरकारी योजनाओं के बारे में पूछें।"

                ),

                sources: []
            };
        }

        return {

            reply: t(

                "Detailed information is currently unavailable offline. Please start the backend or visit the official scheme directory.",

                "विस्तृत जानकारी अभी ऑफलाइन उपलब्ध नहीं है। बैकएंड शुरू करें या आधिकारिक योजना निर्देशिका देखें।"

            ),

            sources: [

                {
                    name: "MyScheme",
                    url: "https://www.myscheme.gov.in/"
                }

            ]
        };
    }


    // ================= TEXT TO SPEECH =================

    function stopSpeaking() {

        window.speechSynthesis?.cancel();
    }

    function liveVoiceActive() {

        return $("liveVoiceStart")?.disabled === true;
    }

    function speakText(text) {

        if (
            !voiceReplies
            || !("speechSynthesis" in window)
            || !text
            || liveVoiceActive()
        ) {

            return;
        }

        window.JanVoiceNavigation?.stop?.();

        stopRecognition();

        stopSpeaking();

        const cleaned = String(text)

            .replace(/https?:\/\/\S+/g, "")

            .replace(/[*#`]/g, "")

            .trim();

        if (!cleaned) return;

        const speech =
            new SpeechSynthesisUtterance(cleaned);

        const hindi =
            /[\u0900-\u097F]/.test(cleaned);

        speech.lang = hindi ? "hi-IN" : "en-IN";

        speech.rate = 0.95;

        const voices =
            speechSynthesis.getVoices();

        const preferred = voices.find(

            voice =>
                voice.lang.toLowerCase()
                === speech.lang.toLowerCase()

        );

        if (preferred) {

            speech.voice = preferred;
        }

        speech.onstart = () => {

            setVoiceStatus(
                t("Speaking...", "बोल रहा है...")
            );
        };

        speech.onend = () => {

            setVoiceStatus(
                t("Ready", "तैयार")
            );
        };

        speech.onerror = () => {

            setVoiceStatus(
                t(
                    "Voice playback stopped.",
                    "आवाज बंद है।"
                )
            );
        };

        speechSynthesis.speak(speech);
    }

    function updateVoiceButton() {

        if (!$("speakToggle")) return;

        $("speakToggle").textContent = voiceReplies

            ? t("Voice ON", "आवाज चालू")

            : t("Voice OFF", "आवाज बंद");

        $("speakToggle").setAttribute(

            "aria-pressed",

            String(voiceReplies)

        );
    }

    $("speakToggle")?.addEventListener(
        "click",
        () => {

            voiceReplies = !voiceReplies;

            if (!voiceReplies) {

                stopSpeaking();
            }

            updateVoiceButton();
        }
    );

    $("stopVoice")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            setVoiceStatus(

                t(
                    "Voice stopped.",
                    "आवाज बंद कर दी गई।"
                )

            );
        }
    );

    $("repeatVoice")?.addEventListener(
        "click",
        () => {

            if (!lastBotReply) return;

            voiceReplies = true;

            updateVoiceButton();

            speakText(lastBotReply);
        }
    );


    // ================= RAG CHAT API =================

    function setVoiceStatus(message) {

        if ($("voiceStatus")) {

            $("voiceStatus").textContent = message;
        }
    }

    function setProcessing(value) {

        isProcessing = value;

        const sendButton = $("chatForm")

            ?.querySelector('button[type="submit"]');

        if (sendButton) {

            sendButton.disabled = value;
        }

        if ($("voiceButton")) {

            $("voiceButton").disabled = value;
        }

        if ($("resetChat")) {

            $("resetChat").disabled = value;
        }
    }

    async function sendChatMessage(question) {

        const message = String(question).trim();

        if (
            !message
            || isProcessing
            || message.length > 4000
        ) {

            return;
        }

        stopSpeaking();

        stopRecognition();

        setProcessing(true);

        addMessage(message, "user");

        if ($("chatInput")) {

            $("chatInput").value = "";
        }

        const requestLanguage = currentLanguage;

        const loading = addMessage(

            t(

                "Finding relevant information...",

                "संबंधित जानकारी खोज रहा है..."

            )
        );

        const progressTimer = setTimeout(() => {

            loading.textContent = t(

                "Checking scheme information...",

                "योजना की जानकारी जांची जा रही है..."

            );

        }, 10000);

        try {

            const data = await apiRequest(

                "/api/chat",

                {

                    method: "POST",

                    headers: {

                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify({

                        message,

                        language: requestLanguage,

                        session_id: sessionId

                    })
                },

                30000

            );

            if (
                data.status !== "success"
                || typeof data.reply !== "string"
                || !data.reply.trim()
            ) {

                throw new Error(
                    "Invalid chatbot response"
                );
            }

            if (validSessionId(data.session_id)) {

                sessionId = data.session_id;

                sessionStorage.setItem(
                    "janSessionId",
                    sessionId
                );
            }

            loading.remove();

            lastBotReply = data.reply;

            addMessage(

                data.reply,

                "bot",

                data.sources || []

            );

            console.log(

                "JANSAHAYAK RESPONSE",

                {

                    source: data.source,

                    model: data.model,

                    responseTime: data.response_time,

                    memoryUsed: data.memory_used

                }
            );

            window.dispatchEvent(

                new CustomEvent("jan:chatresponse", {

                    detail: {

                        source: data.source,

                        responseTime:
                            data.response_time

                    }
                })
            );

            speakText(data.reply);

        } catch (error) {

            loading.remove();

            console.error("CHAT ERROR:", error);

            const fallback = offlineFAQ(message);

            const reply = t(

                "Offline assistance:\n\n",

                "ऑफलाइन सहायता:\n\n"

            ) + fallback.reply;

            lastBotReply = fallback.reply;

            addMessage(

                reply,

                "bot",

                fallback.sources

            );

            speakText(fallback.reply);

        } finally {

            clearTimeout(progressTimer);

            setProcessing(false);
        }
    }

    window.JanSahayak.ask = sendChatMessage;

    $("chatForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            sendChatMessage(
                $("chatInput")?.value || ""
            );
        }
    );


    // ================= SPEECH RECOGNITION =================

    const SpeechRecognition =

        window.SpeechRecognition ||

        window.webkitSpeechRecognition;

    function stopRecognition() {

        recognitionGeneration++;

        recognitionActive = false;

        if (recognition) {

            try {

                recognition.abort();

            } catch {

                // Recognition already stopped.
            }

            recognition = null;
        }
    }

    function startRecognition() {

        if (isProcessing) return;

        if (recognitionActive) {

            stopRecognition();

            setVoiceStatus(

                t(
                    "Microphone stopped.",
                    "माइक्रोफोन बंद है।"
                )
            );

            return;
        }

        if (!SpeechRecognition) {

            setVoiceStatus(

                t(

                    "Speech recognition unavailable. Try Chrome or Edge.",

                    "वॉइस पहचान उपलब्ध नहीं है। Chrome या Edge इस्तेमाल करें।"

                )
            );

            return;
        }

        if (liveVoiceActive()) {

            setVoiceStatus(

                t(

                    "Stop Live AI before using the chatbot microphone.",

                    "चैटबॉट माइक्रोफोन इस्तेमाल करने से पहले लाइव AI बंद करें।"

                )
            );

            return;
        }

        window.JanVoiceNavigation?.stop?.();

        $("navStop")?.click();

        stopSpeaking();

        stopRecognition();

        const generation =
            recognitionGeneration;

        const instance =
            new SpeechRecognition();

        recognition = instance;

        instance.lang =

            currentLanguage === "hi"

                ? "hi-IN" : "en-IN";

        instance.continuous = false;

        instance.interimResults = true;

        instance.maxAlternatives = 1;

        let finalTranscript = "";
        let recognitionFailed = false;

        instance.onstart = () => {

            if (
                generation !== recognitionGeneration
            ) return;

            recognitionActive = true;

            setVoiceStatus(

                t(
                    "Listening... Speak now.",
                    "सुन रहा है... अब बोलें।"
                )
            );
        };

        instance.onresult = event => {

            if (
                generation !== recognitionGeneration
            ) return;

            let interim = "";

            finalTranscript = "";

            for (let i = 0;
                i < event.results.length;
                i++) {

                const transcript =
                    event.results[i][0].transcript;

                if (event.results[i].isFinal) {

                    finalTranscript += transcript + " ";

                } else {

                    interim += transcript;
                }
            }

            if ($("chatInput")) {

                $("chatInput").value =

                    (finalTranscript + interim).trim();
            }
        };

        instance.onerror = event => {

            if (
                generation !== recognitionGeneration
            ) return;

            finalTranscript = "";

            recognitionActive = false;

            recognitionFailed = true;

            setVoiceStatus(

                t(

                    "Microphone error: " + event.error,

                    "माइक्रोफोन त्रुटि: " + event.error

                )
            );
        };

        instance.onend = () => {

            if (
                generation !== recognitionGeneration
            ) return;

            recognitionActive = false;

            recognition = null;

            if (recognitionFailed) return;

            if (finalTranscript.trim()) {

                sendChatMessage(
                    finalTranscript.trim()
                );

            } else {

                setVoiceStatus(
                    t("Ready", "तैयार")
                );
            }
        };

        try {

            recognitionActive = true;

            instance.start();

        } catch {

            recognitionActive = false;

            recognition = null;

            setVoiceStatus(

                t(

                    "Unable to start microphone.",

                    "माइक्रोफोन शुरू नहीं हो सका।"

                )
            );
        }
    }

    $("voiceButton")?.addEventListener(
        "click",
        startRecognition
    );


    // ================= RESET CONVERSATION =================

    $("resetChat")?.addEventListener(
        "click",
        async () => {

            if (isProcessing) return;

            stopSpeaking();

            stopRecognition();

            setProcessing(true);

            try {

                const data = await apiRequest(

                    "/api/chat/reset",

                    {

                        method: "POST",

                        headers: {

                            "Content-Type":
                                "application/json"

                        },

                        body: JSON.stringify({

                            session_id: sessionId

                        })
                    },

                    5000
                );

                sessionId =

                    validSessionId(data.session_id)

                        ? data.session_id

                        : createSessionId();

            } catch {

                sessionId = createSessionId();

            } finally {

                sessionStorage.setItem(

                    "janSessionId",

                    sessionId

                );

                chatMessages?.replaceChildren();

                lastBotReply = "";

                addMessage(

                    t(

                        "Namaste! A new conversation has started. How can I help you?",

                        "नमस्ते! नई बातचीत शुरू हो गई है। मैं आपकी क्या सहायता कर सकता हूँ?"

                    )
                );

                setProcessing(false);
            }
        }
    );


    // ================= LIVE AI PANEL =================

    const liveDetails = $("liveVoiceDetails");

    function stopNavigationVoice() {

        window.JanVoiceNavigation?.stop?.();

        $("navStop")?.click();
    }

    function openLivePanel() {

        stopSpeaking();

        stopRecognition();

        stopNavigationVoice();

        const navDetails =

            $("janHandsFree")

                ?.querySelector("details");

        if (navDetails) {

            navDetails.open = false;
        }

        if (liveDetails) {

            liveDetails.open = true;

            $("liveVoiceStart")?.focus({

                preventScroll: true

            });
        }
    }

    $("openLiveVoice")?.addEventListener(
        "click",
        openLivePanel
    );

    $("chatLiveVoice")?.addEventListener(
        "click",
        openLivePanel
    );

    liveDetails?.addEventListener("toggle", () => {

        if (!liveDetails.open) {

            if (liveVoiceActive()) {

                $("liveVoiceStop")?.click();
            }

        } else {

            stopNavigationVoice();

            stopSpeaking();

            stopRecognition();

            const navDetails =

                $("janHandsFree")

                    ?.querySelector("details");

            if (navDetails) {

                navDetails.open = false;
            }
        }
    });

    $("liveVoiceStart")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            stopRecognition();

            stopNavigationVoice();

        },
        true
    );


    // ================= MICROPHONE COORDINATION =================

    function initializeVoiceCoordination() {

        const navDetails =

            $("janHandsFree")

                ?.querySelector("details");

        if (!navDetails) return;

        if (navDetails.dataset.janCoordinated) return;

        navDetails.dataset.janCoordinated = "true";

        navDetails.open = false;

        navDetails.addEventListener("toggle", () => {

            if (navDetails.open) {

                if (liveDetails?.open) {

                    liveDetails.open = false;
                }

                stopSpeaking();

                stopRecognition();

            } else {

                stopNavigationVoice();
            }
        });

        $("navActivate")?.addEventListener(
            "click",
            () => {

                stopSpeaking();

                stopRecognition();

            },
            true
        );
    }

    initializeVoiceCoordination();

    const panelObserver = new MutationObserver(() => {

        if ($("janHandsFree")) {

            initializeVoiceCoordination();

            panelObserver.disconnect();
        }
    });

    if (!$("janHandsFree")) {

        panelObserver.observe(body, {

            childList: true,

            subtree: true

        });
    }


    // ================= SCHEME DETAILS MODAL =================

    const schemeModal = $("schemeModal");

    $("schemeModalClose")?.addEventListener(
        "click",
        () => {

            stopSpeaking();

            if (schemeModal?.open) {

                schemeModal.close();
            }
        }
    );

    schemeModal?.addEventListener(
        "click",
        event => {

            if (event.target === schemeModal) {

                schemeModal.close();
            }
        }
    );

    schemeModal?.addEventListener(
        "close",
        stopSpeaking
    );


    // ================= DEMO LOGIN =================

    const loginModal = $("loginModal");

    let previousFocus = null;

    function openLogin() {

        previousFocus = document.activeElement;

        loginModal?.classList.remove("hidden");

        $("loginEmail")?.focus();
    }

    function closeLogin() {

        loginModal?.classList.add("hidden");

        previousFocus?.focus();
    }

    $("loginOpen")?.addEventListener(
        "click",
        openLogin
    );

    $("loginClose")?.addEventListener(
        "click",
        closeLogin
    );

    loginModal?.addEventListener(
        "click",
        event => {

            if (event.target === loginModal) {

                closeLogin();
            }
        }
    );

    document.addEventListener("keydown", event => {

        if (event.key === "Escape") {

            closeMenu();

            if (
                loginModal &&
                !loginModal.classList.contains("hidden")
            ) {

                closeLogin();
            }
        }
    });

    $("loginForm")?.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            // Demo session only.
            // No real credentials are transmitted.

            sessionStorage.setItem(

                "janDemoLogin",

                "true"

            );

            if ($("loginPassword")) {

                $("loginPassword").value = "";
            }

            if ($("loginMessage")) {

                $("loginMessage").textContent = t(

                    "Demo session started. No real authentication or government login was performed.",

                    "डेमो सत्र शुरू हो गया है। वास्तविक सरकारी लॉगिन नहीं किया गया है।"

                );
            }

            closeLogin();

            window.dispatchEvent(

                new CustomEvent("jan:demologin")

            );

            if (!window.JanPageNavigation) {

                $("citizenDashboard")?.scrollIntoView({

                    behavior: scrollBehavior(),

                    block: "start"

                });
            }
        }
    );


    // ================= BACKEND HEALTH =================

    let backendConnected = null;

    function renderBackendStatus() {

        const status = $("chatConnectionStatus");

        if (!status) return;

        status.textContent = backendConnected

            ? t(

                "Citizen Assistance Connected",

                "नागरिक सहायता कनेक्टेड"

            )

            : t(

                "Offline FAQ mode available",

                "ऑफलाइन सहायता उपलब्ध है"

            );
    }

    async function checkBackend() {

        try {

            const data = await apiRequest(

                "/api/health",

                {},

                5000

            );

            const healthy =

                data.status === "healthy"

                || data.status === "success";

            if (!healthy) {

                throw new Error(
                    "Backend unavailable"
                );
            }

            backendConnected = true;

            renderBackendStatus();

            window.dispatchEvent(

                new CustomEvent("jan:backendstatus", {

                    detail: {

                        connected: true,

                        data

                    }
                })
            );

        } catch {

            backendConnected = false;

            renderBackendStatus();

            window.dispatchEvent(

                new CustomEvent("jan:backendstatus", {

                    detail: {

                        connected: false

                    }
                })
            );
        }
    }

    window.JanSahayak.checkBackend = checkBackend;


    // ================= SCHEME COUNT =================

    async function updateSchemeCount() {

        try {

            const data = await apiRequest(

                "/",

                {},

                5000

            );

            if (

                Number.isInteger(
                    data.knowledge_base_schemes
                )

                && $("schemeCount")

            ) {

                $("schemeCount").textContent =

                    data.knowledge_base_schemes;
            }

        } catch {

            // Catalog module can update count later.
        }
    }


    // ================= FOOTER =================

    if ($("year")) {

        $("year").textContent =

            new Date().getFullYear();
    }


    // ================= CLEANUP =================

    window.addEventListener("pagehide", () => {

        stopSpeaking();

        stopRecognition();

        stopNavigationVoice();

        if (liveVoiceActive()) {

            $("liveVoiceStop")?.click();
        }

        panelObserver.disconnect();
    });


    // ================= INITIALIZATION =================

    updateLanguage();

    updateVoiceButton();

    checkBackend();

    updateSchemeCount();

    console.log(

        "UP JANSAHAYAK MAIN CONTROLLER READY"

    );

});


/* ==========================================
   PREMIUM HOMEPAGE NAVIGATION
   SAME PAGE SERVICES + DISHA AI SUPPORT
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const $ = id => document.getElementById(id);

    const serviceIds = [

        "janFullCatalog",

        "eligibility",

        "familyRecommendation",

        "applicationAssistant",

        "applicationTracking",

        "documents",

        "chatbot",

        "citizenDashboard",

        "official"

    ];

    let activeService = null;

    const boundSections = new WeakSet();

    const nativeScroll =
        Element.prototype.scrollIntoView;

    const scrollBehavior = () =>

        window.matchMedia(

            "(prefers-reduced-motion: reduce)"

        ).matches ? "auto" : "smooth";


    // ================= HIDE REDUNDANT ITEMS =================

    const style = document.createElement("style");

    style.textContent = `

        #janHandsFree {
            display: none !important;
        }

        .service-stats,
        .hero-person {
            display: none !important;
        }

    `;

    document.head.append(style);


    // ================= SMART SCROLL OFFSET =================

    function updateScrollOffset() {

        const header =
            document.querySelector(".main-header");

        const offset = header

            ? Math.ceil(
                header.getBoundingClientRect().height
            ) + 15

            : 120;

        serviceIds.forEach(id => {

            const section = $(id);

            if (section) {

                section.style.scrollMarginTop =
                    offset + "px";
            }
        });

        const resultBar = document.querySelector(

            "#janFullCatalog .jc-result-bar"

        );

        if (resultBar) {

            resultBar.style.scrollMarginTop =
                offset + "px";
        }
    }

    updateScrollOffset();

    window.addEventListener(
        "resize",
        updateScrollOffset
    );

    window.addEventListener(
        "jan:languagechange",
        updateScrollOffset
    );

    window.addEventListener(
        "jan:schemesloaded",
        updateScrollOffset
    );

    const header =
        document.querySelector(".main-header");

    let headerObserver = null;

    if (header && "ResizeObserver" in window) {

        headerObserver = new ResizeObserver(

            updateScrollOffset

        );

        headerObserver.observe(header);
    }


    // ================= SERVICE VISIBILITY =================

    function hideServices(except = null) {

        serviceIds.forEach(id => {

            const section = $(id);

            if (section) {

                section.hidden = id !== except;
            }
        });
    }

    function revealService(id) {

        const target = $(id);

        if (!target) return null;

        activeService = id;

        hideServices(id);

        target.hidden = false;

        updateScrollOffset();

        return target;
    }


    // ================= OPEN SERVICE =================

    function openService(id) {

        if (id === "schemes") {

            id = "janFullCatalog";
        }

        if (id === "home") {

            showHome();

            return true;
        }

        if (!serviceIds.includes(id)) {

            return false;
        }

        const target = revealService(id);

        if (!target) return false;

        requestAnimationFrame(() => {

            if (activeService !== id) return;

            nativeScroll.call(target, {

                behavior: scrollBehavior(),

                block: "start"

            });

        });

        return true;
    }


    // ================= HOMEPAGE =================

    function showHome() {

        activeService = null;

        hideServices();

        window.scrollTo({

            top: 0,

            behavior: scrollBehavior()

        });
    }


    // ================= UPDATE OLD DIRECTORY LINKS =================

    function updateDirectoryLinks() {

        document.querySelectorAll(

            'a[href="all-schemes.html"]'

        ).forEach(link => {

            link.setAttribute(

                "href",

                "#janFullCatalog"

            );
        });
    }

    updateDirectoryLinks();


    // ================= DIRECT SCROLL COMPATIBILITY =================

    function bindSectionScrolling() {

        serviceIds.forEach(id => {

            const section = $(id);

            if (!section) return;

            if (boundSections.has(section)) return;

            boundSections.add(section);

            section.hidden = id !== activeService;

            section.scrollIntoView = function(options) {

                if (section.hidden) {

                    revealService(id);
                }

                nativeScroll.call(

                    section,

                    options ?? {

                        behavior: scrollBehavior(),

                        block: "start"

                    }

                );
            };

        });
    }

    bindSectionScrolling();


    // ================= NAVIGATION LINKS =================

    document.addEventListener("click", event => {

        if (!(event.target instanceof Element)) {

            return;
        }

        if (

            event.button !== 0

            || event.ctrlKey

            || event.metaKey

            || event.shiftKey

            || event.altKey

        ) {

            return;
        }

        const link = event.target.closest(

            'a[href^="#"], a[href="all-schemes.html"]'

        );

        if (!link) return;

        // The catalog's own View All handler
        // already reveals and scrolls its section.

        if (event.defaultPrevented) return;

        const href = link.getAttribute("href");

        let id = href === "all-schemes.html"

            ? "janFullCatalog"

            : href.slice(1);

        if (id === "schemes") {

            id = "janFullCatalog";
        }

        if (id === "home") {

            event.preventDefault();

            showHome();

            history.replaceState(

                null,

                "",

                "#home"

            );

        } else if (serviceIds.includes(id)) {

            if (!openService(id)) return;

            event.preventDefault();

            history.replaceState(

                null,

                "",

                "#" + id

            );

        } else {

            return;
        }

        $("navigation")?.classList.remove("open");

        $("menuToggle")?.setAttribute(

            "aria-expanded",

            "false"

        );

    });


    // ================= APPLICATION NAVIGATION =================

    window.addEventListener(

        "jan:schemeapply",

        () => openService("applicationAssistant")

    );

    window.addEventListener(

        "jan:trackapplication",

        () => openService("applicationTracking")

    );

    window.addEventListener(

        "jan:demologin",

        () => openService("citizenDashboard")

    );


    // ================= DYNAMIC MODULE SUPPORT =================

    const serviceObserver = new MutationObserver(

        mutations => {

            const addedNodes = mutations.some(

                item => item.addedNodes.length > 0

            );

            if (!addedNodes) return;

            bindSectionScrolling();

            if (

                !activeService &&

                serviceIds.includes(location.hash.slice(1)) &&

                $(location.hash.slice(1))

            ) {

                handleHash();
            }
        }

    );

    const main = document.querySelector("main");

    if (main) {

        serviceObserver.observe(main, {

            childList: true,

            subtree: true

        });
    }


    // ================= DIRECT HASH SUPPORT =================

    function handleHash() {

        let id = location.hash.slice(1);

        if (id === "schemes") {

            id = "janFullCatalog";
        }

        if (!id || id === "home") {

            showHome();

            return;
        }

        if (serviceIds.includes(id)) {

            openService(id);
        }
    }

    window.addEventListener(

        "hashchange",

        handleHash

    );


    // ================= SHARED DISHA NAVIGATION =================

    window.JanPageNavigation = {

        open: openService,

        home: showHome,

        reveal: id => Boolean(revealService(id)),

        getActive: () => activeService

    };


    // ================= INITIAL HOMEPAGE =================

    hideServices();

    handleHash();

    window.addEventListener("pagehide", event => {

        if (!event.persisted) {

            serviceObserver.disconnect();

            headerObserver?.disconnect();
        }

    });

    console.log(

        "JANSAHAYAK PREMIUM NAVIGATION READY"

    );

});

/* ==========================================
   END OF MAIN WEBSITE CONTROLLER
========================================== */