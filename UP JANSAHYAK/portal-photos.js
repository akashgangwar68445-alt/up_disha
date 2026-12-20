/* ==========================================
   UP JANSAHAYAK - REAL PHOTO ENGINE
   No API key or billing required
   ========================================== */

(() => {

    "use strict";

    const COMMONS =
        "https://commons.wikimedia.org/w/api.php";

    const cache = new Map();

    const heroPhotos = {

        modiPortrait:
            "Narendra Modi official portrait",

        yogiPortrait:
            "Yogi Adityanath portrait",

        upEmblem:
            "Seal of Uttar Pradesh",

        rumiDarwaza:
            "Rumi Darwaza Lucknow",

        ayodhyaTemple:
            "Ram Mandir Ayodhya temple"

    };

    const schemePhotos = [

        [/kisan|farmer|किसान|कृषि/i,
            "Indian farmer agricultural field"],

        [/scholarship|student|छात्र|education/i,
            "Indian school students classroom"],

        [/awas|housing|आवास/i,
            "Pradhan Mantri Awas Yojana rural house"],

        [/ujjwala|उज्ज्वला|lpg/i,
            "Pradhan Mantri Ujjwala Yojana LPG"],

        [/ayushman|health|hospital|आयुष्मान/i,
            "Indian rural hospital doctor patient"],

        [/pension|वृद्ध|senior/i,
            "Elderly Indian rural man"],

        [/women|shakti|महिला|शक्ति/i,
            "Indian rural women self help group"],

        [/skill|employment|रोजगार|कौशल/i,
            "India vocational training workers"],

        [/disability|divyang|दिव्यांग/i,
            "India wheelchair accessibility"],

        [/ration|food|राशन|खाद्य/i,
            "India public distribution ration shop"],

        [/solar|सौर/i,
            "Solar panels rural India"],

        [/water|जल/i,
            "Drinking water rural India"],

        [/mudra|loan|bank|ऋण/i,
            "Small business India market"]

    ];

    function cleanText(value) {

        const doc = new DOMParser().parseFromString(
            String(value || ""),
            "text/html"
        );

        return doc.body.textContent.trim();

    }

    async function searchPhoto(query, vector = false) {

        const key = query + ":" + vector;

        if (cache.has(key)) {
            return cache.get(key);
        }

        const task = (async () => {

            const params = new URLSearchParams({

                action: "query",
                generator: "search",
                gsrsearch: query,
                gsrnamespace: "6",
                gsrlimit: "12",
                prop: "imageinfo",
                iiprop: "url|mime|extmetadata",
                iiurlwidth: "1000",
                format: "json",
                origin: "*"

            });

            try {

                const response = await fetch(
                    COMMONS + "?" + params,
                    {
                        signal: AbortSignal.timeout(12000)
                    }
                );

                if (!response.ok) return null;

                const data = await response.json();

                const pages = Object.values(
                    data.query?.pages || {}
                ).sort(
                    (a, b) =>
                        (a.index || 0) - (b.index || 0)
                );

                for (const page of pages) {

                    const info = page.imageinfo?.[0];

                    if (!info) continue;

                    const mime = info.mime || "";

                    const validImage =
                        /image\/(jpeg|png|webp)/i.test(mime);

                    if (
                        !validImage &&
                        !(vector && mime === "image/svg+xml")
                    ) continue;

                    const metadata = info.extmetadata || {};

                    const license =
                        metadata.LicenseShortName?.value || "";

                    if (
                        !/CC BY|CC0|Public domain/i.test(license)
                    ) continue;

                    const url = info.thumburl || info.url;

                    if (!url) continue;

                    if (
                        new URL(url).hostname !==
                        "upload.wikimedia.org"
                    ) continue;

                    return {

                        url,

                        title: page.title,

                        author: cleanText(
                            metadata.Artist?.value
                        ),

                        license,

                        licenseUrl:
                            metadata.LicenseUrl?.value || "",

                        source: info.descriptionurl

                    };

                }

            } catch (error) {

                console.warn(
                    "Photo unavailable:",
                    query
                );

            }

            return null;

        })();

        cache.set(key, task);

        const result = await task;

        if (!result) cache.delete(key);

        return result;

    }

    function getQuery(name) {

        const text = String(name || "");

        for (const [pattern, query] of schemePhotos) {

            if (pattern.test(text)) {
                return query;
            }

        }

        return "Rural community development India";

    }

    async function loadImage(img, query, vector = false) {

        if (!img) return false;

        const photo = await searchPhoto(query, vector);

        if (!photo) return false;

        return new Promise(resolve => {

            const test = new Image();

            test.onload = () => {

                img.src = photo.url;

                img.hidden = false;

                img.dataset.photoSource =
                    photo.source || "";

                img.dataset.photoLicense =
                    photo.license;

                img.title =
                    photo.author + " | " + photo.license;

                resolve(photo);

            };

            test.onerror = () => resolve(false);

            test.src = photo.url;

        });

    }

    async function loadHeroPhotos() {

        await Promise.all(

            Object.entries(heroPhotos).map(
                async ([id, query]) => {

                    const img = document.getElementById(id);

                    if (!img) return;

                    // Preserve existing working local images.

                    if (
                        img.complete &&
                        img.naturalWidth > 0
                    ) return;

                    await loadImage(
                        img,
                        query,
                        id === "upEmblem"
                    );

                }
            )

        );

    }

    function createCredit(photo) {

        const link = document.createElement("a");

        link.className = "portal-photo-credit";

        link.href = photo.source ||
            "https://commons.wikimedia.org/";

        link.target = "_blank";

        link.rel = "noopener noreferrer";

        link.textContent =
            "Photo: " +
            (photo.author || "Wikimedia Commons") +
            " · " +
            photo.license;

        return link;

    }

    const observer = new IntersectionObserver(entries => {

        entries.forEach(async entry => {

            if (!entry.isIntersecting) return;

            const wrapper = entry.target;

            observer.unobserve(wrapper);

            const card = wrapper.closest(
                ".scheme-card, .jc-item"
            );

            const title =
                card?.querySelector("h3")?.textContent || "";

            if (!title) return;

            let img = wrapper.querySelector("img");

            if (
                img &&
                img.complete &&
                img.naturalWidth > 0
            ) return;

            if (!img) {

                img = document.createElement("img");

                img.alt = title;

                img.loading = "lazy";

                wrapper.appendChild(img);

            }

            const photo = await loadImage(
                img,
                getQuery(title)
            );

            if (!photo) {

                if (!img.naturalWidth) {
                    img.remove();
                }

                return;

            }

            wrapper.querySelector(
                ".photo-placeholder"
            )?.remove();

            if (!wrapper.querySelector(
                ".portal-photo-credit"
            )) {

                wrapper.appendChild(
                    createCredit(photo)
                );

            }

        });

    }, {

        rootMargin: "200px"

    });

    function scanCards() {

        document.querySelectorAll(
            ".scheme-card .scheme-image-wrap, " +
            ".jc-item .scheme-image-wrap"
        ).forEach(wrapper => {

            if (wrapper.dataset.portalPhotoReady) return;

            wrapper.dataset.portalPhotoReady = "true";

            observer.observe(wrapper);

        });

    }

    function initialize() {

        loadHeroPhotos();

        scanCards();

        const mutation = new MutationObserver(
            scanCards
        );

        mutation.observe(document.body, {

            childList: true,

            subtree: true

        });

        window.addEventListener(
            "jan:schemesloaded",
            scanCards
        );

        window.JanPortalPhotos = {

            search: searchPhoto,

            getQuery,

            loadImage,

            refresh: scanCards

        };

        console.log(
            "JANSAHAYAK REAL PHOTO ENGINE READY"
        );

    }

    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initialize
        );

    } else {

        initialize();

    }

})();