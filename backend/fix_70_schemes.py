from pathlib import Path
from datetime import datetime
import argparse
import json
import re
import shutil
import urllib.request


# ================= CATALOG CSS =================

CSS = r'''
body.jan-catalog-active #schemes {
    display: none !important;
}

.jc {
    max-width: 1200px;
    margin: 0 auto;
    padding: 32px 18px;
    color: inherit;
}

.jc h2 {
    margin: 0 0 10px;
}

.jc-tools {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin: 18px 0;
}

.jc-tools input {
    flex: 2 1 230px;
}

.jc-tools select {
    flex: 1 1 140px;
}

.jc input,
.jc select,
.jc button,
.jc-link {
    font: inherit;
    padding: 10px 12px;
    border-radius: 8px;
    border: 1px solid #8193a6;
}

.jc input,
.jc select {
    color: #172b42;
    background: #fff;
    min-width: 0;
}

.jc button,
.jc-link {
    background: #157347;
    color: #fff;
    cursor: pointer;
    text-decoration: none;
    display: inline-block;
}

.jc button:focus-visible,
.jc a:focus-visible {
    outline: 3px solid #e8a233;
    outline-offset: 3px;
}

.jc-grid {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(min(100%, 270px), 1fr));
    gap: 16px;
    align-items: start;
}

.jc-item {
    border: 1px solid #8193a6;
    border-radius: 13px;
    padding: 17px;
    min-width: 0;
    overflow-wrap: anywhere;
}

.jc-item h3 {
    margin: 8px 0;
    line-height: 1.35;
}

.jc-item p {
    margin: 9px 0;
    white-space: pre-line;
    line-height: 1.55;
}

.jc-item small {
    opacity: .85;
}

.jc-item summary {
    cursor: pointer;
    font-weight: 700;
    margin: 12px 0;
}

.jc-item a {
    color: inherit;
    text-decoration: underline;
}

.jc-item .jc-link {
    color: white;
    text-decoration: none;
}

.jc-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 12px 0;
}

.jc-warn {
    border-left: 3px solid #d68c25;
    padding-left: 9px;
    font-size: .9em;
}

.jc-standalone {
    margin: 0;
    background: #10243e;
    color: #f3f6fb;
    font-family: system-ui, sans-serif;
}
'''


# ================= CATALOG JAVASCRIPT =================

JS = r'''
(() => {

    "use strict";

    const root = document.getElementById(
        "janFullCatalog"
    );

    if (!root) return;

    const API =
        "http://127.0.0.1:5000/api/scheme-catalog";

    let lang = "en";
    let records = [];
    let ready = false;

    try {
        lang =
            localStorage.getItem("janLanguage") === "hi"
                ? "hi"
                : "en";
    } catch (_) {}

    const t = (en, hi) =>
        lang === "hi" ? hi : en;


    // ================= DOM UTILITIES =================

    const make = (tag, text, cls) => {

        const el = document.createElement(tag);

        if (text !== undefined) {
            el.textContent = text;
        }

        if (cls) {
            el.className = cls;
        }

        return el;
    };


    const plain = v =>
        Array.isArray(v)
            ? v.map(plain).filter(Boolean).join("\n")
            : (
                v == null
                    ? ""
                    : typeof v === "object"
                        ? ""
                        : String(v)
            );


    const value = (s, key) =>

        (
            lang === "hi"

                ? plain(s[key + "_hindi"])
                    || plain(s[key + "_hi"])

                : ""
        )

        || plain(s[key]);


    const norm = v =>
        plain(v)
            .normalize("NFKC")
            .toLowerCase()
            .trim();


    const category = s =>
        plain(s.category).trim() || "other";


    // ================= CREATE INTERFACE =================

    const title = make("h2");

    const info = make("p");

    info.setAttribute("role", "status");

    const tools = make(
        "div",
        undefined,
        "jc-tools"
    );

    const search = make("input");

    search.type = "search";

    const cats = make("select");

    const langs = make("select");

    langs.append(

        new Option("English", "en"),

        new Option("हिंदी", "hi")
    );

    langs.value = lang;

    const stop = make("button");

    stop.type = "button";

    const retry = make("button");

    retry.type = "button";

    const grid = make(
        "div",
        undefined,
        "jc-grid"
    );

    tools.append(
        search,
        cats,
        langs,
        stop,
        retry
    );

    root.replaceChildren(
        title,
        info,
        tools,
        grid
    );

    root.classList.add("jc");

    document.body.classList.add(
        "jan-catalog-active"
    );


    // ================= VOICE CONTROLS =================

    const speakCancel = () => {

        if ("speechSynthesis" in window) {

            window.speechSynthesis.cancel();
        }
    };

    stop.addEventListener(
        "click",
        speakCancel
    );

    if (!("speechSynthesis" in window)) {

        stop.hidden = true;
    }


    // ================= LANGUAGE AND FILTERS =================

    function labels() {

        title.textContent = t(

            "All Government Schemes",

            "सभी सरकारी योजनाएँ"
        );

        search.placeholder = t(

            "Search schemes, e.g. tablet or Kisan",

            "योजना खोजें, जैसे टैबलेट या किसान"
        );

        search.setAttribute(
            "aria-label",
            search.placeholder
        );

        cats.setAttribute(

            "aria-label",

            t(
                "Filter by category",
                "श्रेणी चुनें"
            )
        );

        langs.setAttribute(

            "aria-label",

            t(
                "Directory language",
                "निर्देशिका की भाषा"
            )
        );

        stop.textContent = t(

            "Stop voice",

            "आवाज़ रोकें"
        );

        retry.textContent = t(

            "Reload schemes",

            "योजनाएँ फिर लोड करें"
        );

        const old = cats.value;

        cats.replaceChildren(

            new Option(

                t(
                    "All categories",
                    "सभी श्रेणियाँ"
                ),

                ""
            )
        );

        for (

            const c of [
                ...new Set(records.map(category))
            ].sort()
        ) {

            cats.add(
                new Option(c, c)
            );
        }

        if (
            [...cats.options].some(
                o => o.value === old
            )
        ) {

            cats.value = old;
        }
    }


    // ================= SAFE WEBSITE LINKS =================

    function safeLink(parent, url, label) {

        if (
            typeof url !== "string"
            || !url.trim()
        ) return;

        try {

            const u = new URL(url);

            if (
                !["http:", "https:"].includes(
                    u.protocol
                )
            ) return;

            const a = make(
                "a",
                label,
                "jc-link"
            );

            a.href = u.href;

            a.target = "_blank";

            a.rel = "noopener noreferrer";

            parent.append(a);

        } catch (_) {}
    }


    // ================= DISPLAY ALL SCHEMES =================

    function render() {

        labels();

        if (!ready) return;

        const words = norm(search.value)

            .split(/\s+/)

            .filter(Boolean);


        const shown = records.filter(s => {

            const hay = norm([

                s.name,
                s.name_hindi,
                s.name_hi,
                s.category,
                s.description,
                s.description_hindi,
                s.keywords,
                s.keywords_hindi,
                s.aliases,
                s.aliases_hindi
            ]);

            return (

                (
                    !cats.value

                    || category(s) === cats.value
                )

                && words.every(
                    w => hay.includes(w)
                )
            );
        });


        info.textContent = t(

            `Showing ${shown.length} of ${records.length} schemes/services`,

            `${records.length} में से ${shown.length} योजनाएँ/सेवाएँ दिखाई जा रही हैं`
        );

        grid.replaceChildren();


        // No pagination or fixed display limit.
        // Every matching record is rendered.

        for (const s of shown) {

            const card = make(

                "article",

                undefined,

                "jc-item"
            );

            const name = value(s, "name")

                || t(
                    "Unnamed scheme",
                    "योजना"
                );

            const missing = t(

                "Information not available in the database.",

                "डेटाबेस में जानकारी उपलब्ध नहीं है।"
            );

            const desc = value(
                s,
                "description"
            );

            card.append(

                make(
                    "small",
                    category(s)
                ),

                make("h3", name),

                make(
                    "p",
                    desc || missing
                )
            );


            // ================= VERIFICATION =================

            const warn = [

                true,
                1,
                "true",
                "1"

            ].includes(
                s.verification_required
            );

            const warning = t(

                "Some details require official verification.",

                "कुछ जानकारियों का आधिकारिक सत्यापन बाकी है।"
            );

            if (warn) {

                card.append(

                    make(
                        "p",
                        warning,
                        "jc-warn"
                    )
                );
            }


            // ================= COMPLETE DETAILS =================

            const detail = make("details");

            detail.append(

                make(

                    "summary",

                    t(

                        "View Complete Details",

                        "पूरी जानकारी देखें"
                    )
                )
            );

            const spoken = [
                name,
                desc
            ];

            if (warn) {

                spoken.push(warning);
            }

            for (

                const [field, en, hi] of [

                    [
                        "benefits",
                        "Benefits",
                        "लाभ"
                    ],

                    [
                        "eligibility",
                        "Eligibility",
                        "पात्रता"
                    ],

                    [
                        "documents",
                        "Documents",
                        "दस्तावेज़"
                    ],

                    [
                        "exclusions",
                        "Exclusions",
                        "अपात्रता"
                    ],

                    [
                        "application_steps",
                        "Application steps",
                        "आवेदन प्रक्रिया"
                    ],

                    [
                        "offline_application",
                        "Offline application",
                        "ऑफलाइन आवेदन"
                    ],

                    [
                        "deadline",
                        "Important dates",
                        "महत्वपूर्ण तिथियाँ"
                    ],

                    [
                        "helpline",
                        "Helpline",
                        "हेल्पलाइन"
                    ]
                ]
            ) {

                const label = t(en, hi);

                const content =

                    value(s, field) || missing;

                detail.append(

                    make("strong", label),

                    make("p", content)
                );

                spoken.push(
                    label,
                    content
                );
            }

            card.append(detail);


            // ================= CARD BUTTONS =================

            const actions = make(

                "div",

                undefined,

                "jc-actions"
            );

            safeLink(

                actions,

                s.official_website,

                t(
                    "Official website",
                    "आधिकारिक वेबसाइट"
                )
            );

            if (
                s.source_url !== s.official_website
            ) {

                safeLink(

                    actions,

                    s.source_url,

                    t(
                        "Reference",
                        "संदर्भ"
                    )
                );
            }

            if (
                s.rural_website !== s.official_website
            ) {

                safeLink(

                    actions,

                    s.rural_website,

                    t(
                        "Rural portal",
                        "ग्रामीण पोर्टल"
                    )
                );
            }


            // ================= FREE TEXT TO SPEECH =================

            if (

                "speechSynthesis" in window

                && "SpeechSynthesisUtterance" in window
            ) {

                const listen = make(

                    "button",

                    t(
                        "Listen",
                        "सुनें"
                    )
                );

                listen.type = "button";

                listen.addEventListener(
                    "click",
                    () => {

                        speakCancel();

                        for (

                            const chunk of spoken.filter(
                                Boolean
                            )
                        ) {

                            const u =
                                new SpeechSynthesisUtterance(
                                    chunk
                                );

                            u.lang =

                                lang === "hi"

                                    ? "hi-IN"

                                    : "en-IN";

                            window.speechSynthesis.speak(u);
                        }
                    }
                );

                actions.append(listen);
            }

            card.append(actions);

            grid.append(card);
        }

        if (!shown.length) {

            grid.append(

                make(

                    "p",

                    t(

                        "No matching schemes.",

                        "कोई संबंधित योजना नहीं मिली।"
                    )
                )
            );
        }
    }


    // ================= FETCH ALL DATABASE RECORDS =================

    async function load() {

        retry.disabled = true;

        ready = false;

        labels();

        grid.replaceChildren();

        info.textContent = t(

            "Loading schemes...",

            "योजनाएँ लोड हो रही हैं..."
        );

        try {

            const res = await fetch(

                API,

                {
                    cache: "no-store"
                }
            );

            if (!res.ok) {

                throw new Error(
                    `HTTP ${res.status}`
                );
            }

            const data = await res.json();

            if (

                !Array.isArray(data.schemes)

                || !data.schemes.every(

                    s => s

                        && typeof s === "object"

                        && !Array.isArray(s)
                )
            ) {

                throw new Error(
                    "Invalid catalog response"
                );
            }


            // Load every record from backend.

            records = data.schemes;

            ready = true;

            render();

        } catch (err) {

            info.textContent = t(

                "Could not load the catalog. Start python app.py and click Reload schemes. ",

                "योजनाएँ लोड नहीं हुईं। python app.py चलाएँ और फिर लोड करें। "

            ) + err.message;

        } finally {

            retry.disabled = false;
        }
    }


    // ================= EVENTS =================

    search.addEventListener(

        "input",

        render
    );

    cats.addEventListener(

        "change",

        render
    );

    langs.addEventListener(
        "change",
        () => {

            speakCancel();

            lang = langs.value;

            render();
        }
    );

    const toggle = document.getElementById(
        "languageToggle"
    );

    if (toggle) {

        toggle.addEventListener(
            "click",
            () => setTimeout(() => {

                try {

                    lang =

                        localStorage.getItem(
                            "janLanguage"
                        ) === "hi"

                            ? "hi"

                            : "en";

                } catch (_) {}

                langs.value = lang;

                speakCancel();

                render();

            }, 0)
        );
    }

    retry.addEventListener(
        "click",
        load
    );

    window.addEventListener(

        "pagehide",

        speakCancel
    );

    load();

})();
'''


# ================= ALL SCHEMES HTML =================

STANDALONE = '''<!doctype html>

<html lang="en">

<head>

    <meta charset="utf-8">

    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>
        All Schemes | UP JanSahayak
    </title>

    <link rel="stylesheet"
          href="jan-catalog.css">

    <script src="jan-catalog.js"
            defer></script>

</head>

<body class="jc-standalone">

    <main class="jc">

        <a class="jc-link"
           href="index.html#janFullCatalog">

            ← Back to JanSahayak / होम

        </a>

    </main>

    <section id="janFullCatalog"></section>

    <footer class="jc">

        Independent student project.
        Verify current rules on official portals.

        / यह स्वतंत्र छात्र प्रोजेक्ट है।

    </footer>

</body>

</html>
'''


# ================= AUTOMATIC FRONTEND FIX =================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(

        "--root",

        type=Path,

        help="Folder containing index.html"
    )

    args = parser.parse_args()

    cwd = Path.cwd()


    # ================= FIND FRONTEND =================

    if args.root:

        candidates = [
            args.root.resolve()
        ]

    else:

        bases = (

            [cwd, cwd.parent]

            if cwd.name.lower() == "backend"

            else [cwd]
        )

        candidates = [

            p.resolve()

            for b in bases

            for p in (

                b,

                b / "frontend",

                b / "public",

                b / "client",

                b / "frontend" / "public"
            )
        ]

    roots = list(

        dict.fromkeys(

            p for p in candidates

            if (p / "index.html").is_file()
        )
    )

    preferred = [

        p for p in roots

        if (p / "all-schemes.html").is_file()
    ]

    roots = preferred or roots

    if len(roots) != 1:

        raise SystemExit(

            'ERROR: Cannot uniquely locate index.html. '
            'Run from its folder, or use '
            '--root "C:\\path\\to\\frontend". '
            'No files changed.'
        )

    root = roots[0]

    index = root / "index.html"

    html = index.read_text(
        encoding="utf-8-sig"
    )


    # ================= VALIDATE OLD HTML =================

    if not re.search(

        r'<section\b[^>]*\bid=["\']schemes["\']',

        html,

        re.I
    ):

        raise SystemExit(

            "ERROR: Expected schemes section missing. "
            "No files changed."
        )


    # ================= UPDATE NAVIGATION =================

    html = re.sub(

        r'href=(["\'])(?:#schemes|all-schemes\.html)\1',

        'href="#janFullCatalog"',

        html
    )


    # ================= ADD DYNAMIC CATALOG =================

    if 'id="janFullCatalog"' not in html:

        html = re.sub(

            r'(<section\b[^>]*\bid=["\']schemes["\'][^>]*>)',

            r'<section id="janFullCatalog"></section>\n\n    \1',

            html,

            count=1,

            flags=re.I
        )


    # ================= CONNECT CSS AND JS =================

    if 'href="jan-catalog.css"' not in html:

        html, n = re.subn(

            r'</head\s*>',

            '<link rel="stylesheet" href="jan-catalog.css">\n'
            '<script src="jan-catalog.js" defer></script>\n'
            '</head>',

            html,

            count=1,

            flags=re.I
        )

        if n != 1:

            raise SystemExit(

                "ERROR: Missing head. No files changed."
            )


    # ================= FILES TO UPDATE =================

    updates = {

        "index.html": html,

        "all-schemes.html": STANDALONE,

        "jan-catalog.js": JS,

        "jan-catalog.css": CSS
    }


    # ================= CREATE BACKUP =================

    backup = root / (

        "catalog_backup_"

        + datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )
    )

    backup.mkdir()

    existed = set()

    for name in updates:

        if (root / name).exists():

            shutil.copy2(

                root / name,

                backup / name
            )

            existed.add(name)


    # ================= WRITE UPDATED FILES =================

    written = []

    try:

        for name, content in updates.items():

            path = root / name

            temp = path.with_name(

                path.name + ".catalog.tmp"
            )

            temp.write_text(

                content,

                encoding="utf-8"
            )

            temp.replace(path)

            written.append(name)

    except Exception:

        # Restore previous files if update fails.

        for name in written:

            if name in existed:

                shutil.copy2(

                    backup / name,

                    root / name
                )

            else:

                (root / name).unlink(
                    missing_ok=True
                )

        raise


    # ================= SUCCESS OUTPUT =================

    print("=" * 50)

    print("FRONTEND UPDATED:", root)

    print("BACKUP:", backup)

    print(
        "HOME AND DIRECTORY USE /api/scheme-catalog"
    )

    print(
        "NO PAGINATION OR DISPLAY LIMIT"
    )


    # ================= VERIFY BACKEND =================

    try:

        with urllib.request.urlopen(

            "http://127.0.0.1:5000/api/scheme-catalog",

            timeout=3

        ) as response:

            data = json.load(response)

        count = len(
            data["schemes"]
        )

        print(
            "BACKEND RECORDS:",
            count
        )

        if count != 70:

            print(
                "NOTE: Backend currently returns a different count."
            )

    except Exception as e:

        print(

            "BACKEND CHECK UNAVAILABLE:",

            type(e).__name__
        )

        print(

            "Start python app.py before opening the website."
        )

    print("CATALOG FIX COMPLETE")

    print("=" * 50)


# ================= RUN SCRIPT =================

if __name__ == "__main__":

    main()