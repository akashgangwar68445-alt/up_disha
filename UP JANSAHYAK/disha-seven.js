// ==========================================
// DISHA AI - SMART SCHEME ACTIONS
// ==========================================

(function () {

    function initialize() {

        const disha = window.DishaCommands;

        if (!disha?.run || disha.smartSchemes) return;

        disha.smartSchemes = true;

        const oldRun = disha.run.bind(disha);

        let selectedScheme = null;

        const $ = id => document.getElementById(id);

        function normalize(value) {

            return String(value || "")
                .normalize("NFKC")
                .toLowerCase()
                .replace(/[^\p{L}\p{M}\p{N}\s]/gu, " ")
                .replace(/प्रधानमंत्री|प्रधान मंत्री|पीएम|pradhan mantri/g, "pm")
                .replace(/किसान|kisaan/g, "kisan")
                .replace(/आयुष्मान/g, "ayushman")
                .replace(/भारत/g, "bharat")
                .replace(/उज्ज्वला/g, "ujjwala")
                .replace(/आवास/g, "awas")
                .replace(/योजना|yojna/g, "yojana")
                .replace(/\s+/g, " ")
                .trim();
        }

        // Get every scheme from existing catalog

        function getSchemes() {

            const records =
                window.JanCatalog?.getRecords?.();

            if (Array.isArray(records) && records.length) {
                return records;
            }

            const fallback =
                window.JanSchemes?.getRecords?.();

            return Array.isArray(fallback)
                ? fallback : [];
        }

        function getName(scheme) {

            return window.JanSchemes?.schemeName?.(scheme)
                || scheme.name
                || scheme.scheme_name
                || "Government Scheme";
        }

        function getNames(scheme) {

            const aliases = Array.isArray(scheme.aliases)
                ? scheme.aliases
                : String(scheme.aliases || "").split(/[,|;]/);

            return [
                getName(scheme),
                scheme.name,
                scheme.scheme_name,
                scheme.name_hi,
                scheme.name_hindi,
                scheme.scheme_name_hi,
                scheme.scheme_name_hindi,
                ...aliases
            ].filter(Boolean).map(normalize);
        }

        // Match scheme dynamically

        function findSchemes(query) {

            const clean = value => normalize(value)
                .replace(/\b(yojana|scheme)\b/g, "")
                .replace(/\s+/g, " ")
                .trim();

            const q = clean(query);

            if (q.length < 3) return [];

            const records = getSchemes();

            const exact = records.filter(scheme =>
                getNames(scheme).some(name =>
                    clean(name) === q
                )
            );

            if (exact.length) return exact;

            return records.filter(scheme =>
                getNames(scheme).some(name =>
                    (" " + clean(name) + " ")
                        .includes(" " + q + " ")
                )
            );
        }

        // Validate official government URLs

        function officialURL(scheme) {

            const urls = [
                scheme.official_website,
                scheme.website,
                scheme.portal_url,
                scheme.rural_website,
                scheme.source_url
            ];

            for (const value of urls) {

                try {

                    const url = new URL(value);

                    if (
                        url.protocol === "https:" &&
                        /\.(gov|nic)\.in$/i.test(url.hostname) &&
                        !url.username &&
                        !url.password &&
                        !url.port
                    ) {
                        return url.href;
                    }

                } catch (error) {}
            }

            return null;
        }

        // Smart action popup

        function popup(title, message, url, choices = []) {

            $("dishaSmartPopup")?.remove();

            const dialog = document.createElement("dialog");

            dialog.id = "dishaSmartPopup";

            dialog.style.cssText = `
                width:min(90%,500px);
                max-height:80vh;
                overflow:auto;
                padding:28px;
                border:1px solid #8885;
                border-radius:20px;
                background:var(--card,#fff);
                color:var(--text,#102c4c);
                box-shadow:0 15px 50px #0005;
                z-index:999999;
            `;

            const heading = document.createElement("h2");
            heading.textContent = title;

            const paragraph = document.createElement("p");

            paragraph.textContent = message;
            paragraph.style.whiteSpace = "pre-wrap";

            dialog.append(heading, paragraph);

            if (url) {

                const link = document.createElement("a");

                link.href = url;
                link.target = "_blank";
                link.rel = "noopener noreferrer";
                link.textContent = "Open Official Portal";

                link.style.cssText = `
                    display:block;
                    padding:14px;
                    margin:15px 0;
                    background:#167b65;
                    color:white;
                    border-radius:10px;
                    text-align:center;
                    text-decoration:none;
                `;

                dialog.appendChild(link);
            }

            for (const choice of choices) {

                const button = document.createElement("button");

                button.textContent = choice.label;

                button.style.cssText = `
                    display:block;
                    width:100%;
                    padding:12px;
                    margin:8px 0;
                    cursor:pointer;
                `;

                button.onclick = () => {

                    dialog.close();

                    choice.action();
                };

                dialog.appendChild(button);
            }

            const close = document.createElement("button");

            close.textContent = "Close";
            close.style.cssText = "padding:10px 20px;cursor:pointer";

            close.onclick = () => dialog.close();

            dialog.appendChild(close);

            dialog.addEventListener("close", () => dialog.remove());

            document.body.appendChild(dialog);

            dialog.showModal();
        }

        // Read scheme information

        function getDetails(scheme, field) {

            const lang =
                localStorage.getItem("janNavigationLanguage")
                || localStorage.getItem("janLanguage")
                || "en";

            const suffix = {
                en: "english",
                hi: "hindi",
                bho: "bhojpuri",
                pa: "punjabi",
                braj: "braj",
                awa: "awadhi",
                hinglish: "hinglish"
            };

            const value =
                scheme[field + "_" + lang]
                || scheme[field + "_" + suffix[lang]]
                || scheme[field];

            if (Array.isArray(value)) {
                return value.map(item =>
                    typeof item === "string"
                        ? "• " + item
                        : JSON.stringify(item)
                ).join("\n");
            }

            if (typeof value === "string") {
                return value;
            }

            return null;
        }

        // Execute scheme action

        function perform(scheme, action) {

            selectedScheme = scheme;

            const name = getName(scheme);

            window.speechSynthesis?.cancel();

            console.log("DISHA SCHEME:", name, action);

            if (action === "portal") {

                const url = officialURL(scheme);

                popup(
                    name,
                    url
                        ? "Visit the official government website."
                        : "Official portal is not available in the scheme data.",
                    url
                );

                return true;
            }

            if (action === "apply") {

                if (window.JanSchemes?.applyForScheme) {

                    window.JanSchemes.applyForScheme(scheme);

                    return true;
                }

                return oldRun("open application");
            }

            if (action !== "scheme") {

                const details = getDetails(scheme, action);

                popup(
                    name + " - " + action.replace(/_/g, " "),
                    details || "Information is not available in the scheme data.",
                    null
                );

                return true;
            }

            // Use existing scheme details modal

            if (window.JanSchemes?.openScheme) {

                window.JanSchemes.openScheme(scheme);

                return true;
            }

            popup(
                name,
                getDetails(scheme, "description")
                    || getDetails(scheme, "benefits")
                    || "Select the official portal for more information.",
                officialURL(scheme)
            );

            return true;
        }

        // Understand commands and follow-up questions

        function run(raw, fromNav = false) {

            window.speechSynthesis?.cancel();

            const text = normalize(raw);

            if (!text) return false;

            let action = "scheme";

            if (/portal|website|पोर्टल|वेबसाइट|ਪੋਰਟਲ/.test(text)) {
                action = "portal";
            }

            else if (/documents?|दस्तावेज|कागज|ਕਾਗਜ਼/.test(text)) {
                action = "documents";
            }

            else if (/benefits?|लाभ|फायदे|ਲਾਭ/.test(text)) {
                action = "benefits";
            }

            else if (/eligibility|पात्रता|ਯੋਗਤਾ/.test(text)) {
                action = "eligibility";
            }

            else if (/how to apply|आवेदन प्रक्रिया/.test(text)) {
                action = "application_steps";
            }

            else if (/apply for|prepare application/.test(text)) {
                action = "apply";
            }

            else if (/deadline|last date|अंतिम तिथि/.test(text)) {
                action = "deadline";
            }

            else if (/helpline|हेल्पलाइन/.test(text)) {
                action = "helpline";
            }

            // Remove command words to identify scheme

            const query = text
                .replace(
                    /\b(hey|disha|diksha|open|show|tell|me|please|go|to|the|of|this|that|it|its|with|official|portal|website|link|documents?|benefits?|eligibility|how|apply|for|prepare|application|deadline|last|date|helpline|details)\b/g,
                    " "
                )
                .replace(
                    /दिशा|खोलो|खोलिए|दिखाओ|बताओ|इसका|इसकी|इसके|पोर्टल|वेबसाइट|दस्तावेज|कागज|लाभ|फायदे|पात्रता|आवेदन प्रक्रिया|अंतिम तिथि|हेल्पलाइन/g,
                    " "
                )
                .replace(/\s+/g, " ")
                .trim();

            // Remember previous scheme for follow-ups

            const followUp =
                /\b(this|that|its|it)\b|इसका|इसकी|इसके|एकर|इकर|ਇਸਦਾ/.test(text);

            const navigationCommand =
                /^(open |show |go to )?(document checklist|required documents|eligibility checker|check eligibility|applications?|application assistant|my profile|profile|tracking|track application|all schemes|home|dashboard|family recommendations?|officer verification|chatbot)$/.test(text);

            if (navigationCommand) {
                return oldRun(raw, fromNav);
            }

            if (selectedScheme && action !== "scheme") {

                if (!query || followUp) {
                    return perform(selectedScheme, action);
                }
            }

            const matches = findSchemes(query);

            if (matches.length === 1) {

                return perform(matches[0], action);
            }

            if (matches.length > 1) {

                popup(
                    "Select Scheme",
                    "Multiple matching schemes found.",
                    null,
                    matches.map(scheme => ({
                        label: getName(scheme),
                        action: () => perform(scheme, action)
                    }))
                );

                return true;
            }

            // Close popup by voice command

            if (/^(close|close popup|बंद करो)$/.test(text)) {

                $("dishaSmartPopup")?.close();

                return oldRun(raw, fromNav);
            }

            // Preserve all existing navigation features

            return oldRun(raw, fromNav);
        }

        disha.run = run;

        // Keep voice output OFF

        if (window.speechSynthesis) {

            window.speechSynthesis.cancel();

            window.speechSynthesis.speak = () => {};
        }

        console.log("DISHA SMART ACTIONS READY");

        console.log("Available schemes:", getSchemes().length);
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