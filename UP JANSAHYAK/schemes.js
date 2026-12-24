/* ==========================================
   UP JANSAHAYAK - PREMIUM SCHEME ENGINE
   AUTO SLIDER + IMAGES + SCHEME DETAILS
========================================== */

document.addEventListener("DOMContentLoaded", () => {

    "use strict";

    const API = (
        window.JAN_CONFIG?.API_BASE_URL
        || (["localhost", "127.0.0.1"].includes(window.location.hostname)
            ? "http://127.0.0.1:5000"
            : window.location.origin)
    ).replace(/\/+$/, "");

    const IMAGE_PATH = "assets/jan-premium/";

    const SLIDER_INTERVAL = 2000;

    const $ = id => document.getElementById(id);

    const language = () =>
        localStorage.getItem("janLanguage") === "hi"
            ? "hi" : "en";

    const t = (en, hi) =>
        language() === "hi" ? hi : en;

    let schemes = [];
    let currentSlide = 0;
    let timer = null;
    let generation = 0;

    let paused = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const photoCache = new Map();
    const credits = new Map();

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
            return value.map(plain).join("\n");
        }

        if (typeof value === "object") {

            return Object.entries(value)
                .map(([key, item]) =>
                    key + ": " + plain(item)
                )
                .join("\n");
        }

        return String(value);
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

    function description(scheme) {

        return field(scheme, "description") ||
               field(scheme, "benefits") ||
               t(
                   "Explore complete scheme information.",
                   "योजना की पूरी जानकारी देखें।"
               );
    }

    function safeURL(value) {

        try {

            const url = new URL(value);

            return ["http:", "https:"]
                .includes(url.protocol)
                ? url.href
                : null;

        } catch {

            return null;
        }
    }

    function button(label, className, action) {

        const element = make(
            "button",
            className,
            label
        );

        element.type = "button";

        element.addEventListener(
            "click",
            action
        );

        return element;
    }

    function link(label, address, className) {

        const url = safeURL(address);

        if (!url) return null;

        const element = make(
            "a",
            className || "btn secondary",
            label
        );

        element.href = url;
        element.target = "_blank";
        element.rel = "noopener noreferrer";

        return element;
    }

    function schemeText(scheme) {

        return [
            scheme.name,
            scheme.scheme_name,
            scheme.name_hindi,
            scheme.name_hi,
            scheme.scheme_name_hindi,
            scheme.scheme_name_hi,
            scheme.scheme_id,
            scheme.id
        ].map(plain).join(" ").toLowerCase();
    }

    // ================= CATEGORY TRANSLATION =================

    const categoryLabels = {

        farmer: ["Agriculture", "कृषि"],
        agriculture: ["Agriculture", "कृषि"],
        student: ["Education", "शिक्षा"],
        education: ["Education", "शिक्षा"],
        women: ["Women Welfare", "महिला कल्याण"],
        health: ["Healthcare", "स्वास्थ्य"],
        healthcare: ["Healthcare", "स्वास्थ्य"],
        housing: ["Housing", "आवास"],
        employment: ["Employment", "रोजगार"],
        pension: ["Pension", "पेंशन"],
        senior: ["Senior Citizens", "वरिष्ठ नागरिक"],
        senior_citizen: ["Senior Citizens", "वरिष्ठ नागरिक"],
        disability: ["Disability Welfare", "दिव्यांग कल्याण"],
        business: ["Business", "व्यवसाय"],
        banking: ["Financial Services", "वित्तीय सेवाएँ"],
        insurance: ["Insurance", "बीमा"],
        skill: ["Skill Development", "कौशल विकास"],
        social_welfare: ["Social Welfare", "समाज कल्याण"]

    };

    function categoryLabel(scheme) {

        const category = plain(scheme.category)
            .toLowerCase()
            .trim()
            .replace(/\s+/g, "_");

        const label = categoryLabels[category];

        return label
            ? t(label[0], label[1])
            : field(scheme, "category") ||
              t("Citizen Welfare", "नागरिक कल्याण");
    }

    // ================= SCHEME IMAGE MAPPING =================

    const imageRules = [

        [/scholarship|छात्रवृत्ति/i, "scholarship"],

        [/kanya|sumangala|कन्या|बालिका/i, "girl"],

        [/tablet|smartphone|digishakti|टैबलेट|स्मार्टफोन/i,
         "education"],

        [/awas|housing|आवास/i, "housing"],

        [/ayushman|health|hospital|medical|आयुष्मान|स्वास्थ्य/i,
         "health"],

        [/ujjwala|lpg|उज्ज्वला/i, "women"],

        [/kisan|farmer|agri|fasal|किसान|कृषि|फसल/i,
         "farmer"],

        [/old age|senior|वृद्ध/i, "senior"],

        [/pension|पेंशन/i, "pension"],

        [/skill|kaushal|training|कौशल/i, "skill"],

        [/mudra|business|svanidhi|loan|उद्यम|ऋण|स्वनिधि/i,
         "business"],

        [/employment|mgnrega|worker|रोजगार|मनरेगा/i,
         "employment"],

        [/women|woman|mahila|mission shakti|महिला|शक्ति/i,
         "women"],

        [/student|education|school|छात्र|शिक्षा/i,
         "education"],

        [/child|anganwadi|poshan|बाल|पोषण/i,
         "child"],

        [/disability|divyang|दिव्यांग/i, "health"]

    ];

    const categoryImages = {

        farmer: "farmer",
        agriculture: "farmer",
        student: "education",
        education: "education",
        women: "women",
        health: "health",
        healthcare: "health",
        housing: "housing",
        employment: "employment",
        pension: "pension",
        senior: "senior",
        senior_citizen: "senior",
        disability: "health",
        banking: "business",
        insurance: "business",
        business: "business",
        skill: "skill",
        child: "child"

    };

    function imageKey(scheme) {

        const text = schemeText(scheme);

        const match = imageRules.find(
            ([pattern]) => pattern.test(text)
        );

        if (match) return match[1];

        const category = plain(scheme.category)
            .toLowerCase()
            .trim()
            .replace(/\s+/g, "_");

        return categoryImages[category] || null;
    }

    function createPhoto(scheme) {

        const wrapper = make(
            "div",
            "scheme-image-wrap"
        );

        const img = make("img");

        const image = imageKey(scheme);

        const suppliedImage = safeURL(
    window.getSchemeImage?.(scheme) ||
    scheme.image_url ||
    scheme.photo_url
);
        const fallback = image
            ? IMAGE_PATH + image + ".webp"
            : null;

        img.alt = t(
            "Illustrative image for " + schemeName(scheme),
            schemeName(scheme) + " का प्रतिनिधि चित्र"
        );

        img.loading = "lazy";
        img.decoding = "async";

        let triedFallback = false;

        function showPlaceholder() {

            img.remove();

            const placeholder = make(
                "div",
                "photo-placeholder",
                "📋 " + schemeName(scheme)
            );

            placeholder.style.cssText =
                "min-height:140px;" +
                "display:grid;" +
                "place-items:center;" +
                "padding:20px;" +
                "text-align:center;" +
                "background:var(--background);" +
                "color:var(--text);";

            wrapper.prepend(placeholder);
        }

        img.addEventListener("error", () => {

            if (suppliedImage && fallback &&
                !triedFallback) {

                triedFallback = true;
                img.src = fallback;
                return;
            }

            showPlaceholder();

        });

        wrapper.append(img);

        if (suppliedImage || fallback) {

            img.src = suppliedImage || fallback;

        } else {

            showPlaceholder();
        }

        const label = make(
            "span",
            "jan-local-image-label",
            t("Illustrative image", "प्रतिनिधि चित्र")
        );

        wrapper.append(label);

        return wrapper;
    }

    // ================= PHOTO SEARCH COMPATIBILITY =================

    const photoQueries = {

        farmer: "Indian agriculture farmers",
        education: "Students classroom India",
        scholarship: "College students India",
        girl: "Girls education India",
        health: "Healthcare hospital India",
        women: "Women self help group India",
        housing: "Rural housing India",
        pension: "Elderly people India",
        senior: "Senior citizens India",
        employment: "Workers India",
        skill: "Vocational training India",
        business: "Small business India",
        child: "Child welfare India"

    };

    function photoQuery(scheme) {

        return photoQueries[imageKey(scheme)] || null;
    }

    function metadataText(value) {

        const document = new DOMParser()
            .parseFromString(
                String(value || ""),
                "text/html"
            );

        return document.body.textContent.trim();
    }

    async function getPhoto(query, vector = false) {

        if (!query) return null;

        const key = query + "|" + vector;

        if (photoCache.has(key)) {

            return photoCache.get(key);
        }

        const task = (async () => {

            const params = new URLSearchParams({

                action: "query",
                generator: "search",
                gsrsearch: query,
                gsrnamespace: "6",
                gsrlimit: "10",
                prop: "imageinfo",
                iiprop: "url|mime|extmetadata",
                iiurlwidth: "800",
                format: "json",
                origin: "*"

            });

            const controller = new AbortController();

            const timeout = setTimeout(
                () => controller.abort(),
                10000
            );

            try {

                const response = await fetch(

                    "https://commons.wikimedia.org/w/api.php?"
                    + params.toString(),

                    { signal: controller.signal }

                );

                if (!response.ok) return null;

                const data = await response.json();

                const pages = Object.values(
                    data.query?.pages || {}
                ).sort(
                    (a, b) => (a.index || 0) - (b.index || 0)
                );

                for (const page of pages) {

                    const info = page.imageinfo?.[0];

                    if (!info) continue;

                    const mime = info.mime || "";

                    if (vector) {

                        if (!/^image\/(jpeg|png|svg\+xml)$/
                            .test(mime)) continue;

                    } else {

                        if (!/^image\/(jpeg|png|webp)$/
                            .test(mime)) continue;

                        if (/logo|flag|poster|diagram|icon|map/i
                            .test(page.title)) continue;
                    }

                    const meta = info.extmetadata || {};

                    const license = metadataText(
                        meta.LicenseShortName?.value
                    );

                    if (!/^(CC BY(?:-SA)?\b|CC0\b|Public domain\b|PDM\b)/i
                        .test(license)) continue;

                    const url = safeURL(
                        info.thumburl || info.url
                    );

                    const source = safeURL(
                        info.descriptionurl
                    );

                    if (!url || !source) continue;

                    if (new URL(url).hostname !==
                        "upload.wikimedia.org") continue;

                    return {

                        url,
                        source,

                        title: page.title.replace(
                            /^File:/, ""
                        ),

                        author: metadataText(
                            meta.Artist?.value
                        ) || "See original source",

                        license,

                        licenseURL: safeURL(
                            meta.LicenseUrl?.value
                        )

                    };
                }

                return null;

            } catch (error) {

                console.warn("Photo unavailable:", query);

                return null;

            } finally {

                clearTimeout(timeout);
            }

        })();

        photoCache.set(key, task);

        return task;
    }

    // ================= IMAGE CREDITS =================

    function showCredits() {

        const modal = $("imageCreditsModal");
        const content = $("imageCreditsContent");

        if (!modal || !content) return;

        content.replaceChildren();

        content.append(

            make(
                "p",
                "",
                t(
                    "Scheme images are illustrative. External photographs retain their original source credits.",
                    "योजनाओं के चित्र प्रतिनिधि हैं। बाहरी फोटो का श्रेय मूल स्रोत को दिया गया है।"
                )
            )

        );

        credits.forEach(photo => {

            const item = make("article");

            item.append(

                make("h3", "", photo.title),

                make(
                    "p",
                    "",
                    photo.author + " | " + photo.license
                )

            );

            const source = link(
                t("Original Source", "मूल स्रोत"),
                photo.source
            );

            if (source) item.append(source);

            const license = link(
                "License",
                photo.licenseURL
            );

            if (license) item.append(license);

            content.append(item);

        });

        if (!modal.open) modal.showModal();
    }

    // ================= UP EMBLEM =================

    async function loadEmblem() {

        const image = $("upEmblem");

        if (!image) return;

        if (image.getAttribute("src")) {

            if (image.complete && image.naturalWidth) {

                image.hidden = false;
            }

            return;
        }

        const photo = await getPhoto(
            "intitle:Uttar Pradesh emblem -police",
            true
        );

        if (!photo ||
            !/uttar pradesh/i.test(photo.title)) return;

        image.addEventListener("load", () => {

            image.hidden = false;

            credits.set(photo.source, photo);

        }, { once: true });

        image.addEventListener("error", () => {

            image.hidden = true;

        }, { once: true });

        image.src = photo.url;

        image.title = photo.title + " | " + photo.license;
    }

    // ================= APPLY FOR SCHEME =================

    function applyForScheme(scheme) {

        const id = plain(
            scheme.scheme_id || scheme.id
        );

        const selected = {

            scheme_id: id,
            scheme_name: schemeName(scheme)

        };

        sessionStorage.setItem(

            "janSelectedScheme",

            JSON.stringify(selected)

        );

        $("schemeModal")?.close();

        window.dispatchEvent(

            new CustomEvent("jan:schemeapply", {

                detail: selected

            })

        );

        const section = $("applicationAssistant");

        if (section) {

            section.scrollIntoView({

                behavior: "smooth",
                block: "start"

            });

            window.location.hash =
                "applicationAssistant";
        }
    }

    // ================= SCHEME DETAILS =================

    function openScheme(scheme) {

        if (!scheme) return;

        const modal = $("schemeModal");
        const content = $("schemeModalContent");

        if (!modal || !content) return;

        content.replaceChildren();

        content.append(

            createPhoto(scheme),

            make("span", "tag", categoryLabel(scheme)),

            make("h2", "", schemeName(scheme)),

            make("p", "", description(scheme))

        );

        const sections = [

            ["benefits", "Benefits", "लाभ"],

            ["eligibility", "Eligibility", "पात्रता"],

            ["documents", "Required Documents",
             "आवश्यक दस्तावेज़"],

            ["exclusions", "Exclusions", "अपात्रता"],

            ["application_steps", "How to Apply",
             "आवेदन प्रक्रिया"],

            ["offline_application", "Offline Application",
             "ऑफलाइन आवेदन"],

            ["deadline", "Deadline", "अंतिम तिथि"],

            ["helpline", "Helpline", "हेल्पलाइन"]

        ];

        sections.forEach(([key, en, hi]) => {

            const value = field(scheme, key);

            if (!value) return;

            content.append(

                make("h3", "", t(en, hi)),

                make("p", "", value)

            );

        });

        if ([true, 1, "1", "true"].includes(
            scheme.verification_required
        )) {

            content.append(

                make(
                    "p",
                    "note",
                    t(
                        "Some information requires official verification.",
                        "कुछ जानकारी का आधिकारिक सत्यापन आवश्यक है।"
                    )
                )

            );
        }

        const actions = make(
            "div",
            "scheme-actions"
        );

        actions.append(

            button(

                t(
                    "Prepare Demo Application",
                    "डेमो आवेदन तैयार करें"
                ),

                "btn primary",

                () => applyForScheme(scheme)

            ),

            button(

                t("Listen", "सुनें"),

                "btn secondary",

                () => speakScheme(scheme)

            ),

            button(

                t("Stop Voice", "आवाज बंद करें"),

                "btn secondary",

                () => window.speechSynthesis?.cancel()

            )

        );

        const links = [

            [
                t("Official Website", "आधिकारिक वेबसाइट"),
                scheme.official_website
            ],

            [
                t("Official Source", "आधिकारिक स्रोत"),
                scheme.source_url
            ],

            [
                t("Rural Portal", "ग्रामीण पोर्टल"),
                scheme.rural_website
            ]

        ];

        const used = new Set();

        links.forEach(([label, url]) => {

            const valid = safeURL(url);

            if (!valid || used.has(valid)) return;

            used.add(valid);

            const anchor = link(label, valid);

            if (anchor) actions.append(anchor);

        });

        content.append(actions);

        content.append(

            make(

                "p",

                "note",

                t(
                    "Independent student prototype. Demo applications are not submitted to the government. Verify scheme rules on official portals.",
                    "स्वतंत्र छात्र प्रोटोटाइप। डेमो आवेदन सरकार को नहीं भेजे जाते। आधिकारिक पोर्टल पर नियम जांचें।"
                )

            )

        );

        if (!modal.open) {

            modal.showModal();
        }

        modal.scrollTop = 0;
    }

    // ================= SCHEME VOICE READER =================

    function speakScheme(scheme) {

        if (!("speechSynthesis" in window)) {

            alert(
                t(
                    "Voice playback is unavailable.",
                    "आवाज की सुविधा उपलब्ध नहीं है।"
                )
            );

            return;
        }

        if ($("liveVoiceStart")?.disabled) {

            alert(
                t(
                    "Stop Live AI before listening.",
                    "पहले लाइव AI बंद करें।"
                )
            );

            return;
        }

        window.JanVoiceNavigation?.stop?.();

        window.JanSahayak?.stopMicrophone?.();

        speechSynthesis.cancel();

        const text = [

            schemeName(scheme),

            description(scheme),

            field(scheme, "benefits"),

            field(scheme, "eligibility"),

            field(scheme, "documents"),

            field(scheme, "application_steps")

        ].filter(Boolean).join(". ");

        const chunks = text.match(
            /[^.!?।\n]+[.!?।\n]*/g
        ) || [text];

        chunks.forEach(chunk => {

            const speech =
                new SpeechSynthesisUtterance(chunk);

            speech.lang = language() === "hi"
                ? "hi-IN"
                : "en-IN";

            speech.rate = 0.95;

            speechSynthesis.speak(speech);

        });

    }

    // ================= PREMIUM SCHEME CARD =================

    function createCard(scheme) {

        const card = make(
            "article",
            "scheme-card"
        );

        card.dataset.category = plain(
            scheme.category
        ).toLowerCase();

        card.dataset.schemeId = plain(
            scheme.scheme_id || scheme.id
        );

        card.append(createPhoto(scheme));

        const body = make(
            "div",
            "scheme-card-content"
        );

        const details = description(scheme);

        body.append(

            make(
                "span",
                "tag",
                categoryLabel(scheme)
            ),

            make(
                "h3",
                "",
                schemeName(scheme)
            ),

            make(
                "p",
                "",
                details.slice(0, 180) +
                (details.length > 180 ? "…" : "")
            )

        );

        const actions = make(
            "div",
            "scheme-actions"
        );

        actions.append(

            button(

                t("View Details", "विवरण देखें"),

                "btn primary",

                () => openScheme(scheme)

            ),

            button(

                t("Listen", "सुनें"),

                "btn secondary",

                () => speakScheme(scheme)

            )

        );

        body.append(actions);

        card.append(body);

        return card;
    }

    // ================= SELECT FEATURED SCHEMES =================

    function selectSchemes(patterns, limit) {

        const selected = [];

        for (const pattern of patterns) {

            const match = schemes.find(scheme =>

                !selected.includes(scheme) &&

                pattern.test(schemeText(scheme))

            );

            if (match) selected.push(match);

            if (selected.length >= limit) break;
        }

        for (const scheme of schemes) {

            if (selected.length >= limit) break;

            if (!selected.includes(scheme)) {

                selected.push(scheme);
            }
        }

        return selected;
    }

    function featuredSchemes() {

        return selectSchemes([

            /scholarship|छात्रवृत्ति/i,

            /tablet|smartphone|digishakti|टैबलेट/i,

            /pm kisan|kisan samman|किसान सम्मान/i,

            /awas|आवास/i,

            /ayushman|आयुष्मान/i,

            /ujjwala|उज्ज्वला/i,

            /kanya|sumangala|कन्या/i

        ], 7);
    }

    function popularSchemes() {

        return selectSchemes([

            /pm kisan|kisan samman|किसान सम्मान/i,

            /awas|आवास/i,

            /ayushman|आयुष्मान/i,

            /ujjwala|उज्ज्वला/i,

            /scholarship|छात्रवृत्ति/i

        ], 5);
    }

    // ================= AUTOMATIC SLIDER =================

    function showSlide(index) {

        const slides = Array.from(

            document.querySelectorAll(

                "#sliderTrack .featured-slide"

            )

        );

        if (!slides.length) return;

        currentSlide =

            ((index % slides.length) + slides.length)
            % slides.length;

        slides.forEach((slide, i) => {

            const active = i === currentSlide;

            slide.classList.toggle(
                "active",
                active
            );

            slide.setAttribute(
                "aria-hidden",
                String(!active)
            );

            slide.inert = !active;

        });

        $("sliderDots")
            ?.querySelectorAll("button")
            .forEach((dot, i) => {

                const active = i === currentSlide;

                dot.classList.toggle(
                    "active",
                    active
                );

                dot.setAttribute(
                    "aria-current",
                    String(active)
                );

            });
    }

    function stopSlider() {

        clearInterval(timer);

        timer = null;
    }

    function startSlider() {

        stopSlider();

        const slider = $("featuredSlider");

        if (!slider || paused || document.hidden) return;

        if (slider.contains(document.activeElement)) return;

        if (
            window.matchMedia("(hover: hover)").matches &&
            slider.matches(":hover")
        ) return;

        if ($("sliderTrack")
            ?.querySelectorAll(".featured-slide")
            .length < 2) return;

        timer = setInterval(() => {

            if (!$("schemeModal")?.open) {

                showSlide(currentSlide + 1);
            }

        }, SLIDER_INTERVAL);

    }

    function renderSlider(records) {

        const track = $("sliderTrack");
        const dots = $("sliderDots");

        if (!track || !dots) return;

        stopSlider();

        track.replaceChildren();
        dots.replaceChildren();

        records.forEach((scheme, index) => {

            const slide = make(
                "article",
                "featured-slide"
            );

            const content = make(
                "div",
                "slide-content"
            );

            content.append(

                make(

                    "span",

                    "tag",

                    t("Featured Scheme", "प्रमुख योजना")

                ),

                make(

                    "h3",

                    "",

                    schemeName(scheme)

                ),

                make(

                    "p",

                    "",

                    description(scheme).slice(0, 240)

                ),

                button(

                    t("Explore Scheme", "योजना देखें"),

                    "btn primary",

                    () => openScheme(scheme)

                )

            );

            const photo = createPhoto(scheme);

            photo.classList.add("slide-image");

            photo.querySelector("img")
                ?.setAttribute("loading", "eager");

            slide.append(content, photo);

            track.append(slide);

            const dot = button(

                "",

                "slider-dot",

                () => {

                    showSlide(index);
                    startSlider();

                }

            );

            dot.setAttribute(

                "aria-label",

                t("Show scheme ", "योजना दिखाएं ")
                + (index + 1)

            );

            dots.append(dot);

        });

        showSlide(currentSlide);

        startSlider();
    }

    // ================= SLIDER CONTROLS =================

    $("sliderPrev")?.addEventListener("click", () => {

        showSlide(currentSlide - 1);

        startSlider();

    });

    $("sliderNext")?.addEventListener("click", () => {

        showSlide(currentSlide + 1);

        startSlider();

    });

    function updatePauseButton() {

        const control = $("sliderPause");

        if (!control) return;

        control.textContent = paused ? "▶" : "⏸";

        control.setAttribute(

            "aria-label",

            paused

                ? t("Play slideshow", "स्लाइड चलाएं")

                : t("Pause slideshow", "स्लाइड रोकें")

        );
    }

    $("sliderPause")?.addEventListener("click", () => {

        paused = !paused;

        updatePauseButton();

        startSlider();

    });

    const slider = $("featuredSlider");

    slider?.addEventListener(
        "mouseenter",
        stopSlider
    );

    slider?.addEventListener(
        "mouseleave",
        startSlider
    );

    slider?.addEventListener(
        "focusin",
        stopSlider
    );

    slider?.addEventListener("focusout", () => {

        setTimeout(startSlider, 0);

    });

    // ================= MOBILE SWIPE SUPPORT =================

    let touchStart = 0;

    slider?.addEventListener(

        "touchstart",

        event => {

            touchStart = event.changedTouches[0].clientX;

            stopSlider();
        },

        { passive: true }

    );

    slider?.addEventListener(

        "touchend",

        event => {

            const distance =

                touchStart -

                event.changedTouches[0].clientX;

            if (Math.abs(distance) >= 50) {

                showSlide(

                    currentSlide +

                    (distance > 0 ? 1 : -1)

                );
            }

            startSlider();

        },

        { passive: true }

    );

    slider?.addEventListener(
        "touchcancel",
        startSlider
    );

    document.addEventListener(

        "visibilitychange",

        () => {

            if (document.hidden) {

                stopSlider();

            } else {

                startSlider();
            }
        }

    );

    $("schemeModal")?.addEventListener(
        "close",
        startSlider
    );

    $("schemeModalClose")?.addEventListener(
        "click",
        () => $("schemeModal")?.close()
    );

    // ================= RENDER SCHEME GRIDS =================

    function renderPopular(records) {

        const grid = $("popularSchemeGrid");

        if (!grid) return;

        grid.replaceChildren();

        records.forEach(scheme => {

            grid.append(createCard(scheme));

        });

    }

    function renderFallbackGrid() {

        const grid = $("schemeGrid");

        if (!grid) return;

        grid.replaceChildren();

        schemes.forEach(scheme => {

            grid.append(createCard(scheme));

        });

    }

    function renderAll() {

        if (!schemes.length) return;

        renderSlider(featuredSchemes());

        renderPopular(popularSchemes());

        renderFallbackGrid();

        updatePauseButton();

    }

    // ================= BACKEND CONNECTION =================

    async function requestSchemes(path) {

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

            if (!Array.isArray(data.schemes)) {

                throw new Error(
                    "Invalid scheme response"
                );
            }

            const records = data.schemes.filter(

                item =>

                    item &&

                    typeof item === "object" &&

                    !Array.isArray(item)

            );

            if (!records.length) {

                throw new Error(
                    "No scheme data available"
                );
            }

            return records;

        } finally {

            clearTimeout(timeout);
        }

    }

    // ================= LOAD ALL SCHEMES =================

    async function loadSchemes() {

        const requestGeneration = ++generation;

        try {

            let records;

            try {

                records = await requestSchemes(
                    "/api/scheme-catalog"
                );

            } catch {

                records = await requestSchemes(
                    "/api/schemes"
                );

            }

            if (requestGeneration !== generation) return;

            schemes = records;

            if ($("schemeCount")) {

                $("schemeCount").textContent =
                    schemes.length;
            }

            renderAll();

            window.dispatchEvent(

                new CustomEvent("jan:schemesloaded", {

                    detail: {

                        count: schemes.length,

                        schemes

                    }

                })

            );

            console.log(

                "JANSAHAYAK SCHEMES LOADED:",

                schemes.length

            );

        } catch (error) {

            if (requestGeneration !== generation) return;

            console.error(

                "SCHEME LOADING ERROR:",

                error

            );

            stopSlider();

            if (schemes.length) {

                renderAll();

                return;
            }

            const track = $("sliderTrack");

            if (track) {

                track.replaceChildren();

                const box = make("div");

                box.style.cssText =

                    "padding:60px 35px;" +

                    "text-align:center;";

                box.append(

                    make(

                        "p",

                        "",

                        t(
                            "Unable to load schemes. Start the backend and retry.",
                            "योजनाएँ लोड नहीं हुईं। बैकएंड शुरू करके पुनः प्रयास करें।"
                        )

                    ),

                    button(

                        t("Retry", "पुनः प्रयास"),

                        "btn primary",

                        loadSchemes

                    )

                );

                track.append(box);

            }

            const grid = $("popularSchemeGrid");

            if (grid) {

                grid.replaceChildren(

                    make(

                        "p",

                        "",

                        t(

                            "Scheme information unavailable.",

                            "योजना जानकारी उपलब्ध नहीं है।"

                        )

                    )

                );

            }

        }

    }

    // ================= SHARED PUBLIC INTERFACE =================

    window.JanSchemes = {

        getRecords: () => schemes.slice(),

        createCard,

        createPhoto,

        openScheme,

        applyForScheme,

        speakScheme,

        schemeName,

        field,

        photoQuery,

        getPhoto,

        showCredits,

        reload: loadSchemes

    };

    // ================= LANGUAGE INTEGRATION =================

    window.addEventListener(

        "jan:languagechange",

        () => {

            window.speechSynthesis?.cancel();

            renderAll();

        }

    );

    window.addEventListener("pagehide", () => {

        stopSlider();

        window.speechSynthesis?.cancel();

    });

    window.addEventListener(
        "pageshow",
        startSlider
    );

    // ================= IMAGE CREDIT BUTTON =================

    const footer = document.querySelector(
        ".footer-bottom"
    );

    if (footer && !$("photoCreditsButton")) {

        const creditButton = button(

            t("Photograph Credits", "फोटोग्राफ श्रेय"),

            "btn secondary",

            showCredits

        );

        creditButton.id = "photoCreditsButton";

        creditButton.style.margin = "10px";

        footer.append(creditButton);

    }

    // ================= INITIALIZATION =================

    updatePauseButton();

    window.JanSchemes.ready = loadSchemes();

    loadEmblem();

    console.log(

        "JANSAHAYAK PREMIUM SCHEME ENGINE READY"

    );

});