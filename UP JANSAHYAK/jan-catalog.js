/* ==========================================
   UP JANSAHAYAK - PREMIUM SCHEME CATALOG
   ALL SCHEMES + IMAGES + SEARCH + FILTERS
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const $ = id => document.getElementById(id);

    const root = $("janFullCatalog");

    if (!root) return;

    const API = (["localhost", "127.0.0.1"].includes(window.location.hostname)
        ? "http://127.0.0.1:5000"
        : window.location.origin);
    const IMAGE_PATH = "assets/jan-premium/";
    const PAGE_SIZE = 12;

    let records = [];
    let currentPage = 1;
    let activeCategory = "all";
    let searchQuery = "";
    let sortOrder = "default";
    let loading = false;
    let showAll = false;
    let searchTimer = null;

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

    function plain(value) {

        if (value == null) return "";

        if (Array.isArray(value)) {
            return value.map(plain).join(" ");
        }

        if (typeof value === "object") {
            return Object.values(value)
                .map(plain)
                .join(" ");
        }

        return String(value);
    }

    function normalize(value) {

        return plain(value)
            .normalize("NFKC")
            .toLowerCase()
            .trim();
    }

    function field(scheme, key) {

        if (language() === "hi") {

            return plain(

                scheme[key + "_hindi"] ||
                scheme[key + "_hi"] ||
                scheme[key]

            );
        }

        return plain(scheme[key]);
    }

    function schemeName(scheme) {

        return field(scheme, "name") ||
               field(scheme, "scheme_name") ||
               t("Government Scheme", "सरकारी योजना");
    }

    function button(text, className, action) {

        const element = make(
            "button",
            className,
            text
        );

        element.type = "button";

        element.addEventListener(
            "click",
            action
        );

        return element;
    }

    function safeURL(value) {

        try {

            const url = new URL(value);

            if (!["http:", "https:"]
                .includes(url.protocol)) return null;

            if (url.username || url.password) return null;

            return url.href;

        } catch {

            return null;
        }
    }

    function scrollToSection(element = root) {

        element.scrollIntoView({

            behavior: window.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches ? "auto" : "smooth",

            block: "start"

        });
    }

    // ================= CATEGORY MAPPING =================

    const aliases = {

        agriculture: "farmer",
        farmers: "farmer",
        student: "education",
        students: "education",
        healthcare: "health",
        medical: "health",
        senior: "pension",
        senior_citizen: "pension",
        senior_citizens: "pension",
        insurance: "banking",
        social_welfare: "welfare",
        women_and_child_welfare: "women",
        skill_development: "skill",
        किसान: "farmer",
        कृषि: "farmer",
        महिला: "women",
        शिक्षा: "education",
        स्वास्थ्य: "health",
        आवास: "housing"

    };

    function categoryOf(scheme) {

        const value = normalize(scheme.category)
            .replace(/[\s-]+/g, "_");

        return aliases[value] || value || "other";
    }

    const categoryLabels = {

        all: ["All Schemes", "सभी योजनाएँ"],

        farmer: ["Agriculture", "कृषि"],

        education: ["Education", "शिक्षा"],

        women: ["Women Welfare", "महिला कल्याण"],

        health: ["Healthcare", "स्वास्थ्य"],

        housing: ["Housing", "आवास"],

        employment: ["Employment", "रोजगार"],

        pension: ["Pension", "पेंशन"],

        disability: ["Disability Welfare", "दिव्यांग कल्याण"],

        banking: ["Banking & Insurance", "बैंकिंग और बीमा"],

        business: ["Business", "व्यवसाय"],

        skill: ["Skill Development", "कौशल विकास"],

        food: ["Food Security", "खाद्य सुरक्षा"],

        energy: ["Energy", "ऊर्जा"],

        water: ["Water", "जल"],

        child: ["Child Welfare", "बाल कल्याण"],

        welfare: ["Social Welfare", "समाज कल्याण"],

        other: ["Other", "अन्य"]

    };

    function categoryLabel(category) {

        const label = categoryLabels[category];

        return label

            ? t(label[0], label[1])

            : category.replace(/_/g, " ");
    }

    // ================= SCHEME IMAGE MAPPING =================

    const imageRules = [

        [/scholarship|छात्रवृत्ति/i, "scholarship"],

        [/kanya|sumangala|कन्या|बालिका/i, "girl"],

        [/tablet|smartphone|digishakti|टैबलेट/i,
            "education"],

        [/awas|housing|आवास/i, "housing"],

        [/ayushman|hospital|medical|आयुष्मान|स्वास्थ्य/i,
            "health"],

        [/ujjwala|lpg|उज्ज्वला/i, "women"],

        [/kisan|farmer|fasal|agriculture|किसान|कृषि/i,
            "farmer"],

        [/old age|senior|वृद्ध/i, "senior"],

        [/pension|पेंशन/i, "pension"],

        [/skill|kaushal|training|कौशल/i, "skill"],

        [/mudra|business|svanidhi|loan|उद्यम|ऋण/i,
            "business"],

        [/employment|mgnrega|worker|रोजगार|मनरेगा/i,
            "employment"],

        [/women|mahila|mission shakti|महिला/i,
            "women"],

        [/student|education|school|छात्र|शिक्षा/i,
            "education"],

        [/child|anganwadi|poshan|बाल|पोषण/i,
            "child"]

    ];

    const categoryImages = {

        farmer: "farmer",
        education: "education",
        women: "women",
        health: "health",
        housing: "housing",
        employment: "employment",
        pension: "pension",
        banking: "business",
        business: "business",
        skill: "skill",
        child: "child"

    };

    function imageKey(scheme) {

        const text = normalize([

            scheme.name,
            scheme.name_hindi,
            scheme.name_hi,
            scheme.scheme_name,
            scheme.scheme_name_hindi,
            scheme.scheme_name_hi

        ]);

        const match = imageRules.find(

            ([pattern]) => pattern.test(text)

        );

        if (match) return match[1];

        return categoryImages[
            categoryOf(scheme)
        ] || null;
    }

    // ================= CREATE SCHEME PHOTO =================

    function createPhoto(scheme) {

        const wrapper = make(
            "div",
            "jc-image"
        );

        const img = make("img");

        const key = imageKey(scheme);

        const localImage = key

            ? IMAGE_PATH + key + ".webp"

            : null;

        const suppliedImage = safeURL(
    window.getSchemeImage?.(scheme) ||
    scheme.image_url ||
    scheme.photo_url
);

        const images = [...new Set(
[suppliedImage, localImage].filter(Boolean)

        )];

        let imageIndex = 0;

        img.alt = t(

            "Illustrative image for " + schemeName(scheme),

            schemeName(scheme) + " का प्रतिनिधि चित्र"

        );

        img.loading = "lazy";
        img.decoding = "async";

        function placeholder() {

            wrapper.replaceChildren();

            const box = make(

                "div",

                "photo-placeholder",

                "📋 " + schemeName(scheme)

            );

            box.style.cssText =

                "width:100%;height:100%;" +
                "min-height:130px;" +
                "display:grid;place-items:center;" +
                "padding:15px;text-align:center;" +
                "background:var(--background);" +
                "color:var(--text);";

            wrapper.append(box);
        }

        img.addEventListener("error", () => {

            imageIndex++;

            if (imageIndex < images.length) {

                img.src = images[imageIndex];

            } else {

                placeholder();
            }

        });

        if (!images.length) {

            placeholder();

            return wrapper;
        }

        wrapper.append(img);

        const label = make(

            "span",

            "jan-local-image-label",

            t("Illustrative image", "प्रतिनिधि चित्र")

        );

        wrapper.append(label);

        img.src = images[0];

        return wrapper;
    }

    // ================= BUILD CATALOG UI =================

    root.classList.add("jc");

    root.replaceChildren();

    const header = make("div", "jc-header");

    const eyebrow = make("span", "jc-eyebrow");

    const title = make("h2", "jc-title");

    const description = make("p", "jc-description");

    header.append(
        eyebrow,
        title,
        description
    );

    // ================= SEARCH TOOLBAR =================

    const tools = make("div", "jc-tools");

    const searchWrap = make(
        "div",
        "jc-search-wrap"
    );

    const search = make("input", "jc-search");

    search.id = "janCatalogSearch";
    search.type = "search";
    search.autocomplete = "off";

    searchWrap.append(
        make("span", "jc-search-icon", "🔍"),
        search
    );

    const categorySelect = make("select");

    categorySelect.id = "janCatalogCategory";

    const sortSelect = make("select");

    sortSelect.id = "janCatalogSort";

    const stopVoice = button(

        "",

        "btn secondary",

        () => window.speechSynthesis?.cancel()

    );

    const resetButton = button(

        "",

        "btn secondary",

        resetFilters

    );

    tools.append(

        searchWrap,
        categorySelect,
        sortSelect,
        stopVoice,
        resetButton

    );

    // ================= CATEGORY BUTTONS =================

    const categories = make(
        "div",
        "jc-categories"
    );

    const resultBar = make(
        "div",
        "jc-result-bar"
    );

    const resultCount = make(
        "p",
        "jc-result-count"
    );

    resultCount.setAttribute("role", "status");

    resultCount.setAttribute("aria-live", "polite");

    const showAllButton = button(

        "",

        "btn primary",

        () => {

            showAll = !showAll;

            currentPage = 1;

            render();

            scrollToSection(resultBar);

        }

    );

    resultBar.append(
        resultCount,
        showAllButton
    );

    const grid = make("div", "jc-grid");

    grid.id = "janCatalogGrid";

    const pagination = make(
        "div",
        "jc-pagination"
    );

    const pageInfo = make(
        "p",
        "jc-page-info"
    );

    const disclaimer = make(
        "p",
        "jc-disclaimer"
    );

    root.append(

        header,
        tools,
        categories,
        resultBar,
        grid,
        pagination,
        pageInfo,
        disclaimer

    );

    // ================= RESET FILTERS =================

    function resetFilters() {

        clearTimeout(searchTimer);

        searchQuery = "";

        activeCategory = "all";

        sortOrder = "default";

        currentPage = 1;

        search.value = "";

        categorySelect.value = "all";

        sortSelect.value = "default";

        render();
    }

    // ================= CATEGORY FILTERS =================

    function renderCategories() {

        const values = [

            "all",

            ...new Set(records.map(categoryOf))

        ];

        if (!values.includes(activeCategory)) {

            activeCategory = "all";
        }

        categories.replaceChildren();

        categorySelect.replaceChildren();

        values.forEach(category => {

            const count = category === "all"

                ? records.length

                : records.filter(

                    scheme =>
                        categoryOf(scheme) === category

                ).length;

            const control = button(

                categoryLabel(category) +
                " (" + count + ")",

                "jc-category",

                () => {

                    activeCategory = category;

                    currentPage = 1;

                    render();

                    const active = categories.querySelector(
                        ".jc-category.active"
                    );

                    active?.focus({
                        preventScroll: true
                    });

                }

            );

            control.classList.toggle(

                "active",

                category === activeCategory

            );

            control.setAttribute(

                "aria-pressed",

                String(category === activeCategory)

            );

            categories.append(control);

            categorySelect.add(

                new Option(

                    categoryLabel(category),

                    category

                )

            );

        });

        categorySelect.value = activeCategory;
    }

    // ================= SEARCH ENGINE =================

    function getFilteredRecords() {

        const words = normalize(searchQuery)
            .split(/\s+/)
            .filter(Boolean);

        const filtered = records.filter(scheme => {

            const text = normalize([

                scheme.name,
                scheme.name_hindi,
                scheme.name_hi,
                scheme.scheme_name,
                scheme.scheme_name_hindi,
                scheme.scheme_name_hi,
                scheme.category,
                scheme.description,
                scheme.description_hindi,
                scheme.description_hi,
                scheme.benefits,
                scheme.benefits_hindi,
                scheme.eligibility,
                scheme.keywords,
                scheme.aliases,
                scheme.scheme_id,
                scheme.id

            ]);

            const matchesSearch = words.every(

                word => text.includes(word)

            );

            const matchesCategory =

                activeCategory === "all" ||

                categoryOf(scheme) === activeCategory;

            return matchesSearch && matchesCategory;

        });

        if (sortOrder === "az") {

            filtered.sort(

                (a, b) => schemeName(a)
                    .localeCompare(
                        schemeName(b),
                        language()
                    )

            );
        }

        if (sortOrder === "za") {

            filtered.sort(

                (a, b) => schemeName(b)
                    .localeCompare(
                        schemeName(a),
                        language()
                    )

            );
        }

        return filtered;
    }

    // ================= SCHEME DETAILS POPUP =================

    function openDetails(scheme) {

        const engine = window.JanSchemes;

        if (typeof engine?.openScheme === "function") {

            engine.openScheme(scheme);

            return;
        }

        alert(t(

            "Scheme details module unavailable. Check schemes.js.",

            "योजना विवरण उपलब्ध नहीं है। schemes.js जांचें।"

        ));
    }

    // ================= SCHEME VOICE =================

    function speakScheme(scheme) {

        if (window.JanSchemes?.speakScheme) {

            window.JanSchemes.speakScheme(scheme);

            return;
        }

        if (!("speechSynthesis" in window)) return;

        if ($("liveVoiceStart")?.disabled) return;

        window.JanVoiceNavigation?.stop?.();

        window.JanSahayak?.stopMicrophone?.();

        speechSynthesis.cancel();

        const text = [

            schemeName(scheme),

            field(scheme, "description"),

            field(scheme, "benefits"),

            field(scheme, "eligibility"),

            field(scheme, "documents")

        ].filter(Boolean).join(". ");

        const speech = new SpeechSynthesisUtterance(
            text
        );

        speech.lang = language() === "hi"

            ? "hi-IN"

            : "en-IN";

        speech.rate = 0.95;

        speechSynthesis.speak(speech);
    }

    // ================= CREATE PREMIUM CARD =================

    function createCard(scheme) {

        const card = make("article", "jc-item");

        card.dataset.schemeId = plain(

            scheme.scheme_id || scheme.id

        );

        card.dataset.category = categoryOf(scheme);

        const body = make("div", "jc-body");

        const tag = make(

            "span",

            "jc-tag",

            categoryLabel(categoryOf(scheme))

        );

        const name = make(

            "h3",

            "",

            schemeName(scheme)

        );

        const summary =

            field(scheme, "description") ||

            field(scheme, "benefits") ||

            t(

                "View complete scheme information.",

                "योजना की पूरी जानकारी देखें।"

            );

        const details = make(

            "p",

            "jc-description-short",

            summary.slice(0, 180) +

            (summary.length > 180 ? "…" : "")

        );

        body.append(

            tag,
            name,
            details

        );

        if ([true, 1, "1", "true"].includes(

            scheme.verification_required

        )) {

            body.append(

                make(

                    "p",

                    "jc-warning",

                    t(

                        "Official verification required.",

                        "आधिकारिक सत्यापन आवश्यक है।"

                    )

                )

            );

        }

        // ================= CARD ACTIONS =================

        const actions = make(

            "div",

            "jc-actions"

        );

        actions.append(

            button(

                t("View Details", "विवरण देखें"),

                "btn primary jc-primary",

                () => openDetails(scheme)

            ),

            button(

                t("Listen", "सुनें"),

                "btn secondary jc-secondary",

                () => speakScheme(scheme)

            )

        );

        const officialURL = [

            scheme.official_website,

            scheme.rural_website

        ].map(safeURL).find(Boolean);

        if (officialURL) {

            const portal = make(

                "a",

                "btn secondary jc-secondary",

                t("Official Portal ↗", "आधिकारिक पोर्टल ↗")

            );

            portal.href = officialURL;

            portal.target = "_blank";

            portal.rel = "noopener noreferrer";

            actions.append(portal);
        }

        body.append(actions);

        card.append(

            createPhoto(scheme),

            body

        );

        return card;
    }

    // ================= PAGINATION =================

    function changePage(page) {

        currentPage = page;

        render();

        scrollToSection(resultBar);
    }

    function renderPagination(totalPages) {

        pagination.replaceChildren();

        if (showAll || totalPages <= 1) return;

        const previous = button(

            t("Previous", "पिछला"),

            "",

            () => changePage(currentPage - 1)

        );

        previous.disabled = currentPage === 1;

        pagination.append(previous);

        for (let page = 1; page <= totalPages; page++) {

            const control = button(

                String(page),

                page === currentPage
                    ? "active" : "",

                () => changePage(page)

            );

            if (page === currentPage) {

                control.setAttribute(

                    "aria-current",

                    "page"

                );

            }

            pagination.append(control);

        }

        const next = button(

            t("Next", "अगला"),

            "",

            () => changePage(currentPage + 1)

        );

        next.disabled = currentPage >= totalPages;

        pagination.append(next);
    }

    // ================= RENDER CATALOG =================

    function render() {

        if (loading && !records.length) {

            showLoading();

            return;
        }

        renderCategories();

        const filtered = getFilteredRecords();

        const totalPages = Math.max(

            1,

            Math.ceil(filtered.length / PAGE_SIZE)

        );

        currentPage = Math.max(

            1,

            Math.min(currentPage, totalPages)

        );

        const start = showAll

            ? 0

            : (currentPage - 1) * PAGE_SIZE;

        const visible = showAll

            ? filtered

            : filtered.slice(

                start,

                start + PAGE_SIZE

            );

        resultCount.textContent = t(

            `${filtered.length} of ${records.length} schemes found`,

            `${records.length} में से ${filtered.length} योजनाएँ मिलीं`

        );

        showAllButton.textContent = showAll

            ? t("Show 12 per page", "प्रति पेज 12 दिखाएँ")

            : t("Show All Schemes", "सभी योजनाएँ दिखाएँ");

        showAllButton.hidden =

            filtered.length <= PAGE_SIZE && !showAll;

        grid.replaceChildren();

        if (!visible.length) {

            const empty = make("div", "jc-empty");

            empty.append(

                make(

                    "h3",

                    "",

                    t(

                        "No schemes found",

                        "कोई योजना नहीं मिली"

                    )

                ),

                make(

                    "p",

                    "",

                    t(

                        "Try another keyword or category.",

                        "दूसरा शब्द या श्रेणी चुनें।"

                    )

                ),

                button(

                    t("Clear Filters", "फिल्टर हटाएँ"),

                    "btn primary",

                    resetFilters

                )

            );

            grid.append(empty);

        } else {

            const fragment =
                document.createDocumentFragment();

            visible.forEach(scheme => {

                fragment.append(

                    createCard(scheme)

                );

            });

            grid.append(fragment);
        }

        renderPagination(totalPages);

        const end = start + visible.length;

        pageInfo.textContent = filtered.length

            ? t(

                `Showing ${start + 1}–${end} of ${filtered.length} schemes`,

                `${filtered.length} में से ${start + 1}–${end} योजनाएँ`

            )

            : "";
    }

    // ================= LOADING ANIMATION =================

    function showLoading() {

        grid.replaceChildren();

        pagination.replaceChildren();

        pageInfo.textContent = "";

        showAllButton.hidden = true;

        resultCount.textContent = t(

            "Loading government schemes...",

            "सरकारी योजनाएँ लोड हो रही हैं..."

        );

        for (let i = 0; i < 6; i++) {

            const card = make(

                "div",

                "jc-skeleton"

            );

            const body = make(

                "div",

                "jc-skeleton-body"

            );

            body.append(

                make("div", "jc-skeleton-line short"),

                make("div", "jc-skeleton-line"),

                make("div", "jc-skeleton-line medium")

            );

            card.append(

                make("div", "jc-skeleton-image"),

                body

            );

            grid.append(card);
        }
    }

    // ================= RECEIVE SCHEME DATA =================

    function acceptRecords(items) {

        if (!Array.isArray(items)) return false;

        const valid = items.filter(

            item => item &&

                typeof item === "object" &&

                !Array.isArray(item)

        );

        if (!valid.length) return false;

        records = valid;

        document.body.classList.add(

            "jan-catalog-active"

        );

        const fallback = $("schemes");

        if (fallback) fallback.hidden = true;

        const count = $("schemeCount");

        if (count) {

            count.textContent = records.length;
        }

        render();

        console.log(

            "JAN CATALOG READY:",

            records.length,

            "schemes"

        );

        return true;
    }

    // ================= BACKEND CONNECTION =================

    async function requestCatalog(path) {

        const controller = new AbortController();

        const timeout = setTimeout(

            () => controller.abort(),

            15000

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

            const data = await response.json();

            if (!Array.isArray(data.schemes) ||

                !data.schemes.length) {

                throw new Error(

                    "Scheme catalog unavailable"

                );

            }

            return data.schemes;

        } finally {

            clearTimeout(timeout);
        }
    }

    // ================= LOAD ALL GOVERNMENT SCHEMES =================

    async function loadCatalog(force = false) {

        if (loading) return;

        loading = true;

        if (!records.length) showLoading();

        try {

            if (!force) {

                try {

                    await window.JanSchemes?.ready;

                } catch {

                    console.warn(

                        "Shared scheme data unavailable"

                    );
                }

                const sharedRecords =

                    window.JanSchemes?.getRecords?.();

                if (acceptRecords(sharedRecords)) {

                    return;
                }

            }

            let data;

            try {

                data = await requestCatalog(

                    "/api/scheme-catalog"

                );

            } catch {

                data = await requestCatalog(

                    "/api/schemes"

                );

            }

            if (!acceptRecords(data)) {

                throw new Error(

                    "Invalid scheme records"

                );
            }

        } catch (error) {

            console.error(

                "CATALOG ERROR:",

                error

            );

            if (records.length) return;

            document.body.classList.remove(

                "jan-catalog-active"

            );

            const fallback = $("schemes");

            if (fallback) fallback.hidden = false;

            grid.replaceChildren();

            pagination.replaceChildren();

            resultCount.textContent = "";

            const errorBox = make(

                "div",

                "jc-error"

            );

            errorBox.append(

                make(

                    "h3",

                    "",

                    t(

                        "Unable to load schemes",

                        "योजनाएँ लोड नहीं हो सकीं"

                    )

                ),

                make(

                    "p",

                    "",

                    t(

                        "Check that the Flask backend is running on port 5000.",

                        "जांचें कि Flask बैकएंड पोर्ट 5000 पर चल रहा है।"

                    )

                ),

                button(

                    t("Retry", "पुनः प्रयास"),

                    "btn primary",

                    () => loadCatalog(true)

                )

            );

            grid.append(errorBox);

        } finally {

            loading = false;
        }
    }

    // ================= LANGUAGE SYSTEM =================

    function updateLanguage() {

        eyebrow.textContent = t(

            "Citizen Welfare Services",

            "नागरिक कल्याण सेवाएँ"

        );

        title.textContent = t(

            "Explore All Government Schemes",

            "सभी सरकारी योजनाएँ देखें"

        );

        description.textContent = t(

            "Discover government schemes according to your needs, category and eligibility.",

            "अपनी आवश्यकता, श्रेणी और पात्रता के अनुसार सरकारी योजनाएँ खोजें।"

        );

        search.placeholder = t(

            "Search by scheme, benefit or keyword...",

            "योजना, लाभ या शब्द से खोजें..."

        );

        search.setAttribute(

            "aria-label",

            search.placeholder

        );

        categorySelect.setAttribute(

            "aria-label",

            t("Scheme category", "योजना श्रेणी")

        );

        sortSelect.setAttribute(

            "aria-label",

            t("Sort schemes", "योजनाओं का क्रम")

        );

        resetButton.textContent = t(

            "Reset Filters",

            "फिल्टर हटाएँ"

        );

        stopVoice.textContent = t(

            "Stop Voice",

            "आवाज बंद करें"

        );

        sortSelect.replaceChildren(

            new Option(

                t("Default Order", "सामान्य क्रम"),

                "default"

            ),

            new Option(

                t("Name A–Z", "नाम A–Z"),

                "az"

            ),

            new Option(

                t("Name Z–A", "नाम Z–A"),

                "za"

            )

        );

        sortSelect.value = sortOrder;

        disclaimer.textContent = t(

            "Images are representative. This is an independent student prototype. Verify eligibility and current information on official government portals.",

            "चित्र प्रतिनिधि हैं। यह एक स्वतंत्र छात्र प्रोटोटाइप है। पात्रता और वर्तमान जानकारी आधिकारिक सरकारी पोर्टल पर जांचें।"

        );

        if (records.length) {

            render();

        } else if (loading) {

            showLoading();

        } else {

            renderCategories();
        }
    }

    // ================= SEARCH EVENTS =================

    search.addEventListener("input", () => {

        clearTimeout(searchTimer);

        searchTimer = setTimeout(() => {

            searchQuery = search.value;

            currentPage = 1;

            render();

        }, 150);

    });

    categorySelect.addEventListener("change", () => {

        activeCategory = categorySelect.value;

        currentPage = 1;

        render();

    });

    sortSelect.addEventListener("change", () => {

        sortOrder = sortSelect.value;

        currentPage = 1;

        render();

    });

    // ================= EXTERNAL SEARCH =================

    function externalSearch(query) {

        clearTimeout(searchTimer);

        searchQuery = String(query || "");

        search.value = searchQuery;

        activeCategory = "all";

        currentPage = 1;

        if (records.length) render();

        scrollToSection(root);
    }

    // ================= HERO SEARCH =================

    $("heroSearchForm")?.addEventListener(

        "submit",

        event => {

            event.preventDefault();

            externalSearch(

                $("heroSearchInput")?.value || ""

            );

        }

    );

    // ================= VIEW ALL BUTTON =================

    const viewAll = document.querySelector(

        "#popularSchemes .center-actions a"

    );

    if (viewAll) {

        viewAll.href = "#janFullCatalog";

        viewAll.addEventListener("click", event => {

            event.preventDefault();

            showAll = false;

            resetFilters();

            if (location.hash !== "#janFullCatalog") {

                history.pushState(

                    null,

                    "",

                    "#janFullCatalog"

                );

            }

            scrollToSection(root);

        });

    }

    // Fix older footer links

    document.querySelectorAll(

        ".main-footer a[href='all-schemes.html']"

    ).forEach(anchor => {

        anchor.href = "#janFullCatalog";

    });

    // ================= SHARED SCHEME EVENTS =================

    window.addEventListener(

        "jan:schemesloaded",

        event => {

            acceptRecords(

                event.detail?.schemes

            );

        }

    );

    window.addEventListener(

        "jan:languagechange",

        () => {

            window.speechSynthesis?.cancel();

            updateLanguage();

        }

    );

    window.addEventListener(

        "jan:catalogsearch",

        event => {

            externalSearch(

                event.detail?.query || ""

            );

        }

    );

    window.addEventListener("pagehide", () => {

        clearTimeout(searchTimer);

        window.speechSynthesis?.cancel();

    });

    // ================= DISHA AI INTEGRATION =================

    window.JanCatalog = {

        search: externalSearch,

        getRecords: () => records.slice(),

        reload: () => loadCatalog(true),

        open: () => scrollToSection(root),

        openScheme: openDetails

    };

    // ================= INITIALIZATION =================

    updateLanguage();

    loadCatalog();

    console.log(

        "JANSAHAYAK PREMIUM CATALOG INITIALIZED"

    );

});