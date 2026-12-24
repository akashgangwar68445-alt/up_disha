document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    // ================= API CONFIGURATION =================

    const API = (
        window.JAN_CONFIG?.API_BASE_URL
        || (["localhost", "127.0.0.1"].includes(window.location.hostname)
            ? "http://127.0.0.1:5000"
            : window.location.origin)
    ).replace(/\/+$/, "");

    const $ = id => document.getElementById(id);

    const section = $("applicationTracking");

    if (!section || section.dataset.initialized === "true") {
        return;
    }

    section.dataset.initialized = "true";

    section.classList.add("section");

    let currentApplication = null;
    let applicationHistory = [];
    let tracking = false;
    let loadingHistory = false;
    let pendingTrack = null;
    let historyLoaded = false;

    const language = () =>
        localStorage.getItem("janLanguage") === "hi"
            ? "hi" : "en";

    const t = (en, hi) =>
        language() === "hi" ? hi : en;


    // ================= HELPERS =================

    function make(tag, className, text) {

        const el = document.createElement(tag);

        if (className) el.className = className;

        if (text !== undefined) {
            el.textContent = text;
        }

        return el;
    }

    function plain(value) {

        if (value == null) return "";

        if (Array.isArray(value)) {
            return value.map(plain).join("\n");
        }

        if (typeof value === "object") {

            return Object.entries(value)
                .map(([key, item]) =>
                    key + ": " + plain(item)
                ).join("\n");
        }

        return String(value);
    }

    function button(text, className, action) {

        const btn = make("button", className, text);

        btn.type = "button";

        btn.onclick = action;

        return btn;
    }

    function validId(id) {

        return /^[A-Za-z0-9_-]{1,128}$/.test(id);
    }

    function formData(application) {

        try {

            const value = application.form_data;

            const data = typeof value === "string"
                ? JSON.parse(value)
                : value;

            return data && typeof data === "object"
                && !Array.isArray(data)
                ? data : {};

        } catch {

            return {};
        }
    }

    function documentList(value) {

        if (Array.isArray(value)) {
            return value.map(plain).filter(Boolean);
        }

        if (typeof value === "string") {

            return value.split(/\n|;/)
                .map(item => item.trim())
                .filter(Boolean);
        }

        return [];
    }

    function applicationId(application) {

        return String(application?.application_id || "");
    }

    function schemeName(application) {

        const data = formData(application);

        return plain(
            application.scheme_name
            || data.scheme_name
            || "—"
        );
    }

    function citizenName(application) {

        const data = formData(application);

        return plain(
            application.citizen_name
            || application.applicant_name
            || data.citizen_profile?.name
            || "—"
        );
    }

    function applicationStatus(application) {

        return plain(
            application.application_status
            || application.status
            || "—"
        );
    }

    function receiptURL(id) {

        return API + "/api/demo-receipts/"
            + encodeURIComponent(id);
    }

    function formatDate(value) {

        if (!value) return "—";

        const date = new Date(value);

        if (Number.isNaN(date.getTime())) {
            return String(value);
        }

        return date.toLocaleString(
            language() === "hi" ? "hi-IN" : "en-IN"
        );
    }

    async function request(path, options = {}) {

        const controller = new AbortController();

        const timer = setTimeout(
            () => controller.abort(),
            15000
        );

        try {

            const response = await fetch(
                API + path,
                {
                    ...options,
                    signal: controller.signal
                }
            );

            const data = await response.json();

            if (
                !response.ok
                || data.status !== "success"
            ) {

                throw new Error(
                    plain(data.message)
                    || "Request failed"
                );
            }

            return data;

        } finally {

            clearTimeout(timer);
        }
    }


    // ================= PREMIUM STYLING =================

    const style = make("style");

    style.textContent = `

        #applicationTracking {
            scroll-margin-top: 130px;
        }

        .track-search-card {
            max-width: 900px;
            margin: 25px auto;
            padding: 28px;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 18px;
            box-shadow: var(--shadow);
        }

        .track-search-row {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            margin: 15px 0;
        }

        .track-search-row input {
            flex: 1;
            min-width: 200px;
            padding: 14px;
            background: var(--background);
            color: var(--text);
            border: 1px solid var(--border);
            border-radius: 9px;
        }

        .track-message {
            font-size: .88rem;
            color: var(--muted);
            line-height: 1.7;
            margin: 12px 0;
        }

        .track-result-card {
            padding: 25px;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 18px;
            box-shadow: var(--shadow);
            margin: 25px 0;
        }

        .track-result-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 20px;
        }

        .track-status {
            padding: 8px 14px;
            background: var(--background);
            color: var(--green);
            border: 1px solid var(--border);
            border-radius: 20px;
            font-size: .8rem;
            font-weight: 700;
        }

        .track-id {
            padding: 15px;
            background: var(--background);
            border: 1px dashed var(--green);
            border-radius: 10px;
            font-family: monospace;
            overflow-wrap: anywhere;
            margin: 15px 0;
        }

        .track-info-grid {
            display: grid;
            grid-template-columns:
                repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin: 20px 0;
        }

        .track-info-item {
            padding: 15px;
            border-radius: 10px;
            background: var(--background);
            overflow-wrap: anywhere;
        }

        .track-info-item span {
            display: block;
            color: var(--muted);
            font-size: .78rem;
            margin-bottom: 6px;
        }

        .track-info-item strong {
            font-size: .95rem;
        }

        .track-receipt-layout {
            display: grid;
            grid-template-columns:
                minmax(0, 1fr) 230px;
            gap: 25px;
            margin-top: 20px;
        }

        .track-document-box {
            padding: 18px;
            border: 1px solid var(--border);
            border-radius: 12px;
            margin-bottom: 15px;
        }

        .track-document-box ul {
            padding-left: 22px;
            line-height: 1.8;
            font-size: .9rem;
        }

        .track-qr-card {
            padding: 18px;
            border: 1px solid var(--border);
            border-radius: 14px;
            text-align: center;
            align-self: start;
        }

        .track-qr-card img {
            display: block;
            width: 180px;
            max-width: 100%;
            height: auto;
            margin: 15px auto;
            padding: 10px;
            background: white;
            border-radius: 8px;
        }

        .track-qr-card p {
            font-size: .8rem;
            line-height: 1.6;
            color: var(--muted);
        }

        .track-actions {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 20px;
        }

        .track-history {
            margin-top: 25px;
        }

        .track-history-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 15px;
            padding: 20px;
            margin: 12px 0;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            box-shadow: var(--shadow);
        }

        .track-history-item p {
            color: var(--muted);
            font-size: .82rem;
            margin: 6px 0;
            overflow-wrap: anywhere;
        }

        .track-history-item > div {
            min-width: 0;
            flex: 1;
        }

        .track-notice {
            margin-top: 18px;
            padding: 15px;
            background: var(--background);
            border-left: 4px solid var(--saffron);
            border-radius: 8px;
            color: var(--muted);
            font-size: .82rem;
            line-height: 1.7;
        }

        @media(max-width: 700px) {

            .track-receipt-layout {
                grid-template-columns: 1fr;
            }

            .track-search-card,
            .track-result-card {
                padding: 18px;
            }

            .track-search-row input {
                flex-basis: 100%;
                min-width: 0;
            }

            .track-search-row button {
                flex: 1;
            }

            .track-qr-card {
                max-width: 300px;
                width: 100%;
                margin: auto;
            }
        }

        @media(max-width: 450px) {

            .track-info-grid {
                grid-template-columns: 1fr;
            }

            .track-actions .btn {
                flex: 1;
            }
        }
    `;

    document.head.append(style);


    // ================= BUILD INTERFACE =================

    section.replaceChildren();

    const heading = make("div", "section-heading");

    const title = make("h2");

    const subtitle = make("p");

    heading.append(title, subtitle);

    const searchCard = make(
        "form",
        "track-search-card"
    );

    const label = make("label");

    label.htmlFor = "janTrackId";

    const searchRow = make(
        "div",
        "track-search-row"
    );

    const input = make("input");

    input.id = "janTrackId";

    input.type = "text";

    input.maxLength = 128;

    input.autocomplete = "off";

    input.required = true;

    const trackButton = make(
        "button",
        "btn primary"
    );

    trackButton.id = "janTrackButton";

    trackButton.type = "submit";

    const historyButton = button(
        "",
        "btn secondary",
        loadHistory
    );

    historyButton.id = "janHistoryButton";

    const lastButton = button(
        "",
        "btn secondary",
        () => {

            const id = sessionStorage.getItem(
                "janLastApplicationId"
            );

            if (id) {

                input.value = id;

                trackApplication(id);

            } else {

                message.textContent = t(
                    "No recent demo application found.",
                    "हाल का डेमो आवेदन नहीं मिला।"
                );
            }
        }
    );

    searchRow.append(
        input,
        trackButton,
        historyButton,
        lastButton
    );

    const message = make(
        "p",
        "track-message"
    );

    message.id = "janTrackMessage";

    message.setAttribute("role", "status");

    message.setAttribute("aria-live", "polite");

    const notice = make(
        "p",
        "track-notice"
    );

    searchCard.append(
        label,
        searchRow,
        message,
        notice
    );

    const result = make("div");

    result.id = "janTrackResult";

    const historyResult = make(
        "div",
        "track-history"
    );

    historyResult.id = "janHistoryResult";

    section.append(
        heading,
        searchCard,
        result,
        historyResult
    );


    // ================= INFORMATION CARDS =================

    function info(label, value) {

        const card = make(
            "div",
            "track-info-item"
        );

        card.append(
            make("span", "", label),
            make("strong", "", plain(value) || "—")
        );

        return card;
    }


    // ================= DOCUMENT STATUS =================

    function documentBox(title, items) {

        const box = make(
            "div",
            "track-document-box"
        );

        box.append(make("h4", "", title));

        if (!items.length) {

            box.append(
                make(
                    "p",
                    "track-message",
                    t(
                        "None listed",
                        "कोई सूचीबद्ध नहीं"
                    )
                )
            );

            return box;
        }

        const list = make("ul");

        items.forEach(item => {

            list.append(
                make("li", "", item)
            );
        });

        box.append(list);

        return box;
    }


    // ================= COPY APPLICATION ID =================

    async function copyId(id, control) {

        try {

            await navigator.clipboard.writeText(id);

            control.textContent = t(
                "Copied!",
                "कॉपी हो गया!"
            );

        } catch {

            message.textContent = t(
                "Copy this ID manually: ",
                "इस आईडी को स्वयं कॉपी करें: "
            ) + id;
        }
    }


    // ================= DOWNLOAD APPLICATION =================

    function downloadApplication(application) {

        const id = applicationId(application);

        const data = {
            ...application,
            demo_mode: true,
            government_submission: false
        };

        const blob = new Blob(
            [JSON.stringify(data, null, 2)],
            {
                type: "application/json"
            }
        );

        const url = URL.createObjectURL(blob);

        const anchor = make("a");

        anchor.href = url;

        anchor.download =
            "JanSahayak-Demo-" + id + ".json";

        document.body.append(anchor);

        anchor.click();

        anchor.remove();

        setTimeout(
            () => URL.revokeObjectURL(url),
            1000
        );
    }


    // ================= QR CODE AND RECEIPT =================

    function createQRCard(id) {

        const card = make(
            "div",
            "track-qr-card"
        );

        card.append(
            make(
                "h4",
                "",
                t(
                    "Application QR Code",
                    "आवेदन QR कोड"
                )
            )
        );

        const image = make("img");

        image.alt = t(
            "Demo application receipt QR code",
            "डेमो आवेदन रसीद QR कोड"
        );

        image.loading = "lazy";

        image.width = 180;

        image.height = 180;

        image.onerror = () => {

            image.hidden = true;

            card.append(
                make(
                    "p",
                    "track-message",
                    t(
                        "QR unavailable. Use the receipt link.",
                        "QR उपलब्ध नहीं है। रसीद लिंक उपयोग करें।"
                    )
                )
            );
        };

        image.src = receiptURL(id) + "?format=qr";

        const description = make(
            "p",
            "",
            t(
                "Scan to open the demo application receipt.",
                "डेमो आवेदन रसीद खोलने के लिए स्कैन करें।"
            )
        );

        const receipt = make(
            "a",
            "btn primary",
            t(
                "Open Receipt",
                "रसीद खोलें"
            )
        );

        receipt.href = receiptURL(id);

        receipt.target = "_blank";

        receipt.rel = "noopener noreferrer";

        card.append(
            image,
            description,
            receipt
        );

        try {

            const hostname = new URL(API).hostname;

            if (
                hostname === "127.0.0.1"
                || hostname === "localhost"
                || hostname === "[::1]"
            ) {

                card.append(
                    make(
                        "p",
                        "track-notice",
                        t(
                            "Local testing mode: this QR link will not open on another phone until the backend is publicly accessible.",
                            "लोकल टेस्टिंग मोड: सार्वजनिक बैकएंड उपलब्ध होने तक यह QR दूसरे फोन पर नहीं खुलेगा।"
                        )
                    )
                );
            }

        } catch {}

        return card;
    }


    // ================= RENDER TRACKING RESULT =================

    function renderApplication(application) {

        result.replaceChildren();

        if (!application) return;

        const id = applicationId(application);

        if (!validId(id)) return;

        const data = formData(application);

        const card = make(
            "article",
            "track-result-card"
        );

        const header = make(
            "div",
            "track-result-header"
        );

        header.append(

            make(
                "h3",
                "",
                t(
                    "Demo Application Details",
                    "डेमो आवेदन विवरण"
                )
            ),

            make(
                "span",
                "track-status",
                applicationStatus(application)
            )
        );

        card.append(
            header,
            make("div", "track-id", id)
        );

        const grid = make(
            "div",
            "track-info-grid"
        );

        grid.append(

            info(
                t("Applicant", "आवेदक"),
                citizenName(application)
            ),

            info(
                t("Scheme", "योजना"),
                schemeName(application)
            ),

            info(
                t("Created On", "बनाने की तिथि"),
                formatDate(application.created_at)
            ),

            info(
                t("Application Type", "आवेदन प्रकार"),
                t("Demo Draft", "डेमो ड्राफ्ट")
            )
        );

        card.append(grid);

        const completed = documentList(

            application.completed_documents

            ?? data.completed_documents

            ?? (
                Array.isArray(data.documents_available)
                    ? data.documents_available
                    : []
            )
        );

        const pending = documentList(

            application.pending_documents

            ?? data.pending_documents
        );

        const layout = make(
            "div",
            "track-receipt-layout"
        );

        const documents = make("div");

        documents.append(

            documentBox(
                t(
                    "Available Documents",
                    "उपलब्ध दस्तावेज"
                ),
                completed
            ),

            documentBox(
                t(
                    "Pending Documents",
                    "बाकी दस्तावेज"
                ),
                pending
            )
        );

        layout.append(
            documents,
            createQRCard(id)
        );

        card.append(layout);

        const actions = make(
            "div",
            "track-actions"
        );

        const copyButton = button(
            t("Copy Application ID", "आवेदन आईडी कॉपी करें"),
            "btn secondary",
            () => copyId(id, copyButton)
        );

        const receiptButton = make(
            "a",
            "btn primary",
            t(
                "Print / Save as PDF",
                "प्रिंट / PDF सहेजें"
            )
        );

        receiptButton.href = receiptURL(id);

        receiptButton.target = "_blank";

        receiptButton.rel = "noopener noreferrer";

        actions.append(

            copyButton,

            receiptButton,

            button(
                t("Download JSON", "JSON डाउनलोड करें"),
                "btn secondary",
                () => downloadApplication(application)
            ),

            button(
                t("Refresh Status", "स्थिति अपडेट करें"),
                "btn secondary",
                () => trackApplication(id)
            )
        );

        card.append(

            actions,

            make(
                "p",
                "track-notice",
                t(
                    "This application is a demonstration draft. No application has been submitted to any government department.",
                    "यह एक डेमो आवेदन है। किसी सरकारी विभाग में आवेदन जमा नहीं किया गया है।"
                )
            )
        );

        result.append(card);
    }


    // ================= TRACK APPLICATION =================

    async function trackApplication(value) {

        const id = String(
            value || input.value
        ).trim();

        if (!validId(id)) {

            message.textContent = t(
                "Enter a valid application ID.",
                "सही आवेदन आईडी दर्ज करें।"
            );

            return;
        }

        if (tracking) {

            pendingTrack = id;

            return;
        }

        tracking = true;

        input.value = id;

        trackButton.disabled = true;

        currentApplication = null;

        result.replaceChildren();

        message.textContent = t(
            "Retrieving application details...",
            "आवेदन विवरण प्राप्त हो रहा है..."
        );

        try {

            const data = await request(
                "/api/applications/track",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        application_id: id,
                        language: language()
                    })
                }
            );

            const application =
                data.application
                || data.data?.application;

            if (
                !application
                || applicationId(application) !== id
            ) {

                throw new Error(
                    "Application response mismatch"
                );
            }

            currentApplication = application;

            renderApplication(application);

            sessionStorage.setItem(
                "janLastApplicationId",
                id
            );

            message.textContent = t(
                "Application details retrieved successfully.",
                "आवेदन विवरण सफलतापूर्वक प्राप्त हुआ।"
            );

            window.dispatchEvent(
                new CustomEvent(
                    "jan:applicationtracked",
                    {
                        detail: {
                            application_id: id,
                            scheme_name: schemeName(application),
                            application_status:
                                applicationStatus(application)
                        }
                    }
                )
            );

        } catch (error) {

            message.textContent = t(
                "Application not found or backend unavailable. Check the ID and try again.",
                "आवेदन नहीं मिला या बैकएंड उपलब्ध नहीं है। आईडी जाँचकर पुनः प्रयास करें।"
            );

            console.error(
                "TRACKING ERROR:",
                error
            );

        } finally {

            tracking = false;

            trackButton.disabled = false;

            if (pendingTrack) {

                const next = pendingTrack;

                pendingTrack = null;

                trackApplication(next);
            }
        }
    }


    // ================= APPLICATION HISTORY =================

    function renderHistory() {

        historyResult.replaceChildren();

        const header = make(
            "div",
            "section-heading"
        );

        header.append(

            make(
                "h3",
                "",
                t(
                    "Demo Application History",
                    "डेमो आवेदन इतिहास"
                )
            ),

            make(
                "p",
                "",
                t(
                    `${applicationHistory.length} applications found`,
                    `${applicationHistory.length} आवेदन मिले`
                )
            )
        );

        historyResult.append(header);

        if (!applicationHistory.length) {

            historyResult.append(
                make(
                    "p",
                    "track-notice",
                    t(
                        "No demo applications found.",
                        "कोई डेमो आवेदन नहीं मिला।"
                    )
                )
            );

            return;
        }

        applicationHistory.forEach(application => {

            const id = applicationId(application);

            if (!validId(id)) return;

            const card = make(
                "article",
                "track-history-item"
            );

            const details = make("div");

            details.append(

                make(
                    "h4",
                    "",
                    schemeName(application)
                ),

                make(
                    "p",
                    "",
                    citizenName(application)
                ),

                make(
                    "p",
                    "",
                    id
                ),

                make(
                    "p",
                    "",
                    formatDate(application.created_at)
                ),

                make(
                    "span",
                    "track-status",
                    applicationStatus(application)
                )
            );

            const view = button(
                t("View Application", "आवेदन देखें"),
                "btn primary",
                () => {

                    input.value = id;

                    trackApplication(id);

                    searchCard.scrollIntoView({
                        behavior: "smooth"
                    });
                }
            );

            card.append(details, view);

            historyResult.append(card);
        });
    }


    // ================= DASHBOARD CONNECTION =================

    function publishHistory() {

        const statuses = {};

        applicationHistory.forEach(application => {

            const status = applicationStatus(application);

            statuses[status] =
                (statuses[status] || 0) + 1;
        });

        const summary = {

            total_applications:
                applicationHistory.length,

            statuses,

            updated_at:
                new Date().toISOString()
        };

        sessionStorage.setItem(
            "janApplicationSummary",
            JSON.stringify(summary)
        );

        window.dispatchEvent(
            new CustomEvent(
                "jan:historyloaded",
                {
                    detail: {
                        ...summary,
                        applications:
                            applicationHistory.slice()
                    }
                }
            )
        );
    }


    // ================= LOAD HISTORY =================

    async function loadHistory() {

        if (loadingHistory) return;

        loadingHistory = true;

        historyButton.disabled = true;

        historyResult.replaceChildren(

            make(
                "p",
                "track-message",
                t(
                    "Loading application history...",
                    "आवेदन इतिहास लोड हो रहा है..."
                )
            )
        );

        try {

            const data = await request(
                "/api/applications/history?language="
                + encodeURIComponent(language())
            );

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

            applicationHistory = records.filter(
                item => item
                    && validId(applicationId(item))
            );

            historyLoaded = true;

            renderHistory();

            publishHistory();

            return applicationHistory.slice();

        } catch (error) {

            historyLoaded = false;

            historyResult.replaceChildren(

                make(
                    "p",
                    "track-notice",
                    t(
                        "Unable to load history. Check the backend and retry.",
                        "इतिहास लोड नहीं हुआ। बैकएंड जाँचकर पुनः प्रयास करें।"
                    )
                ),

                button(
                    t("Retry", "पुनः प्रयास"),
                    "btn secondary",
                    loadHistory
                )
            );

            console.error(
                "HISTORY ERROR:",
                error
            );

        } finally {

            loadingHistory = false;

            historyButton.disabled = false;
        }
    }


    // ================= LANGUAGE =================

    function updateLanguage() {

        title.textContent = t(
            "Application Tracking & History",
            "आवेदन ट्रैकिंग और इतिहास"
        );

        subtitle.textContent = t(
            "Track your demo applications, view documents and access receipts.",
            "अपने डेमो आवेदन की स्थिति, दस्तावेज और रसीद देखें।"
        );

        label.textContent = t(
            "Enter Application ID",
            "आवेदन आईडी दर्ज करें"
        );

        input.placeholder = t(
            "Enter your application ID",
            "अपनी आवेदन आईडी दर्ज करें"
        );

        trackButton.textContent = t(
            "Track Application",
            "आवेदन ट्रैक करें"
        );

        historyButton.textContent = t(
            "Application History",
            "आवेदन इतिहास"
        );

        lastButton.textContent = t(
            "Use Latest ID",
            "नवीनतम आईडी उपयोग करें"
        );

        notice.textContent = t(
            "Only demonstration applications can be tracked here. This is not an official government application tracking service.",
            "यहाँ केवल डेमो आवेदन ट्रैक किए जा सकते हैं। यह आधिकारिक सरकारी आवेदन ट्रैकिंग सेवा नहीं है।"
        );

        if (currentApplication) {

            renderApplication(
                currentApplication
            );
        }

        if (historyLoaded) {

            renderHistory();
        }
    }


    // ================= EVENTS =================

    searchCard.addEventListener(
        "submit",
        event => {

            event.preventDefault();

            trackApplication(input.value);
        }
    );

    window.addEventListener(
        "jan:trackapplication",
        event => {

            const id = String(
                event.detail?.application_id || ""
            );

            if (!validId(id)) return;

            input.value = id;

            trackApplication(id);
        }
    );

    window.addEventListener(
        "jan:applicationcreated",
        event => {

            const id = String(
                event.detail?.application_id || ""
            );

            if (validId(id)) {

                input.value = id;

                sessionStorage.setItem(
                    "janLastApplicationId",
                    id
                );
            }

            if (historyLoaded) {

                loadHistory();
            }
        }
    );

    window.addEventListener(
        "jan:languagechange",
        updateLanguage
    );


    // ================= PUBLIC INTERFACE =================

    window.JanTracking = {

        track: trackApplication,

        loadHistory,

        getHistory: () =>
            applicationHistory.slice(),

        getCurrentApplication: () =>
            currentApplication,

        open: () => section.scrollIntoView({
            behavior: "smooth"
        })
    };


    // ================= INITIALIZATION =================

    const lastId = sessionStorage.getItem(
        "janLastApplicationId"
    );

    if (lastId && validId(lastId)) {

        input.value = lastId;
    }

    updateLanguage();

    console.log(
        "JANSAHAYAK APPLICATION TRACKING READY"
    );

});