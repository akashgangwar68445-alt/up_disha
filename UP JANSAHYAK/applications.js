document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const API = (["localhost", "127.0.0.1"].includes(window.location.hostname)
        ? "http://127.0.0.1:5000"
        : window.location.origin);

    const $ = id => document.getElementById(id);

    const section = $("applicationAssistant");

    if (!section || section.dataset.initialized === "true") {
        return;
    }

    section.dataset.initialized = "true";

    section.classList.add("section", "alternate");

    let members = [];

    let loading = false;

    let generating = false;

    let pendingSelection = null;

    let lastApplication = null;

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

    function normalize(value) {

        return plain(value)
            .normalize("NFKC")
            .toLowerCase()
            .trim();
    }

    function button(text, className, action) {

        const btn = make(
            "button",
            className,
            text
        );

        btn.type = "button";

        btn.onclick = action;

        return btn;
    }

    function readStorage(key) {

        try {

            return JSON.parse(
                sessionStorage.getItem(key) || "null"
            );

        } catch {

            return null;
        }
    }

    async function request(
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

        #applicationAssistant {
            scroll-margin-top: 130px;
        }

        .app-layout {
            display: grid;
            grid-template-columns:
                minmax(0, 1.3fr)
                minmax(0, 1fr);
            gap: 24px;
            align-items: start;
        }

        .app-panel {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 25px;
            box-shadow: var(--shadow);
        }

        .app-panel h3 {
            margin-bottom: 18px;
        }

        .app-panel label {
            display: block;
            font-size: .88rem;
            font-weight: 650;
            margin: 15px 0 8px;
        }

        .app-panel select {
            width: 100%;
            padding: 13px;
            background: var(--background);
            color: var(--text);
            border: 1px solid var(--border);
            border-radius: 9px;
        }

        .app-steps {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin: 25px 0;
        }

        .app-step {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 16px 10px;
            text-align: center;
            font-size: .8rem;
            color: var(--muted);
        }

        .app-step strong {
            display: grid;
            place-items: center;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            background: var(--background);
            margin: 0 auto 10px;
        }

        .app-step.active {
            border-color: var(--green);
            color: var(--green);
        }

        .app-step.active strong {
            background: var(--green);
            color: white;
        }

        .app-profile-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
        }

        .app-profile-item {
            background: var(--background);
            padding: 13px;
            border-radius: 9px;
            overflow-wrap: anywhere;
        }

        .app-profile-item span {
            display: block;
            color: var(--muted);
            font-size: .75rem;
            margin-bottom: 5px;
        }

        .app-profile-item strong {
            font-size: .9rem;
        }

        .app-document {
            display: flex !important;
            align-items: flex-start;
            gap: 10px;
            padding: 12px;
            background: var(--background);
            border: 1px solid var(--border);
            border-radius: 9px;
            cursor: pointer;
        }

        .app-document input {
            accent-color: #13834b;
            width: 18px;
            height: 18px;
            flex-shrink: 0;
        }

        .app-progress-track {
            height: 9px;
            background: var(--border);
            border-radius: 20px;
            overflow: hidden;
            margin: 15px 0;
        }

        .app-progress-fill {
            width: 0%;
            height: 100%;
            background: #13834b;
            transition: width .3s ease;
        }

        .app-status {
            color: var(--muted);
            font-size: .85rem;
            margin: 15px 0;
            line-height: 1.7;
        }

        .app-actions {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 20px;
        }

        .app-success {
            padding: 25px;
            border: 1px solid #13834b;
            border-radius: 15px;
            background: var(--surface);
            margin-top: 25px;
        }

        .app-success h3 {
            color: var(--green);
        }

        .app-id {
            font-family: monospace;
            overflow-wrap: anywhere;
            background: var(--background);
            border: 1px dashed var(--green);
            border-radius: 9px;
            padding: 15px;
            margin: 15px 0;
        }

        .app-notice {
            padding: 15px;
            background: var(--background);
            border-left: 4px solid var(--saffron);
            border-radius: 8px;
            font-size: .82rem;
            line-height: 1.7;
            color: var(--muted);
            margin: 18px 0;
        }

        .app-document-list {
            padding-left: 22px;
            line-height: 1.8;
        }

        .app-panel button:disabled {
            opacity: .5;
            cursor: not-allowed;
        }

        @media(max-width: 850px) {

            .app-layout {
                grid-template-columns: 1fr;
            }
        }

        @media(max-width: 550px) {

            .app-steps {
                grid-template-columns: repeat(2, 1fr);
            }

            .app-panel {
                padding: 17px;
            }

            .app-actions .btn {
                flex: 1;
            }
        }

        @media(prefers-reduced-motion: reduce) {

            .app-progress-fill {
                transition: none;
            }
        }
    `;

    document.head.append(style);


    // ================= BUILD INTERFACE =================

    section.replaceChildren();

    const heading = make(
        "div",
        "section-heading"
    );

    const title = make("h2");

    const subtitle = make("p");

    heading.append(title, subtitle);

    const steps = make(
        "div",
        "app-steps"
    );

    const layout = make(
        "div",
        "app-layout"
    );

    const formPanel = make(
        "div",
        "app-panel"
    );

    const profilePanel = make(
        "div",
        "app-panel"
    );

    const formTitle = make("h3");

    const loadButton = button(

        "",

        "btn secondary",

        () => loadFamily()
    );

    loadButton.id = "loadApplicationProfile";

    const citizenLabel = make("label");

    citizenLabel.htmlFor = "applicationCitizen";

    const citizenSelect = make("select");

    citizenSelect.id = "applicationCitizen";

    citizenSelect.disabled = true;

    const schemeLabel = make("label");

    schemeLabel.htmlFor = "applicationScheme";

    const schemeSelect = make("select");

    schemeSelect.id = "applicationScheme";

    schemeSelect.disabled = true;

    const documentTitle = make("h3");

    documentTitle.style.marginTop = "25px";

    const documents = make("div");

    documents.id = "applicationDocuments";

    const progressTrack = make(
        "div",
        "app-progress-track"
    );

    const progressFill = make(
        "div",
        "app-progress-fill"
    );

    progressTrack.append(progressFill);

    const progressText = make(
        "p",
        "app-status"
    );

    progressText.setAttribute("aria-live", "polite");

    const generateButton = button(

        "",

        "btn primary full",

        generateApplication
    );

    generateButton.id = "generateApplication";

    generateButton.disabled = true;

    const status = make(
        "p",
        "app-status"
    );

    status.setAttribute("role", "status");

    status.setAttribute("aria-live", "polite");

    const notice = make(
        "p",
        "app-notice"
    );

    formPanel.append(

        formTitle,

        loadButton,

        citizenLabel,

        citizenSelect,

        schemeLabel,

        schemeSelect,

        documentTitle,

        documents,

        progressTrack,

        progressText,

        generateButton,

        status,

        notice
    );

    const profileTitle = make("h3");

    const profile = make("div");

    profile.id = "applicationProfile";

    const savedCard = make("div");

    savedCard.id = "savedApplicationCard";

    profilePanel.append(

        profileTitle,

        profile,

        savedCard
    );

    layout.append(
        formPanel,
        profilePanel
    );

    const result = make("div");

    result.id = "applicationResult";

    result.setAttribute("aria-live", "polite");

    section.append(

        heading,

        steps,

        layout,

        result
    );


    // ================= DATA HELPERS =================

    function profileOf(member) {

        return member?.profile || {};
    }

    function citizenId(member) {

        return String(

            profileOf(member).citizen_id

            || member?.citizen_id

            || ""
        );
    }

    function citizenName(member) {

        return plain(

            profileOf(member).name

            || member?.citizen_name

            || ""
        );
    }

    function schemesOf(member) {

        return Array.isArray(member?.schemes)

            ? member.schemes : [];
    }

    function schemeId(scheme) {

        return String(

            scheme?.scheme_id

            || scheme?.id

            || ""
        );
    }

    function schemeName(scheme) {

        return plain(

            scheme?.scheme_name

            || scheme?.name

            || ""
        );
    }

    function selectedMember() {

        return members.find(

            member => citizenId(member)

                === citizenSelect.value
        );
    }

    function selectedScheme() {

        return schemesOf(selectedMember()).find(

            scheme => schemeId(scheme)

                === schemeSelect.value
        );
    }

    function documentList(value) {

        if (Array.isArray(value)) {

            return [...new Set(

                value.map(plain)

                    .map(item => item.trim())

                    .filter(Boolean)
            )];
        }

        if (typeof value === "string") {

            return value

                .split(/\n|;/)

                .map(item => item.trim())

                .filter(Boolean);
        }

        if (value && typeof value === "object") {

            return Object.values(value)

                .map(plain)

                .filter(Boolean);
        }

        return [];
    }


    // ================= APPLICATION STEPS =================

    function renderSteps(active) {

        steps.replaceChildren();

        const labels = [

            t("Load Profile", "प्रोफाइल लोड करें"),

            t("Select Scheme", "योजना चुनें"),

            t("Check Documents", "दस्तावेज जाँचें"),

            t("Generate Draft", "ड्राफ्ट बनाएँ")
        ];

        labels.forEach((label, index) => {

            const card = make(

                "div",

                "app-step"

                + (index + 1 <= active ? " active" : "")
            );

            card.append(

                make("strong", "", String(index + 1)),

                make("span", "", label)
            );

            steps.append(card);
        });
    }


    // ================= CITIZEN PROFILE =================

    function renderProfile() {

        profile.replaceChildren();

        const member = selectedMember();

        if (!member) {

            profile.append(

                make(

                    "p",

                    "app-status",

                    t(

                        "Load the demo family to view citizen information.",

                        "नागरिक जानकारी देखने के लिए डेमो परिवार लोड करें।"
                    )
                )
            );

            return;
        }

        const data = profileOf(member);

        const grid = make(

            "div",

            "app-profile-grid"
        );

        const fields = [

            ["name", "Name", "नाम"],

            ["citizen_id", "Citizen ID", "नागरिक आईडी"],

            ["age", "Age", "आयु"],

            ["gender", "Gender", "लिंग"],

            ["category", "Category", "श्रेणी"],

            ["occupation", "Occupation", "व्यवसाय"],

            ["education", "Education", "शिक्षा"],

            ["district", "District", "जिला"],

            ["state", "State", "राज्य"],

            ["annual_income", "Annual Income", "वार्षिक आय"]
        ];

        fields.forEach(([key, en, hi]) => {

            if (data[key] == null) return;

            let value = plain(data[key]);

            if (

                key === "annual_income"

                && Number.isFinite(Number(value))

            ) {

                value = "₹" + Number(value)

                    .toLocaleString("en-IN");
            }

            const item = make(

                "div",

                "app-profile-item"
            );

            item.append(

                make("span", "", t(en, hi)),

                make("strong", "", value)
            );

            grid.append(item);
        });

        profile.append(grid);
    }


    // ================= DOCUMENT CHECKLIST =================

    function checkedDocuments() {

        return Array.from(

            documents.querySelectorAll(

                "input[type='checkbox']:checked"
            )

        ).map(input => input.value);
    }

    function updateProgress() {

        const total = documents.querySelectorAll(

            "input[type='checkbox']"
        ).length;

        const completed = checkedDocuments().length;

        const percent = total

            ? Math.round(completed / total * 100)

            : 0;

        progressFill.style.width = percent + "%";

        progressText.textContent = t(

            `${completed} of ${total} documents available (${percent}%)`,

            `${total} में से ${completed} दस्तावेज उपलब्ध (${percent}%)`
        );

        generateButton.disabled =

            loading

            || generating

            || !selectedMember()

            || !selectedScheme();

        renderSteps(

            lastApplication ? 4 :

            selectedScheme() ? 3 :

            selectedMember() ? 2 : 1
        );
    }

    function renderDocuments(preserved = []) {

        documents.replaceChildren();

        const scheme = selectedScheme();

        if (!scheme) {

            documents.append(

                make(

                    "p",

                    "app-status",

                    t(

                        "Select a scheme to view required documents.",

                        "आवश्यक दस्तावेज देखने के लिए योजना चुनें।"
                    )
                )
            );

            updateProgress();

            return;
        }

        const required = documentList(

            scheme.documents
        );

        if (!required.length) {

            documents.append(

                make(

                    "p",

                    "app-notice",

                    t(

                        "Document requirements are unavailable. Verify them on the official portal.",

                        "दस्तावेजों की जानकारी उपलब्ध नहीं है। आधिकारिक पोर्टल पर सत्यापित करें।"
                    )
                )
            );
        }

        required.forEach(documentName => {

            const label = make(

                "label",

                "app-document"
            );

            const checkbox = make("input");

            checkbox.type = "checkbox";

            checkbox.value = documentName;

            checkbox.checked =

                preserved.includes(documentName);

            checkbox.disabled = generating;

            checkbox.onchange = updateProgress;

            label.append(

                checkbox,

                make("span", "", documentName)
            );

            documents.append(label);
        });

        updateProgress();
    }


    // ================= SCHEME SELECTOR =================

    function renderSchemeOptions(

        preferred = "",

        preservedDocuments = []

    ) {

        const member = selectedMember();

        const schemes = schemesOf(member);

        schemeSelect.replaceChildren(

            new Option(

                t("Select a scheme", "योजना चुनें"),

                ""
            )
        );

        schemes.forEach(scheme => {

            const id = schemeId(scheme);

            if (!id) return;

            schemeSelect.add(

                new Option(

                    schemeName(scheme),

                    id
                )
            );
        });

        schemeSelect.disabled =

            generating || !member || !schemes.length;

        if (

            preferred

            && schemes.some(

                scheme => schemeId(scheme) === preferred
            )

        ) {

            schemeSelect.value = preferred;
        }

        renderProfile();

        renderDocuments(preservedDocuments);
    }


    // ================= AUTO SELECT FROM OTHER MODULES =================

    function applyPendingSelection() {

        if (!pendingSelection || !members.length) {

            return;
        }

        const selection = pendingSelection;

        const requestedCitizen = String(

            selection.citizen_id || ""
        );

        const requestedName = normalize(

            selection.citizen_name
        );

        const requestedScheme = String(

            selection.scheme_id

            || selection.schemeId

            || ""
        );

        const requestedSchemeName = normalize(

            selection.scheme_name

            || selection.schemeName
        );

        function matchesScheme(scheme) {

            return (

                requestedScheme

                && schemeId(scheme) === requestedScheme

            ) || (

                requestedSchemeName

                && normalize(schemeName(scheme))

                    === requestedSchemeName
            );
        }

        let candidates = members;

        if (requestedCitizen || requestedName) {

            candidates = members.filter(member => {

                if (requestedCitizen) {

                    return citizenId(member)

                        === requestedCitizen;
                }

                return normalize(citizenName(member))

                    === requestedName;
            });
        }

        const matches = candidates.filter(

            member => schemesOf(member).some(matchesScheme)
        );

        if (!matches.length) {

            status.textContent = t(

                "This scheme is not available for the selected demo profile. Choose another scheme or member.",

                "यह योजना चयनित डेमो प्रोफाइल के लिए उपलब्ध नहीं है। दूसरी योजना या सदस्य चुनें।"
            );

            return;
        }

        if (

            matches.length > 1

            && !requestedCitizen

            && !requestedName

        ) {

            status.textContent = t(

                "Choose the family member for your selected scheme.",

                "चयनित योजना के लिए परिवार सदस्य चुनें।"
            );

            return;
        }

        const member = matches[0];

        const scheme = schemesOf(member).find(

            matchesScheme
        );

        citizenSelect.value = citizenId(member);

        renderSchemeOptions(schemeId(scheme));

        pendingSelection = null;

        sessionStorage.removeItem("janSelectedScheme");

        status.textContent = t(

            "Selected scheme connected successfully. Review the required documents.",

            "योजना सफलतापूर्वक चुनी गई। आवश्यक दस्तावेज जाँचें।"
        );
    }


    // ================= LOAD DEMO FAMILY =================

    async function loadFamily() {

        if (loading || generating) return;

        loading = true;

        const previousCitizen = citizenSelect.value;

        const previousScheme = schemeSelect.value;

        const previousDocuments = checkedDocuments();

        loadButton.disabled = true;

        citizenSelect.disabled = true;

        schemeSelect.disabled = true;

        generateButton.disabled = true;

        status.textContent = t(

            "Loading demo family profiles...",

            "डेमो परिवार प्रोफाइल लोड हो रही हैं..."
        );

        try {

            const data = await request(

                "/api/applications/options?language="

                + encodeURIComponent(language())
            );

            if (!Array.isArray(data.members)) {

                throw new Error("Invalid family profiles");
            }

            members = data.members.filter(

                member => citizenId(member)
            );

            citizenSelect.replaceChildren(

                new Option(

                    t("Select family member", "परिवार सदस्य चुनें"),

                    ""
                )
            );

            members.forEach(member => {

                citizenSelect.add(

                    new Option(

                        citizenName(member),

                        citizenId(member)
                    )
                );
            });

            if (members.some(

                member => citizenId(member) === previousCitizen

            )) {

                citizenSelect.value = previousCitizen;
            }

            renderSchemeOptions(

                previousScheme,

                previousDocuments
            );

            status.textContent = t(

                "Demo profiles loaded. Select a citizen and scheme.",

                "डेमो प्रोफाइल लोड हो गई हैं। नागरिक और योजना चुनें।"
            );

            applyPendingSelection();

        } catch (error) {

            status.textContent = t(

                "Unable to load profiles. Check the Flask backend and retry.",

                "प्रोफाइल लोड नहीं हुईं। Flask बैकएंड जाँचें।"
            );

            console.error(

                "APPLICATION PROFILE ERROR:",

                error
            );

        } finally {

            loading = false;

            loadButton.disabled = false;

            citizenSelect.disabled = !members.length;

            schemeSelect.disabled =

                !selectedMember()

                || !schemesOf(selectedMember()).length;

            updateProgress();
        }
    }


    // ================= TRACKING CONNECTION =================

    function trackApplication(id) {

        if (!id) return;

        sessionStorage.setItem(

            "janLastApplicationId",

            id
        );

        window.dispatchEvent(

            new CustomEvent("jan:trackapplication", {

                detail: {

                    application_id: id
                }
            })
        );

        const input = $("janTrackId");

        if (input) {

            input.value = id;
        }

        $("applicationTracking")?.scrollIntoView({

            behavior: "smooth"
        });

        window.location.hash = "applicationTracking";
    }


    // ================= DOWNLOAD DRAFT =================

    function downloadDraft(data) {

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

            "JanSahayak-Demo-"

            + data.application_id

            + ".json";

        document.body.append(anchor);

        anchor.click();

        anchor.remove();

        setTimeout(

            () => URL.revokeObjectURL(url),

            1000
        );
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

            status.textContent = t(

                "Copy the application ID manually: ",

                "आवेदन आईडी स्वयं कॉपी करें: "

            ) + id;
        }
    }


    // ================= SAVED APPLICATION =================

    function renderSavedApplication() {

        savedCard.replaceChildren();

        const id = sessionStorage.getItem(

            "janLastApplicationId"
        );

        if (!id) return;

        const card = make(

            "div",

            "app-success"
        );

        card.append(

            make(

                "h3",

                "",

                t("Latest Demo Application", "नवीनतम डेमो आवेदन")
            ),

            make("div", "app-id", id),

            button(

                t("Track Application", "आवेदन ट्रैक करें"),

                "btn primary",

                () => trackApplication(id)
            )
        );

        savedCard.append(card);
    }


    // ================= DISPLAY GENERATED APPLICATION =================

    function renderApplication(data) {

        result.replaceChildren();

        const details = data.data || {};

        const id = String(data.application_id || "");

        const card = make(

            "div",

            "app-success"
        );

        card.append(

            make(

                "h3",

                "",

                t(

                    "Demo Application Created Successfully",

                    "डेमो आवेदन सफलतापूर्वक तैयार हुआ"
                )
            ),

            make(

                "p",

                "",

                t("Scheme: ", "योजना: ")

                + plain(

                    details.scheme_name

                    || data.scheme_name
                )
            ),

            make(

                "p",

                "",

                t("Status: ", "स्थिति: ")

                + plain(

                    data.application_status

                    || "Demo Draft"
                )
            ),

            make(

                "div",

                "app-id",

                id
            )
        );

        const completed = documentList(

            details.completed_documents
        );

        const pending = documentList(

            details.pending_documents
        );

        function appendDocuments(label, items) {

            card.append(

                make("h4", "", label)
            );

            if (!items.length) {

                card.append(

                    make(

                        "p",

                        "app-status",

                        t("None listed", "कोई सूचीबद्ध नहीं")
                    )
                );

                return;
            }

            const list = make(

                "ul",

                "app-document-list"
            );

            items.forEach(item => {

                list.append(

                    make("li", "", item)
                );
            });

            card.append(list);
        }

        appendDocuments(

            t("Available Documents", "उपलब्ध दस्तावेज"),

            completed
        );

        appendDocuments(

            t("Pending Documents", "बाकी दस्तावेज"),

            pending
        );

        const actions = make(

            "div",

            "app-actions"
        );

        const copyButton = button(

            t("Copy ID", "आईडी कॉपी करें"),

            "btn secondary",

            () => copyId(id, copyButton)
        );

        const receipt = make(

            "a",

            "btn secondary",

            t("Open Receipt / PDF", "रसीद / PDF खोलें")
        );

        receipt.href =

            API + "/api/demo-receipts/"

            + encodeURIComponent(id);

        receipt.target = "_blank";

        receipt.rel = "noopener noreferrer";

        actions.append(

            copyButton,

            button(

                t("Track Application", "आवेदन ट्रैक करें"),

                "btn primary",

                () => trackApplication(id)
            ),

            button(

                t("Download Draft", "ड्राफ्ट डाउनलोड करें"),

                "btn secondary",

                () => downloadDraft(data)
            ),

            receipt
        );

        card.append(

            actions,

            make(

                "p",

                "app-notice",

                t(

                    "This is a locally saved demonstration draft. It has not been submitted to any government department.",

                    "यह स्थानीय रूप से सहेजा गया डेमो ड्राफ्ट है। इसे किसी सरकारी विभाग में जमा नहीं किया गया है।"
                )
            )
        );

        result.append(card);

        renderSteps(4);
    }


    // ================= GENERATE APPLICATION =================

    async function generateApplication() {

        if (generating || loading) return;

        const member = selectedMember();

        const scheme = selectedScheme();

        if (!member || !scheme) {

            status.textContent = t(

                "Select a family member and scheme first.",

                "पहले परिवार सदस्य और योजना चुनें।"
            );

            return;
        }

        generating = true;

        const completed = checkedDocuments();

        generateButton.disabled = true;

        loadButton.disabled = true;

        citizenSelect.disabled = true;

        schemeSelect.disabled = true;

        documents.querySelectorAll("input")

            .forEach(input => input.disabled = true);

        status.textContent = t(

            "Preparing and saving your demo application...",

            "डेमो आवेदन तैयार और सहेजा जा रहा है..."
        );

        try {

            const data = await request(

                "/api/applications",

                {

                    method: "POST",

                    headers: {

                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({

                        citizen_id: citizenId(member),

                        scheme_id: schemeId(scheme),

                        completed_documents: completed,

                        language: language()
                    })
                },

                20000
            );

            if (!data.application_id) {

                throw new Error("Application ID missing");
            }

            lastApplication = data;

            const id = String(data.application_id);

            sessionStorage.setItem(

                "janLastApplicationId",

                id
            );

            const dashboardData = {

                application_id: id,

                scheme_name: schemeName(scheme),

                citizen_name: citizenName(member),

                application_status:

                    data.application_status || "Demo Draft",

                updated_at: new Date().toISOString()
            };

            sessionStorage.setItem(

                "janLastApplication",

                JSON.stringify(dashboardData)
            );

            window.dispatchEvent(

                new CustomEvent(

                    "jan:applicationcreated",

                    {

                        detail: dashboardData
                    }
                )
            );

            renderApplication(data);

            renderSavedApplication();

            status.textContent = t(

                "Demo application saved successfully.",

                "डेमो आवेदन सफलतापूर्वक सहेजा गया।"
            );

            result.scrollIntoView({

                behavior: "smooth",

                block: "nearest"
            });

        } catch (error) {

            status.textContent = t(

                "Application confirmation failed. Check Application History before retrying to avoid duplicate drafts.",

                "आवेदन की पुष्टि नहीं हुई। दोबारा आवेदन बनाने से पहले आवेदन इतिहास जाँचें।"
            );

            console.error(

                "APPLICATION ERROR:",

                error
            );

        } finally {

            generating = false;

            loadButton.disabled = false;

            citizenSelect.disabled = !members.length;

            schemeSelect.disabled =

                !selectedMember()

                || !schemesOf(selectedMember()).length;

            documents.querySelectorAll("input")

                .forEach(input => input.disabled = false);

            updateProgress();
        }
    }


    // ================= LANGUAGE =================

    function updateLanguage() {

        title.textContent = t(

            "Smart Application Assistant",

            "स्मार्ट आवेदन सहायक"
        );

        subtitle.textContent = t(

            "Prepare a demo application using your selected family profile and scheme.",

            "चयनित परिवार प्रोफाइल और योजना से डेमो आवेदन तैयार करें।"
        );

        formTitle.textContent = t(

            "Prepare Your Application",

            "अपना आवेदन तैयार करें"
        );

        loadButton.textContent = t(

            "Load Demo Family",

            "डेमो परिवार लोड करें"
        );

        citizenLabel.textContent = t(

            "Select Family Member",

            "परिवार सदस्य चुनें"
        );

        schemeLabel.textContent = t(

            "Select Government Scheme",

            "सरकारी योजना चुनें"
        );

        documentTitle.textContent = t(

            "Required Documents",

            "आवश्यक दस्तावेज"
        );

        profileTitle.textContent = t(

            "Citizen Profile",

            "नागरिक प्रोफाइल"
        );

        generateButton.textContent = t(

            "Generate Demo Application",

            "डेमो आवेदन तैयार करें"
        );

        notice.textContent = t(

            "Demo mode only. Check only the documents available in your demonstration. Do not upload real Aadhaar, bank details or personal documents.",

            "केवल डेमो मोड। वास्तविक आधार, बैंक जानकारी या व्यक्तिगत दस्तावेज अपलोड न करें।"
        );

        if (!members.length) {

            citizenSelect.replaceChildren(

                new Option(

                    t("Load demo family first", "पहले डेमो परिवार लोड करें"),

                    ""
                )
            );

            schemeSelect.replaceChildren(

                new Option(

                    t("Select a scheme", "योजना चुनें"),

                    ""
                )
            );
        }

        renderProfile();

        renderSavedApplication();

        if (lastApplication) {

            renderApplication(lastApplication);
        }

        updateProgress();
    }


    // ================= EVENTS =================

    citizenSelect.onchange = () => {

        lastApplication = null;

        result.replaceChildren();

        renderSchemeOptions();

        if (pendingSelection) {

            pendingSelection = {

                ...pendingSelection,

                citizen_id: citizenSelect.value,

                citizen_name: ""
            };

            applyPendingSelection();
        }
    };

    schemeSelect.onchange = () => {

        lastApplication = null;

        pendingSelection = null;

        sessionStorage.removeItem("janSelectedScheme");

        result.replaceChildren();

        renderDocuments();
    };

    window.addEventListener(

        "jan:schemeapply",

        event => {

            pendingSelection = event.detail;

            if (!pendingSelection) return;

            sessionStorage.setItem(

                "janSelectedScheme",

                JSON.stringify(pendingSelection)
            );

            if (generating) {

                return;
            }

            lastApplication = null;

            result.replaceChildren();

            if (members.length) {

                applyPendingSelection();

            } else {

                loadFamily();
            }
        }
    );

    window.addEventListener(

        "jan:languagechange",

        () => {

            updateLanguage();

            if (

                members.length

                && !loading

                && !generating

            ) {

                loadFamily();
            }
        }
    );


    // ================= PUBLIC INTERFACE =================

    window.JanApplications = {

        loadFamily,

        getMembers: () => members.slice(),

        getLastApplication: () => lastApplication,

        track: trackApplication,

        selectScheme: selection => {

            window.dispatchEvent(

                new CustomEvent(

                    "jan:schemeapply",

                    {

                        detail: selection
                    }
                )
            );
        },

        open: () => section.scrollIntoView({

            behavior: "smooth"
        })
    };


    // ================= INITIALIZATION =================

    pendingSelection = readStorage(

        "janSelectedScheme"
    );

    updateLanguage();

    renderDocuments();

    if (pendingSelection) {

        loadFamily();
    }

    console.log(

        "JANSAHAYAK APPLICATION ASSISTANT READY"
    );

});