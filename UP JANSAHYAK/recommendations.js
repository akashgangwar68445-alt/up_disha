document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const API = (["localhost", "127.0.0.1"].includes(window.location.hostname)
        ? "http://127.0.0.1:5000"
        : window.location.origin);

    const DEMO_ID = "DEMO-FAM-001";

    const $ = id => document.getElementById(id);

    let latestData = null;
    let loading = false;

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

    // ================= PREMIUM STYLING =================

    const style = make("style");

    style.textContent = `

        #familyRecommendation {
            scroll-margin-top: 130px;
        }

        .family-intro {
            max-width: 750px;
            margin: 0 auto 25px;
            text-align: center;
            color: var(--muted);
        }

        .family-form {
            max-width: 850px;
            margin: 0 auto 30px;
            padding: 28px;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 18px;
            box-shadow: var(--shadow);
        }

        .family-input-row {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            margin-top: 15px;
        }

        .family-input-row input {
            flex: 1;
            min-width: 180px;
            padding: 14px;
            border: 1px solid var(--border);
            border-radius: 9px;
            background: var(--background);
            color: var(--text);
        }

        .family-status {
            margin-top: 15px;
            color: var(--muted);
            font-size: .9rem;
        }

        .family-summary {
            display: grid;
            grid-template-columns:
                repeat(4, minmax(0, 1fr));
            gap: 16px;
            margin: 25px 0;
        }

        .family-stat {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 22px 15px;
            text-align: center;
            box-shadow: var(--shadow);
        }

        .family-stat strong {
            display: block;
            font-size: 1.45rem;
            color: var(--green);
            overflow-wrap: anywhere;
        }

        .family-stat span {
            display: block;
            margin-top: 8px;
            color: var(--muted);
            font-size: .8rem;
        }

        .family-member {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 25px;
            margin: 25px 0;
            box-shadow: var(--shadow);
        }

        .family-member-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 20px;
        }

        .family-avatar {
            width: 52px;
            height: 52px;
            flex-shrink: 0;
            border-radius: 50%;
            display: grid;
            place-items: center;
            background: #13834b;
            color: white;
            font-size: 1.4rem;
            font-weight: bold;
        }

        .family-member-header h3 {
            margin: 0 0 5px;
        }

        .family-member-header p {
            color: var(--muted);
            font-size: .85rem;
        }

        .family-group {
            margin: 18px 0;
            padding: 16px;
            border: 1px solid var(--border);
            border-radius: 12px;
        }

        .family-group summary {
            cursor: pointer;
            font-weight: 700;
            padding: 8px 0;
        }

        .family-group.match summary {
            color: var(--green);
        }

        .family-group.verify summary {
            color: #b7791f;
        }

        .family-group.no-match summary {
            color: var(--muted);
        }

        .family-scheme-grid {
            display: grid;
            grid-template-columns:
                repeat(2, minmax(0, 1fr));
            gap: 16px;
            margin-top: 15px;
        }

        .family-scheme {
            overflow: hidden;
            background: var(--background);
            border: 1px solid var(--border);
            border-radius: 12px;
        }

        .family-scheme .scheme-image-wrap,
        .family-photo {
            height: 190px;
            min-height: 190px;
            overflow: hidden;
            position: relative;
            background: #dcebe2;
        }

        .family-scheme img {
            width: 100%;
            height: 190px;
            object-fit: cover;
        }

        .family-scheme-body {
            padding: 18px;
        }

        .family-scheme h4 {
            margin: 8px 0 12px;
            line-height: 1.5;
        }

        .family-scheme p {
            white-space: pre-line;
            color: var(--muted);
            font-size: .85rem;
            line-height: 1.7;
        }

        .family-actions {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 15px;
        }

        .family-actions .btn {
            font-size: .8rem;
        }

        .family-notice {
            padding: 15px;
            border-left: 4px solid var(--saffron);
            background: var(--background);
            border-radius: 8px;
            color: var(--muted);
            font-size: .85rem;
            margin-top: 15px;
        }

        .family-credit {
            position: absolute;
            right: 7px;
            bottom: 7px;
            background: #000b;
            color: white !important;
            padding: 4px 7px;
            font-size: 10px;
            border-radius: 5px;
        }

        @media(max-width: 800px) {

            .family-summary {
                grid-template-columns:
                    repeat(2, minmax(0, 1fr));
            }
        }

        @media(max-width: 600px) {

            .family-scheme-grid {
                grid-template-columns: 1fr;
            }

            .family-member,
            .family-form {
                padding: 16px;
            }

            .family-input-row input {
                flex-basis: 100%;
            }

            .family-input-row button {
                flex: 1;
            }
        }
    `;

    document.head.append(style);

    // ================= CREATE SECTION =================

    let section = $("familyRecommendation");

    if (!section) {

        section = make(
            "section",
            "section alternate"
        );

        section.id = "familyRecommendation";

        const mount = $("familyRecommendationMount");

        if (mount) {

            mount.append(section);

        } else {

            const application = $("applicationAssistant");

            if (application) {

                application.before(section);

            } else {

                document.querySelector("main")
                    ?.append(section);
            }
        }
    }

    if (section.dataset.initialized === "true") {
        return;
    }

    section.dataset.initialized = "true";

    section.replaceChildren();

    const heading = make(
        "div",
        "section-heading"
    );

    const title = make("h2");

    title.id = "janFamilyTitle";

    heading.append(title);

    const description = make(
        "p",
        "family-intro"
    );

    description.id = "janFamilyDescription";

    const form = make(
        "form",
        "family-form"
    );

    form.id = "janFamilyForm";

    const label = make("label");

    label.htmlFor = "janFamilyId";

    const inputRow = make(
        "div",
        "family-input-row"
    );

    const familyInput = make("input");

    familyInput.id = "janFamilyId";

    familyInput.type = "text";

    familyInput.required = true;

    familyInput.maxLength = 60;

    familyInput.autocomplete = "off";

    const submit = make(
        "button",
        "btn primary"
    );

    submit.id = "janFamilySubmit";

    submit.type = "submit";

    const demo = button(

        "",

        "btn secondary",

        () => {

            familyInput.value = DEMO_ID;

            form.requestSubmit();
        }
    );

    demo.id = "janDemoButton";

    inputRow.append(
        familyInput,
        submit,
        demo
    );

    const notice = make(
        "p",
        "family-notice"
    );

    const status = make(
        "p",
        "family-status"
    );

    status.id = "janFamilyStatus";

    status.setAttribute("role", "status");

    status.setAttribute("aria-live", "polite");

    form.append(
        label,
        inputRow,
        notice,
        status
    );

    const results = make("div");

    results.id = "janFamilyResults";

    section.append(
        heading,
        description,
        form,
        results
    );

    // ================= SCHEME CONNECTION =================

    function findScheme(item) {

        const catalog =

            window.JanCatalog?.getRecords?.()

            || [];

        const shared =

            window.JanSchemes?.getRecords?.()

            || [];

        const records = catalog.length

            ? catalog : shared;

        const id = String(
            item.scheme_id || item.id || ""
        );

        const name = normalize(
            item.scheme_name || item.name
        );

        return records.find(scheme => {

            const schemeId = String(
                scheme.scheme_id || scheme.id || ""
            );

            if (id && schemeId === id) {

                return true;
            }

            return name && [

                scheme.name,

                scheme.name_hindi,

                scheme.name_hi,

                scheme.scheme_name

            ].some(value =>

                normalize(value) === name
            );

        }) || {

            ...item,

            name: item.scheme_name || item.name,

            category: item.category || "welfare"
        };
    }

    // ================= REPRESENTATIVE PHOTOGRAPH =================

    function createPhoto(scheme) {

        const engine = window.JanSchemes;

        if (engine?.createPhoto) {

            return engine.createPhoto(scheme);
        }

        const wrapper = make(
            "div",
            "family-photo"
        );

        const image = make("img");

        image.loading = "lazy";

        image.alt = t(

            "Representative photograph",

            "प्रतिनिधि फोटो"
        );

        const photos = {

            farmer: "photo-1500937386664-56d1dfef3854",

            agriculture: "photo-1500937386664-56d1dfef3854",

            student: "photo-1503676260728-1c00da094a0b",

            education: "photo-1503676260728-1c00da094a0b",

            health: "photo-1576091160399-112ba8d25d1d",

            housing: "photo-1564013799919-ab600027ffc6",

            women: "photo-1573496359142-b8d87734a5a2",

            welfare: "photo-1529156069898-49953e39b3ac"
        };

        const id = photos[
            normalize(scheme.category)
        ] || photos.welfare;

        image.src =

            "https://images.unsplash.com/"

            + id

            + "?auto=format&fit=crop&w=700&q=80";

        const credit = make(

            "a",

            "family-credit",

            "Representative photo"
        );

        credit.href = "https://unsplash.com/";

        credit.target = "_blank";

        credit.rel = "noopener noreferrer";

        image.onerror = () => {

            wrapper.replaceChildren(

                make(

                    "p",

                    "photo-placeholder",

                    t(

                        "Photograph unavailable",

                        "फोटो उपलब्ध नहीं है"
                    )
                )
            );
        };

        wrapper.append(image, credit);

        return wrapper;
    }

    // ================= APPLICATION LINK =================

    function prepareApplication(item, member) {

        const scheme = findScheme(item);

        const selected = {

            scheme_id:

                scheme.scheme_id

                || scheme.id

                || item.scheme_id

                || "",

            scheme_name:

                scheme.name

                || item.scheme_name

                || "",

            citizen_id:

                member.citizen_id || "",

            citizen_name:

                member.citizen_name || member.name || ""
        };

        sessionStorage.setItem(

            "janSelectedScheme",

            JSON.stringify(selected)
        );

        window.dispatchEvent(

            new CustomEvent("jan:schemeapply", {

                detail: selected
            })
        );

        const target = $("applicationAssistant");

        target?.scrollIntoView({

            behavior: "smooth"
        });

        window.location.hash =

            "applicationAssistant";
    }

    // ================= SCHEME CARD =================

    function createRecommendation(
        item,
        member,
        type
    ) {

        const scheme = findScheme(item);

        const card = make(
            "article",
            "family-scheme"
        );

        const body = make(
            "div",
            "family-scheme-body"
        );

        const name =

            window.JanSchemes?.schemeName?.(scheme)

            || item.scheme_name

            || scheme.name

            || t("Government Scheme", "सरकारी योजना");

        const labels = {

            match: t(

                "Potential Match",

                "संभावित पात्रता"
            ),

            verify: t(

                "Verification Required",

                "सत्यापन आवश्यक"
            ),

            "no-match": t(

                "Not Matched",

                "मानदंड से मेल नहीं"
            )
        };

        body.append(

            make("span", "tag", labels[type]),

            make("h4", "", name)
        );

        const fields = [

            [

                t("Reasons", "कारण"),

                item.reasons || item.reason
            ],

            [

                t("Benefits", "लाभ"),

                item.benefits || scheme.benefits
            ],

            [

                t("Documents", "दस्तावेज"),

                item.documents || scheme.documents
            ]
        ];

        fields.forEach(([label, value]) => {

            if (!plain(value)) return;

            body.append(

                make("strong", "", label),

                make("p", "", plain(value))
            );
        });

        const actions = make(
            "div",
            "family-actions"
        );

        actions.append(

            button(

                t("View Details", "विवरण देखें"),

                "btn secondary",

                () => {

                    if (window.JanSchemes?.openScheme) {

                        window.JanSchemes.openScheme(
                            scheme
                        );

                    } else {

                        window.location.href =

                            "all-schemes.html?q="

                            + encodeURIComponent(name);
                    }
                }
            )
        );

        if (type !== "no-match") {

            actions.append(

                button(

                    t(

                        "Prepare Demo Application",

                        "डेमो आवेदन तैयार करें"
                    ),

                    "btn primary",

                    () => prepareApplication(
                        item,
                        member
                    )
                )
            );
        }

        try {

            const url = new URL(

                item.official_website

                || scheme.official_website
            );

            if (["https:", "http:"]
                .includes(url.protocol)) {

                const link = make(

                    "a",

                    "btn secondary",

                    t(

                        "Official Portal",

                        "आधिकारिक पोर्टल"
                    )
                );

                link.href = url.href;

                link.target = "_blank";

                link.rel = "noopener noreferrer";

                actions.append(link);
            }

        } catch {}

        body.append(actions);

        card.append(

            createPhoto(scheme),

            body
        );

        return card;
    }

    // ================= RECOMMENDATION GROUPS =================

    function createGroup(
        title,
        items,
        member,
        type
    ) {

        const records = Array.isArray(items)

            ? items : [];

        const group = make(

            "details",

            "family-group " + type
        );

        group.open = type === "match";

        const summary = make(

            "summary",

            "",

            title + " (" + records.length + ")"
        );

        group.append(summary);

        if (!records.length) {

            group.append(

                make(

                    "p",

                    "",

                    t(

                        "No schemes in this group.",

                        "इस श्रेणी में कोई योजना नहीं है।"
                    )
                )
            );

            return group;
        }

        const grid = make(

            "div",

            "family-scheme-grid"
        );

        let rendered = false;

        function renderCards() {

            if (rendered) return;

            rendered = true;

            records.forEach(item => {

                if (!item || typeof item !== "object") {

                    return;
                }

                grid.append(

                    createRecommendation(

                        item,

                        member,

                        type
                    )
                );
            });
        }

        group.append(grid);

        if (group.open) renderCards();

        group.addEventListener("toggle", () => {

            if (group.open) renderCards();
        });

        return group;
    }

    // ================= SUMMARY STATISTICS =================

    function stat(value, label) {

        const card = make(

            "div",

            "family-stat"
        );

        card.append(

            make("strong", "", String(value)),

            make("span", "", label)
        );

        return card;
    }

    function membersOf(data) {

        return Array.isArray(data?.recommendations)

            ? data.recommendations : [];
    }

    function totalMatches(members, key) {

        return members.reduce(

            (sum, member) =>

                sum + (

                    Array.isArray(member[key])

                        ? member[key].length : 0
                ),

            0
        );
    }

    // ================= RENDER FAMILY RESULTS =================

    function renderResults(data) {

        results.replaceChildren();

        const members = membersOf(data);

        const potential = totalMatches(

            members,

            "potential_matches"
        );

        const verification = totalMatches(

            members,

            "needs_verification"
        );

        const unmatched = totalMatches(

            members,

            "not_matched"
        );

        const summary = make(

            "div",

            "family-summary"
        );

        summary.append(

            stat(

                data.total_members ?? members.length,

                t("Family Members", "परिवार के सदस्य")
            ),

            stat(

                potential,

                t("Potential Matches", "संभावित पात्रता")
            ),

            stat(

                verification,

                t("Need Verification", "सत्यापन आवश्यक")
            ),

            stat(

                unmatched,

                t("Not Matched", "मेल नहीं")
            )
        );

        results.append(summary);

        const profile = make(

            "div",

            "family-form"
        );

        profile.append(

            make(

                "h3",

                "",

                t("Demo Family Profile", "डेमो परिवार प्रोफाइल")
            ),

            make(

                "p",

                "",

                t("Family ID: ", "परिवार आईडी: ")

                + (data.family_id || DEMO_ID)
            ),

            make(

                "p",

                "",

                t("District: ", "जिला: ")

                + (data.district || "—")
            ),

            make(

                "p",

                "",

                t("Annual Income: ", "वार्षिक आय: ")

                + (

                    data.annual_income == null

                        ? "—"

                        : "₹" + Number(

                            data.annual_income

                        ).toLocaleString("en-IN")
                )
            )
        );

        results.append(profile);

        members.forEach(member => {

            const card = make(

                "article",

                "family-member"
            );

            const header = make(

                "div",

                "family-member-header"
            );

            const name =

                member.citizen_name

                || member.name

                || t("Family Member", "परिवार सदस्य");

            const avatar = make(

                "div",

                "family-avatar",

                name.charAt(0).toUpperCase()
            );

            const info = make("div");

            info.append(

                make("h3", "", name),

                make(

                    "p",

                    "",

                    t(

                        "Schemes checked: ",

                        "जाँची गई योजनाएँ: "
                    )

                    + (

                        member.total_schemes_checked

                        ?? "—"
                    )
                )
            );

            header.append(avatar, info);

            card.append(

                header,

                createGroup(

                    t(

                        "Potentially Eligible Schemes",

                        "संभावित पात्र योजनाएँ"
                    ),

                    member.potential_matches,

                    member,

                    "match"
                ),

                createGroup(

                    t(

                        "Schemes Requiring Verification",

                        "सत्यापन आवश्यक योजनाएँ"
                    ),

                    member.needs_verification,

                    member,

                    "verify"
                ),

                createGroup(

                    t(

                        "Schemes Not Matched",

                        "मानदंड से मेल नहीं खाने वाली योजनाएँ"
                    ),

                    member.not_matched,

                    member,

                    "no-match"
                )
            );

            if (member.disclaimer) {

                card.append(

                    make(

                        "p",

                        "family-notice",

                        plain(member.disclaimer)
                    )
                );
            }

            results.append(card);
        });

        if (!members.length) {

            results.append(

                make(

                    "p",

                    "family-notice",

                    t(

                        "No member recommendations returned.",

                        "सदस्यों के लिए सुझाव उपलब्ध नहीं हैं।"
                    )
                )
            );
        }

        results.append(

            make(

                "p",

                "family-notice",

                t(

                    "Recommendations are indicative and based on demo records. Final eligibility must be verified by the relevant government department.",

                    "सुझाव डेमो रिकॉर्ड पर आधारित हैं। अंतिम पात्रता का सत्यापन संबंधित सरकारी विभाग द्वारा किया जाना चाहिए।"
                )
            )
        );

        // Connect real calculated statistics
        // to the upcoming citizen dashboard.

        const dashboardData = {

            family_id: data.family_id || DEMO_ID,

            total_members:

                data.total_members ?? members.length,

            potential_matches: potential,

            needs_verification: verification,

            not_matched: unmatched,

            updated_at: new Date().toISOString()
        };

        sessionStorage.setItem(

            "janFamilySummary",

            JSON.stringify(dashboardData)
        );

        window.dispatchEvent(

            new CustomEvent(

                "jan:recommendationsloaded",

                {

                    detail: dashboardData
                }
            )
        );
    }

    // ================= API REQUEST =================

    async function loadRecommendations(familyId) {

        if (loading) return;

        const id = String(familyId || "")

            .trim()

            .toUpperCase();

        if (!/^DEMO-FAM-[A-Z0-9-]+$/.test(id)) {

            status.textContent = t(

                "Use a demo Family ID such as DEMO-FAM-001.",

                "DEMO-FAM-001 जैसी डेमो परिवार आईडी उपयोग करें।"
            );

            return;
        }

        loading = true;

        submit.disabled = true;

        demo.disabled = true;

        status.textContent = t(

            "Analyzing family profile and matching schemes...",

            "परिवार प्रोफाइल और योजनाओं का विश्लेषण हो रहा है..."
        );

        const controller = new AbortController();

        const timeout = setTimeout(

            () => controller.abort(),

            15000
        );

        try {

            const response = await fetch(

                API + "/api/recommendations",

                {

                    method: "POST",

                    headers: {

                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({

                        family_id: id,

                        language: language()
                    }),

                    signal: controller.signal
                }
            );

            const data = await response.json();

            if (

                !response.ok

                || data.status !== "success"

                || !data.data

            ) {

                throw new Error(

                    plain(data.message)

                    || "Recommendations unavailable"
                );
            }

            latestData = data.data;

            renderResults(latestData);

            status.textContent = t(

                "Family recommendations loaded successfully.",

                "परिवार के लिए योजना सुझाव प्राप्त हो गए हैं।"
            );

            console.log(

                "FAMILY RECOMMENDATIONS READY"
            );

        } catch (error) {

            latestData = null;

            results.replaceChildren();

            sessionStorage.removeItem(

                "janFamilySummary"
            );

            window.dispatchEvent(

                new CustomEvent(

                    "jan:recommendationsloaded",

                    { detail: null }
                )
            );

            status.textContent = t(

                "Unable to load recommendations. Check the Family ID and Flask backend.",

                "सुझाव प्राप्त नहीं हुए। परिवार आईडी और Flask बैकएंड जाँचें।"
            );

            console.error(

                "FAMILY RECOMMENDATION ERROR:",

                error
            );

        } finally {

            clearTimeout(timeout);

            loading = false;

            submit.disabled = false;

            demo.disabled = false;
        }
    }

    // ================= LANGUAGE =================

    function updateLanguage() {

        title.textContent = t(

            "Smart Family Recommendations",

            "स्मार्ट परिवार योजना सुझाव"
        );

        description.textContent = t(

            "Discover potentially suitable government schemes for each member of your demo family.",

            "अपने डेमो परिवार के प्रत्येक सदस्य के लिए संभावित सरकारी योजनाएँ खोजें।"
        );

        label.textContent = t(

            "Enter Demo Family ID",

            "डेमो परिवार आईडी दर्ज करें"
        );

        familyInput.placeholder = DEMO_ID;

        submit.textContent = t(

            "Find My Schemes",

            "मेरी योजनाएँ खोजें"
        );

        demo.textContent = t(

            "Try Demo Family",

            "डेमो परिवार देखें"
        );

        notice.textContent = t(

            "Demo mode only. Do not enter real Aadhaar numbers or sensitive family information.",

            "केवल डेमो मोड। वास्तविक आधार नंबर या संवेदनशील पारिवारिक जानकारी दर्ज न करें।"
        );
    }

    // ================= EVENTS =================

    form.addEventListener("submit", event => {

        event.preventDefault();

        loadRecommendations(

            familyInput.value
        );
    });

    window.addEventListener(

        "jan:languagechange",

        () => {

            updateLanguage();

            if (latestData && !loading) {

                loadRecommendations(

                    latestData.family_id

                    || familyInput.value

                    || DEMO_ID
                );
            }
        }
    );

    window.JanRecommendations = {

        load: loadRecommendations,

        getData: () => latestData,

        open: () => section.scrollIntoView({

            behavior: "smooth"
        })
    };

    // ================= INITIALIZATION =================

    updateLanguage();

    console.log(

        "JANSAHAYAK FAMILY RECOMMENDATIONS INITIALIZED"
    );

});