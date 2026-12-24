document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    // ================= CONFIGURATION =================

    const API = (
        window.JAN_CONFIG?.API_BASE_URL
        || (["localhost", "127.0.0.1"].includes(window.location.hostname)
            ? "http://127.0.0.1:5000"
            : window.location.origin)
    ).replace(/\/+$/, "");

    const $ = id => document.getElementById(id);

    const section = $("citizenDashboard");

    const mount = $("dashboardContent");

    if (!section || !mount) return;

    if (mount.dataset.initialized === "true") return;

    mount.dataset.initialized = "true";

    let refreshing = false;

    let renderTimer = null;

    const state = {

        backend: null,

        schemeCount: null,

        applicationCount: null,

        applications: [],

        family: null,

        documents: {

            completed: 0,

            total: 0,

            percentage: 0
        },

        latestApplication: null,

        chatSource: null,

        responseTime: null,

        liveVoice: false,

        updatedAt: null,

        historyError: false
    };


    // ================= LANGUAGE =================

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
            element.textContent = String(text);
        }

        return element;
    }

    function readStorage(storage, key) {

        try {

            return JSON.parse(
                storage.getItem(key) || "null"
            );

        } catch {

            return null;
        }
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

    function validNumber(value) {

        if (value == null || value === "") {
            return null;
        }

        const number = Number(value);

        return Number.isFinite(number)
            && number >= 0
            ? number : null;
    }

    function displayNumber(value) {

        const number = validNumber(value);

        return number === null
            ? "—"
            : number.toLocaleString("en-IN");
    }

    function formatDate(value) {

        if (!value) return "—";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) {
            return String(value);
        }

        return date.toLocaleString(

            language() === "hi"
                ? "hi-IN"
                : "en-IN"
        );
    }

    function openSection(id) {

        const target = $(id);

        if (!target) return;

        target.scrollIntoView({

            behavior: window.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches ? "auto" : "smooth",

            block: "start"
        });
    }


    // ================= API REQUEST =================

    async function request(path, timeout = 12000) {

        const controller = new AbortController();

        const timer = setTimeout(

            () => controller.abort(),

            timeout
        );

        try {

            const response = await fetch(

                API + path,

                {

                    signal: controller.signal,

                    cache: "no-store"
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


    // ================= SVG ICONS =================

    const icons = {

        schemes: `
            <rect x="3" y="3" width="7" height="7" rx="1"/>
            <rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/>
            <rect x="14" y="14" width="7" height="7" rx="1"/>
        `,

        family: `
            <circle cx="9" cy="7" r="3"/>
            <path d="M3 21v-3a6 6 0 0 1 12 0v3"/>
            <path d="M16 4a3 3 0 0 1 0 6"/>
            <path d="M17 13a5 5 0 0 1 4 5v3"/>
        `,

        documents: `
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <path d="M14 2v6h6"/>
            <path d="m8 15 3 3 5-6"/>
        `,

        applications: `
            <rect x="5" y="4" width="14" height="18" rx="2"/>
            <rect x="9" y="2" width="6" height="4" rx="1"/>
            <path d="M9 11h6M9 15h6M9 19h4"/>
        `,

        search: `
            <circle cx="10" cy="10" r="6"/>
            <path d="m15 15 6 6"/>
        `,

        eligibility: `
            <circle cx="12" cy="12" r="9"/>
            <path d="m8 12 3 3 5-6"/>
        `,

        chatbot: `
            <rect x="3" y="5" width="18" height="13" rx="4"/>
            <path d="M8 18v4l5-4M8 11h.01M16 11h.01"/>
        `,

        voice: `
            <rect x="9" y="2" width="6" height="12" rx="3"/>
            <path d="M5 10v2a7 7 0 0 0 14 0v-2"/>
            <path d="M12 19v3M8 22h8"/>
        `,

        tracking: `
            <circle cx="12" cy="12" r="9"/>
            <circle cx="12" cy="12" r="5"/>
            <circle cx="12" cy="12" r="1"/>
        `,

        refresh: `
            <path d="M20 11a8 8 0 1 0-2 6"/>
            <path d="M20 4v7h-7"/>
        `
    };

    function icon(name) {

        const wrapper = make(
            "span",
            "dash-icon"
        );

        // Only fixed, developer-defined SVG markup.

        wrapper.innerHTML = `

            <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.7"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true">

                ${icons[name] || icons.schemes}

            </svg>
        `;

        return wrapper;
    }


    // ================= DOCUMENT PROGRESS =================

    function updateDocumentState() {

        const checkboxes = Array.from(

            document.querySelectorAll(
                "#checklist input[type='checkbox']"
            )
        );

        const completed = checkboxes.filter(

            checkbox => checkbox.checked

        ).length;

        const total = checkboxes.length;

        state.documents = {

            completed,

            total,

            percentage: total

                ? Math.round(
                    completed / total * 100
                )

                : 0
        };
    }


    // ================= READ EXISTING SESSION =================

    function restoreSession() {

        state.family = readStorage(

            sessionStorage,

            "janFamilySummary"
        );

        state.latestApplication = readStorage(

            sessionStorage,

            "janLastApplication"
        );

        if (!state.latestApplication) {

            const id = sessionStorage.getItem(

                "janLastApplicationId"
            );

            if (id) {

                state.latestApplication = {

                    application_id: id
                };
            }
        }

        updateDocumentState();

        const records =

            window.JanCatalog?.getRecords?.()

            || [];

        const shared =

            window.JanSchemes?.getRecords?.()

            || [];

        if (records.length || shared.length) {

            state.schemeCount =

                records.length || shared.length;
        }
    }


    // ================= METRIC CARD =================

    function metricCard(
        iconName,
        value,
        label,
        description,
        action,
        color
    ) {

        const card = make(

            "button",

            "dash-metric dash-" + color
        );

        card.type = "button";

        card.onclick = action;

        const top = make(

            "div",

            "dash-metric-top"
        );

        top.append(

            icon(iconName),

            make("span", "dash-arrow", "↗")
        );

        card.append(

            top,

            make(
                "strong",
                "dash-metric-value",
                value
            ),

            make(
                "span",
                "dash-metric-label",
                label
            ),

            make(
                "span",
                "dash-metric-description",
                description
            )
        );

        return card;
    }


    // ================= SERVICE STATUS =================

    function statusItem(label, value, status) {

        const item = make(

            "div",

            "dash-status-item"
        );

        const right = make(

            "span",

            "dash-status-value"
        );

        const dot = make(

            "span",

            "dash-status-dot"
        );

        dot.dataset.status = status;

        right.append(

            dot,

            make("span", "", value)
        );

        item.append(

            make("span", "", label),

            right
        );

        return item;
    }


    // ================= QUICK SERVICE =================

    function quickService(
        iconName,
        title,
        description,
        action
    ) {

        const control = make(

            "button",

            "dash-service"
        );

        control.type = "button";

        control.onclick = action;

        const text = make(

            "div",

            "dash-service-text"
        );

        text.append(

            make("strong", "", title),

            make("span", "", description)
        );

        control.append(

            icon(iconName),

            text,

            make("span", "dash-arrow", "→")
        );

        return control;
    }


    // ================= OPEN LIVE AI =================

    function openLiveVoice() {

        window.JanVoiceNavigation?.stop?.();

        const details = $("liveVoiceDetails");

        if (details) {

            details.open = true;

            $("liveVoiceStart")?.focus();

        } else {

            window.location.href = "live_voice.html";
        }
    }


    // ================= TRACK APPLICATION =================

    function trackApplication(id) {

        if (
            !id
            || !/^[A-Za-z0-9_-]{1,128}$/.test(id)
        ) {

            openSection("applicationTracking");

            return;
        }

        openSection("applicationTracking");

        if (window.JanTracking?.track) {

            window.JanTracking.track(id);

        } else {

            const input = $("janTrackId");

            if (input) input.value = id;

            $("janTrackButton")?.click();
        }
    }


    // ================= PANEL HELPER =================

    function createPanel(title, description) {

        const panel = make(

            "article",

            "dash-panel"
        );

        const header = make(

            "div",

            "dash-panel-header"
        );

        header.append(

            make("h3", "", title),

            make("p", "", description)
        );

        panel.append(header);

        return panel;
    }


    // ================= FAMILY RECOMMENDATIONS =================

    function renderFamilyPanel() {

        const panel = createPanel(

            t(

                "Family Recommendations",

                "परिवार योजना सुझाव"
            ),

            t(

                "Latest demo family analysis",

                "नवीनतम डेमो परिवार विश्लेषण"
            )
        );

        if (!state.family) {

            panel.append(

                make(

                    "p",

                    "dash-empty",

                    t(

                        "Load a demo family to discover personalized scheme recommendations.",

                        "व्यक्तिगत योजना सुझावों के लिए डेमो परिवार लोड करें।"
                    )
                ),

                button(

                    t(

                        "Explore Family Recommendations",

                        "परिवार सुझाव देखें"
                    ),

                    "btn primary",

                    () => openSection(
                        "familyRecommendation"
                    )
                )
            );

            return panel;
        }

        const family = state.family;

        const grid = make(

            "div",

            "dash-family-grid"
        );

        const fields = [

            [

                family.total_members,

                t("Family Members", "परिवार सदस्य")
            ],

            [

                family.potential_matches,

                t("Potential Matches", "संभावित पात्रता")
            ],

            [

                family.needs_verification,

                t("Need Verification", "सत्यापन आवश्यक")
            ],

            [

                family.not_matched,

                t("Not Matched", "मेल नहीं")
            ]
        ];

        fields.forEach(([value, label]) => {

            const item = make(

                "div",

                "dash-family-item"
            );

            item.append(

                make(
                    "strong",
                    "",
                    displayNumber(value)
                ),

                make("span", "", label)
            );

            grid.append(item);
        });

        panel.append(

            make(

                "p",

                "dash-family-id",

                t("Demo Family: ", "डेमो परिवार: ")

                + (family.family_id || "—")
            ),

            grid,

            make(

                "p",

                "dash-small-note",

                t(

                    "Counts represent member-scheme matches, not unique schemes or confirmed eligibility.",

                    "संख्या सदस्य-योजना मिलान दर्शाती है, अलग-अलग योजनाएँ या अंतिम पात्रता नहीं।"
                )
            ),

            button(

                t("View Recommendations", "सुझाव देखें"),

                "btn secondary",

                () => openSection(
                    "familyRecommendation"
                )
            )
        );

        return panel;
    }


    // ================= DOCUMENT PANEL =================

    function renderDocumentPanel() {

        const panel = createPanel(

            t(

                "Document Readiness",

                "दस्तावेज तैयारी"
            ),

            t(

                "Your general document checklist",

                "आपकी सामान्य दस्तावेज सूची"
            )
        );

        const data = state.documents;

        const percent = Math.max(

            0,

            Math.min(

                100,

                Number(data.percentage) || 0
            )
        );

        const ring = make(

            "div",

            "dash-progress-ring"
        );

        ring.style.setProperty(

            "--dash-progress",

            percent + "%"
        );

        const inner = make(

            "div",

            "dash-progress-inner"
        );

        inner.append(

            make("strong", "", percent + "%"),

            make(

                "span",

                "",

                t("Completed", "पूर्ण")
            )
        );

        ring.append(inner);

        const summary = make(

            "div",

            "dash-document-summary"
        );

        summary.append(

            ring,

            make(

                "p",

                "",

                t(

                    `${data.completed} of ${data.total} documents checked`,

                    `${data.total} में से ${data.completed} दस्तावेज जाँचे गए`
                )
            )
        );

        panel.append(

            summary,

            make(

                "p",

                "dash-small-note",

                t(

                    "Checklist completion does not mean documents have been officially verified.",

                    "सूची पूरी होने का अर्थ आधिकारिक दस्तावेज सत्यापन नहीं है।"
                )
            ),

            button(

                t("Manage Documents", "दस्तावेज प्रबंधित करें"),

                "btn secondary",

                () => openSection("documents")
            )
        );

        return panel;
    }


    // ================= APPLICATION DATA =================

    function applicationName(application) {

        let form = application?.form_data || {};

        if (typeof form === "string") {

            try {

                form = JSON.parse(form);

            } catch {

                form = {};
            }
        }

        return String(

            application?.scheme_name

            || form?.scheme_name

            || t("Demo Application", "डेमो आवेदन")
        );
    }

    function applicationStatus(application) {

        return String(

            application?.application_status

            || application?.status

            || "—"
        );
    }


    // ================= RECENT APPLICATIONS =================

    function renderApplicationsPanel() {

        const panel = createPanel(

            t(

                "Recent Applications",

                "हाल के आवेदन"
            ),

            t(

                "Track locally saved demonstration drafts",

                "स्थानीय डेमो ड्राफ्ट की स्थिति देखें"
            )
        );

        const list = make(

            "div",

            "dash-application-list"
        );

        const records = state.applications.slice(0, 5);

        if (records.length) {

            records.forEach(application => {

                const row = make(

                    "div",

                    "dash-application-row"
                );

                const information = make(

                    "div",

                    "dash-application-info"
                );

                information.append(

                    make(

                        "strong",

                        "",

                        applicationName(application)
                    ),

                    make(

                        "span",

                        "",

                        application.application_id || "—"
                    ),

                    make(

                        "span",

                        "",

                        formatDate(application.created_at)
                    )
                );

                const actions = make(

                    "div",

                    "dash-application-actions"
                );

                actions.append(

                    make(

                        "span",

                        "dash-application-status",

                        applicationStatus(application)
                    ),

                    button(

                        t("Track", "ट्रैक करें"),

                        "btn secondary",

                        () => trackApplication(
                            application.application_id
                        )
                    )
                );

                row.append(

                    icon("applications"),

                    information,

                    actions
                );

                list.append(row);
            });

        } else if (state.latestApplication) {

            const application =
                state.latestApplication;

            const row = make(

                "div",

                "dash-application-row"
            );

            const information = make(

                "div",

                "dash-application-info"
            );

            information.append(

                make(

                    "strong",

                    "",

                    applicationName(application)
                ),

                make(

                    "span",

                    "",

                    application.application_id || "—"
                ),

                make(

                    "span",

                    "",

                    t(

                        "Last saved session record",

                        "पिछला सहेजा गया सत्र रिकॉर्ड"
                    )
                )
            );

            row.append(

                information,

                button(

                    t("Track", "ट्रैक करें"),

                    "btn secondary",

                    () => trackApplication(
                        application.application_id
                    )
                )
            );

            list.append(row);

        } else {

            list.append(

                make(

                    "p",

                    "dash-empty",

                    state.historyError

                        ? t(

                            "Application history unavailable. Refresh to retry.",

                            "आवेदन इतिहास उपलब्ध नहीं है। पुनः प्रयास करें।"
                        )

                        : state.applicationCount === null

                            ? t(

                                "Application history has not been loaded.",

                                "आवेदन इतिहास अभी लोड नहीं हुआ है।"
                            )

                            : t(

                                "No demo applications created yet.",

                                "अभी कोई डेमो आवेदन नहीं बनाया गया है।"
                            )
                )
            );
        }

        panel.append(

            list,

            button(

                t("View Application History", "आवेदन इतिहास देखें"),

                "btn primary",

                () => {

                    openSection("applicationTracking");

                    window.JanTracking?.loadHistory?.();
                }
            )
        );

        return panel;
    }


    // ================= SYSTEM STATUS PANEL =================

    function renderSystemPanel() {

        const panel = createPanel(

            t("System Status", "सिस्टम स्थिति"),

            t(

                "Current service availability",

                "वर्तमान सेवा उपलब्धता"
            )
        );

        const backendLabel =

            state.backend === true

                ? t("Connected", "कनेक्टेड")

                : state.backend === false

                    ? t("Unavailable", "उपलब्ध नहीं")

                    : t("Checking", "जाँच जारी");

        panel.append(

            statusItem(

                t("Flask Backend", "Flask बैकएंड"),

                backendLabel,

                state.backend === true

                    ? "online"

                    : state.backend === false

                        ? "offline"

                        : "unknown"
            ),

            statusItem(

                t("Scheme Catalog", "योजना सूची"),

                state.schemeCount === null

                    ? t("Not verified", "सत्यापित नहीं")

                    : t(

                        `${state.schemeCount} records`,

                        `${state.schemeCount} रिकॉर्ड`
                    ),

                state.schemeCount === null

                    ? "unknown"

                    : "online"
            ),

            statusItem(

                t("Chat Response Source", "चैट उत्तर स्रोत"),

                state.chatSource

                    || t("Not tested", "जाँच नहीं हुई"),

                state.chatSource

                    ? "neutral"

                    : "unknown"
            ),

            statusItem(

                t("Live AI Session", "लाइव AI सत्र"),

                state.liveVoice

                    ? t("Connected", "कनेक्टेड")

                    : t("Standby", "तैयार"),

                state.liveVoice

                    ? "online"

                    : "neutral"
            )
        );

        if (state.responseTime != null) {

            panel.append(

                statusItem(

                    t(

                        "Last Chat Response Time",

                        "पिछले चैट उत्तर का समय"
                    ),

                    String(state.responseTime),

                    "neutral"
                )
            );
        }

        panel.append(

            make(

                "p",

                "dash-small-note",

                t(

                    "A connected backend does not guarantee Gemini API availability.",

                    "बैकएंड कनेक्ट होने का अर्थ Gemini API उपलब्ध होने की गारंटी नहीं है।"
                )
            )
        );

        return panel;
    }


    // ================= MAIN DASHBOARD =================

    function renderDashboard() {

        const focusedId =

            document.activeElement?.id;

        mount.replaceChildren();

        const wrapper = make(

            "div",

            "dash-wrapper"
        );


        // DASHBOARD HEADER

        const header = make(

            "div",

            "dash-header"
        );

        const headerText = make(

            "div",

            "dash-header-text"
        );

        headerText.append(

            make(

                "span",

                "dash-eyebrow",

                t(

                    "CITIZEN SERVICES",

                    "नागरिक सेवाएँ"
                )
            ),

            make(

                "h3",

                "",

                t(

                    "Your Citizen Dashboard",

                    "आपका नागरिक डैशबोर्ड"
                )
            ),

            make(

                "p",

                "",

                t(

                    "Access schemes, recommendations, documents and applications in one place.",

                    "योजनाएँ, सुझाव, दस्तावेज और आवेदन एक ही स्थान पर देखें।"
                )
            )
        );

        const refreshButton = button(

            refreshing

                ? t("Refreshing...", "अपडेट हो रहा है...")

                : t("Refresh Dashboard", "डैशबोर्ड अपडेट करें"),

            "dash-refresh",

            refreshDashboard
        );

        refreshButton.id = "janDashboardRefresh";

        refreshButton.disabled = refreshing;

        refreshButton.prepend(icon("refresh"));

        header.append(

            headerText,

            refreshButton
        );


        // METRICS

        const metrics = make(

            "div",

            "dash-metrics"
        );

        metrics.append(

            metricCard(

                "schemes",

                displayNumber(state.schemeCount),

                t("Available Schemes", "उपलब्ध योजनाएँ"),

                t(

                    "Scheme catalog records",

                    "योजना सूची रिकॉर्ड"
                ),

                () => openSection("janFullCatalog"),

                "blue"
            ),

            metricCard(

                "family",

                displayNumber(
                    state.family?.potential_matches
                ),

                t("Potential Matches", "संभावित पात्रता"),

                t(

                    "Family recommendation matches",

                    "परिवार योजना मिलान"
                ),

                () => openSection(
                    "familyRecommendation"
                ),

                "green"
            ),

            metricCard(

                "documents",

                state.documents.percentage + "%",

                t("Document Readiness", "दस्तावेज तैयारी"),

                `${state.documents.completed}/${state.documents.total}`

                + t(

                    " documents checked",

                    " दस्तावेज जाँचे गए"
                ),

                () => openSection("documents"),

                "orange"
            ),

            metricCard(

                "applications",

                displayNumber(
                    state.applicationCount
                ),

                t("Demo Applications", "डेमो आवेदन"),

                t(

                    "Saved application drafts",

                    "सहेजे गए आवेदन ड्राफ्ट"
                ),

                () => openSection(
                    "applicationTracking"
                ),

                "purple"
            )
        );


        // QUICK SERVICES

        const servicesPanel = createPanel(

            t("Quick Citizen Services", "त्वरित नागरिक सेवाएँ"),

            t(

                "Choose a service to get started",

                "शुरू करने के लिए सेवा चुनें"
            )
        );

        const services = make(

            "div",

            "dash-services"
        );

        services.append(

            quickService(

                "search",

                t("Find Schemes", "योजनाएँ खोजें"),

                t("Browse the catalog", "योजना सूची देखें"),

                () => openSection("janFullCatalog")
            ),

            quickService(

                "eligibility",

                t("Check Eligibility", "पात्रता जाँचें"),

                t("Check basic criteria", "मूल मानदंड जाँचें"),

                () => openSection("eligibility")
            ),

            quickService(

                "family",

                t("Family ID", "परिवार आईडी"),

                t("Demo recommendations", "डेमो सुझाव"),

                () => openSection("familyRecommendation")
            ),

            quickService(

                "applications",

                t("Prepare Application", "आवेदन तैयार करें"),

                t("Create a demo draft", "डेमो ड्राफ्ट बनाएँ"),

                () => openSection("applicationAssistant")
            ),

            quickService(

                "tracking",

                t("Track Application", "आवेदन ट्रैक करें"),

                t("Check draft status", "ड्राफ्ट स्थिति देखें"),

                () => openSection("applicationTracking")
            ),

            quickService(

                "chatbot",

                t("AI Chatbot", "AI चैटबॉट"),

                t("Ask about schemes", "योजनाओं के बारे में पूछें"),

                () => openSection("chatbot")
            ),

            quickService(

                "voice",

                t("Live Voice AI", "लाइव वॉइस AI"),

                t("Speak with AI", "AI से बात करें"),

                openLiveVoice
            ),

            quickService(

                "documents",

                t("Document Checklist", "दस्तावेज सूची"),

                t("Prepare documents", "दस्तावेज तैयार करें"),

                () => openSection("documents")
            )
        );

        servicesPanel.append(services);


        // DASHBOARD PANELS

        const panels = make(

            "div",

            "dash-panels"
        );

        panels.append(

            renderFamilyPanel(),

            renderDocumentPanel(),

            renderApplicationsPanel(),

            renderSystemPanel()
        );


        // FOOTER

        const footer = make(

            "div",

            "dash-footer"
        );

        footer.append(

            make(

                "span",

                "",

                t(

                    "Independent student prototype. Demo data only.",

                    "स्वतंत्र छात्र प्रोटोटाइप। केवल डेमो डेटा।"
                )
            ),

            make(

                "span",

                "",

                state.updatedAt

                    ? t("Last refreshed: ", "अंतिम अपडेट: ")

                        + formatDate(state.updatedAt)

                    : t(

                        "Waiting for data",

                        "डेटा की प्रतीक्षा"
                    )
            )
        );

        wrapper.append(

            header,

            metrics,

            servicesPanel,

            panels,

            footer
        );

        mount.append(wrapper);

        if (focusedId === "janDashboardRefresh") {

            $("janDashboardRefresh")?.focus({

                preventScroll: true
            });
        }
    }


    // ================= DEBOUNCED RENDER =================

    function scheduleRender() {

        clearTimeout(renderTimer);

        renderTimer = setTimeout(

            renderDashboard,

            100
        );
    }


    // ================= BACKEND HEALTH =================

    async function refreshBackend() {

        try {

            const data = await request(

                "/api/health",

                8000
            );

            state.backend =

                data.status === "healthy"

                || data.status === "success"

                || data.status === "ok";

        } catch {

            state.backend = false;
        }
    }


    // ================= SCHEME COUNT =================

    async function refreshSchemeCount() {

        const catalog =

            window.JanCatalog?.getRecords?.()

            || [];

        const shared =

            window.JanSchemes?.getRecords?.()

            || [];

        if (catalog.length || shared.length) {

            state.schemeCount =

                catalog.length || shared.length;

            return;
        }

        try {

            const data = await request("/");

            const count = validNumber(

                data.knowledge_base_schemes
            );

            if (count !== null) {

                state.schemeCount = count;
            }

        } catch {

            // Preserve previously loaded catalog data.
        }
    }


    // ================= APPLICATION HISTORY =================

    async function refreshApplications() {

        try {

            const data = await request(

                "/api/applications/history?language="

                + encodeURIComponent(language())
            );

            if (data.status !== "success") {

                throw new Error(
                    "History unavailable"
                );
            }

            const records =

                data.applications

                || data.history

                || data.data?.applications

                || data.data;

            if (!Array.isArray(records)) {

                throw new Error(
                    "Invalid application history"
                );
            }

            state.applications = records.filter(

                item => item

                    && typeof item === "object"

                    && item.application_id
            );

            state.applicationCount =

                state.applications.length;

            state.historyError = false;

        } catch {

            state.historyError = true;

            state.applicationCount = null;

            state.applications = [];
        }
    }


    // ================= REFRESH ALL DATA =================

    async function refreshDashboard() {

        if (refreshing) return;

        refreshing = true;

        updateDocumentState();

        scheduleRender();

        try {

            await Promise.allSettled([

                refreshBackend(),

                refreshSchemeCount(),

                refreshApplications()
            ]);

            state.updatedAt =

                new Date().toISOString();

        } finally {

            refreshing = false;

            scheduleRender();
        }
    }


    // ================= SCHEME EVENTS =================

    window.addEventListener(

        "jan:schemesloaded",

        event => {

            const count = validNumber(

                event.detail?.count

                ?? event.detail?.schemes?.length
            );

            if (count !== null) {

                state.schemeCount = count;
            }

            scheduleRender();
        }
    );


    // ================= FAMILY EVENTS =================

    function handleFamilyUpdate(event) {

        state.family = event.detail || null;

        scheduleRender();
    }

    window.addEventListener(

        "jan:recommendationsloaded",

        handleFamilyUpdate
    );

    window.addEventListener(

        "jan:familyupdated",

        handleFamilyUpdate
    );


    // ================= DOCUMENT EVENTS =================

    window.addEventListener(

        "jan:checklistchange",

        () => {

            updateDocumentState();

            scheduleRender();
        }
    );

    document.addEventListener(

        "change",

        event => {

            if (

                event.target.matches?.(

                    "#checklist input[type='checkbox']"
                )

            ) {

                updateDocumentState();

                scheduleRender();
            }
        }
    );


    // ================= APPLICATION EVENTS =================

    window.addEventListener(

        "jan:applicationcreated",

        event => {

            state.latestApplication =

                event.detail || null;

            scheduleRender();

            refreshApplications()

                .finally(scheduleRender);
        }
    );

    window.addEventListener(

        "jan:historyloaded",

        event => {

            const records =

                event.detail?.applications;

            if (Array.isArray(records)) {

                state.applications = records.slice();

                state.applicationCount = records.length;

                state.historyError = false;
            }

            scheduleRender();
        }
    );

    window.addEventListener(

        "jan:applicationtracked",

        event => {

            if (event.detail) {

                state.latestApplication = {

                    ...event.detail
                };
            }

            scheduleRender();
        }
    );


    // ================= CHATBOT EVENTS =================

    window.addEventListener(

        "jan:chatresponse",

        event => {

            state.chatSource =

                event.detail?.source || null;

            state.responseTime =

                event.detail?.responseTime ?? null;

            scheduleRender();
        }
    );


    // ================= BACKEND EVENTS =================

    window.addEventListener(

        "jan:backendstatus",

        event => {

            state.backend =

                typeof event.detail?.connected === "boolean"

                    ? event.detail.connected

                    : null;

            scheduleRender();
        }
    );


    // ================= LIVE VOICE EVENTS =================

    window.addEventListener(

        "jan:livevoicestatus",

        event => {

            state.liveVoice = Boolean(

                event.detail?.connected
            );

            scheduleRender();
        }
    );


    // ================= LANGUAGE EVENTS =================

    window.addEventListener(

        "jan:languagechange",

        scheduleRender
    );


    // ================= PUBLIC INTERFACE =================

    window.JanDashboard = {

        refresh: refreshDashboard,

        getState: () => JSON.parse(

            JSON.stringify(state)
        ),

        open: () => openSection(

            "citizenDashboard"
        )
    };


    // ================= INITIALIZATION =================

    restoreSession();

    renderDashboard();

    refreshDashboard();

    console.log(

        "JANSAHAYAK CITIZEN DASHBOARD READY"
    );

});