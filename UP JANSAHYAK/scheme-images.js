/* ==========================================
   UP JANSAHAYAK - COMPLETE IMAGE MANAGEMENT
   LOGO + HEADER + 70 GOVERNMENT SCHEMES
========================================== */

(function () {

    "use strict";

    // ======================================
    // WEBSITE LOGO AND BACKGROUND IMAGES
    // ======================================
// FIX MISSING SCHEME IMAGE MAPPING

window.schemeImages = window.schemeImages || {};
    const websiteImages = {

        // UP Government Logo
        logo: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTKo_x-rQ7TT16JWXTa287URqUff_jGN85WYVc5dcxJFA&s=10",

      // Main homepage background
        heroBackground: "https://upstdc.co.in/Content/assets/img/banner/slider-5.jpg",

        // PREMIUM 5 MONUMENT IMAGES

        heroImages: [

            // 1. UP Heritage
            "https://upstdc.co.in/Content/assets/img/banner/slider-5.jpg",

            // 2. Ram Mandir Ayodhya
            "https://www.ayodhyatourism.online/assets/img/ram-temple-in-ayodhya.webp",

            // 3. Taj Mahal
            "https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1b/Front_View_of_Taj_Mahal%2C_Agra.jpg/1280px-Front_View_of_Taj_Mahal%2C_Agra.jpg",

            // 4. Rumi Darwaza Lucknow
            "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d7/Rumi_Darwaja_%28Rumi_Gate%29.jpg/3840px-Rumi_Darwaja_%28Rumi_Gate%29.jpg",

            // 5. Varanasi Ghats
            "https://upload.wikimedia.org/wikipedia/commons/b/bb/Varanasi_ghats_from_opposite_bank_of_Ganges.jpg"

        ],
    // Paste direct image URLs inside ""
    // ======================================

    

    1: "https://schemesinindia.in/_next/image?q=75&url=%2FschmesImges%2Fpm-kisan-samman-nidhi.jpg&w=1920",  // PM Kisan Samman Nidhi
    2: "https://images.financialexpressdigital.com/2023/12/PMjak.jpg?w=1200",  // Ayushman Bharat
    3: "https://img.jagranjosh.com/images/2026/03/06/article/image/UP-Scholarship-Status-2026-Check-1772776057698.webp",  // UP Scholarship
    4: "https://sharnarthisewa.org/wp-content/uploads/2022/09/pmay.jpg",  // PM Awas Yojana
    5: "https://staticimg.amarujala.com/assets/images/2021/10/22/photo_1634888597.jpeg?w=1200",  // Mukhyamantri Kanya Sumangala Yojana
    6: "https://energyportal.in/images/petroleum/pmuy.jpg",  // Pradhan Mantri Ujjwala Yojana
    7: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS1H8QJdM_4FRHtQ_9754Zqy-3yazEF3tXZMbj-Myxsow&s=10",  // Pradhan Mantri Fasal Bima Yojana
    8: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQK3EfgokIl-EAzWRd7ozrSdxhyTybQo3vsSJCkSY7xbQ&s=10",  // PM Vishwakarma Yojana
    9: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR29mT4kzljo5USkV3Z7tcGn7Lcu4-_SQgrO7X9Y8UiqQ&s=10",  // Atal Pension Yojana
    10: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTwYVi1n_cpUgWbgzxsbQIZ1ZOgDiPY1-_YDcQeUl8Cvg&s=10", // UP Old Age Pension Scheme
    11: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSGozLOx6FfEjcQgQXkb9Vk0VnCgmV__q0-WuCu8KhtMQ&s=", // Scheme ID 11 - Name pending
    12: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSmle-iYIZ6IECkOfTr95Ar3tsUW3C5EGeewIDsFZ2NPA&s=10", // PM SVANidhi
    13: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRNMtdV8OACx6Npj6aIE0-OLQGlSGSsYejsAwIoKZE4nw&s=10", // PM Mudra Yojana
    14: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR-pB8HSjYmiIymL4t58FQ_u1-AcJObkxAwofBJFRp16A&s=10", // Prime Minister Employment Generation Programme (PMEGP)
    15: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTcE4uD5waCszCakl6rW4WUEa9c9SVuYA4ZClMf0ewSpQ&s=10", // PM Shram Yogi Maandhan Yojana
    16: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQIqyXCcvGMsVIo4KJjkotHKbWeNpdDmjaV1KIefugTzA&s=10", // e-Shram Registration
    17: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTsMqCAZ2U8Lc5bamRgGyiV642Qx1Aluxw0j80-d4SW9g&s", // Pradhan Mantri Jeevan Jyoti Bima Yojana
    18: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSM1qsauIzjvgFbumwm5GvVKSv_Xqi_0G8Ht6wdU3ZwKw&s=10", // Pradhan Mantri Suraksha Bima Yojana
    19: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQQ-hNHizcJJ0_iLJkwryUKC71u2ISICEtmhPGYHkPjJg&s=10", // Pradhan Mantri Jan Dhan Yojana
    20: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRSpKkWEyS2hKoFMLjE_YXKQg6GqgcJWS4qnH57g9zZlw&s=", // Sukanya Samriddhi Yojana

    21: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRSpKkWEyS2hKoFMLjE_YXKQg6GqgcJWS4qnH57g9zZlw&s=", // PM Matru Vandana Yojana
    22: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSuIA-eiBXH3OZ5V4UNG2wVIph32oMGZhoYmevP6ACxew&s=10", // Janani Suraksha Yojana
    23: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRIS2JshAdiZydtcFObLgoyMGYcFDhS3afuh3YDgoIlfg&s=10", // National Family Benefit Scheme
    24: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRz7pd1YeDs2-BMRUjspMf0uW3TrjWFMcspKsZjd9C9qQ&s=10", // One Nation One Ration Card
    25: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQV1MsfSMfxBQQMon7iew6l0Vhjv8j-r9yWKP4fw1DRkQ&s=10", // ODOP Training Scheme
    26: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTjVavqW0V0XaYeFsy71-S3VxV7B9asTA_vFp2fYL21sw&s=10", // Apprenticeship Scheme
    27: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRJGYn_PMYmVtpLv7956WZWuiG8jE7v9MRPr_KsFe45Rw&s=10", // PM Vidyalaxmi Scheme
    28: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR85Bt4MUXfFueWa94h4Yvs29-SEW0kGzayqaUcr0Dz8A&s=10", // Soil Health Card
    29: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR3VtdDzMZTN9vozgzh3cQ_DL99MtXcA6OjCHjYrroSQA&s=10", // National Agriculture Market (e-NAM)
    30: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTLol5GqQPEUpYe_T9d7yU5qFZ77S8bZJkLBK07LyGWlQ&s=10", // PM Surya Ghar Yojana

    31: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSKEtkxgAkC7nBZ9vr4fgR_UGg7bgg6PqbnPcQvnL3xVg&s=10", // UP Widow Pension Scheme
    32: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQCq1ntlZdO18v34a6KsmBz9LOOxcZmOKIx-sJpkJx-ug&s=10", // Mukhyamantri Yuva Udyami Vikas Abhiyan
    33: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR6fXvct2SH-MnJT1EBE_uv_hlVrxk7p9Rf5Nq9LKZJnQ&s=10", // Mukhyamantri Yuva Swarojgar Yojana
    34: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSpIekPQyKt_j3Dj0h-_rtlc49MB32JyAGaKO4iizT_Bg&s", // Vishwakarma Shram Samman Yojana
    35: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRxlHg_Kh0E3P2J3JH8tPCb-i8czsfh0Hj-2MjpJjMuqg&s=10", // ODOP Margin Money Scheme
    36: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSBbWjFcJUa6cca70niM41tLPKJBb9uxtaB3Hb5WbG5fw&s", // ODOP Marketing Assistance Scheme
    37: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR_mwAxS-Ng0Fv10_oZk1RKfecd7sr2G6IgB6iehJ7t7w&s=10", // CM KAMAL Yojana
    38: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSQxl3wLSjp0o58O0yYb9faOWU9o1wY19N5IA4IMg8Yyw&s=10", // UP Training Scheme for SC/ST
    39: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR5le0J-uHS7_FVlJL8FsLWcL92ltUU4OPOVZ6B3zBeuA&s", // UP Training Scheme for OBC
    40: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRyO74p-KUF_dEfYMisrbn3qQO8sk4U72Ria52pFxZBAA&s=10", // Hastshilp Kaushal Vikas Yojana

    41: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRaBMFrdXks-EbpsW3jAfezTbolvzyqzxHfQGkgRfPSpA&s=10", // MSME Technical Upgradation Scheme
    42: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR5le0J-uHS7_FVlJL8FsLWcL92ltUU4OPOVZ6B3zBeuA&s", // Udyamee Durghatana Beema Yojana
    43: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRrPvfCDsTr6d-pr2FYPp9EAeg17H_b-SqRlyH8zuISDQ&s=10", // Handicrafts Pension Scheme
    44: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTAbZ95oVxS8fZq72ejPsgPLPiHPMnvDHKaQNdIoMlrdg&s=10", // Nandini Krishak Samriddhi Yojana
    45: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRIpk90luIUMH18PH7MsVn0LMuj_grYTBslk6iMLROAIQ&s=10", // Mini Nandini Yojana
    46: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSe3-k6DYBw7ta_fBNqVSq17NDRiX0xFUjevF1uNe0JSg&s", // Swadeshi Gau Samvardhan Yojana
    47: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQGOHhBveOzWlct3M3L3jKGtrhjNe0nfwptU2Ot5ZuMHg&s=10", // Pragatisheel Pashupalak Yojana
    48: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR9MqJBWev_TUryxX97x-oM6p_1r2KdKDKLFSMO955Hag&s=10", // Mukhyamantri Krishak Durghatna Kalyan Yojana
    49: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcToe3JHdEWSXluDmVfmuvsALxCxsG_3VuFUVLgFiuTYmg&s=10", // BOCW Matritva Shishu Sahayata Yojana
    50: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSMrN8aTqgemNkEbXHMqjQyGHol61jPCFCCzuIw0R9Tyw&s=10", // Sant Ravidas Shiksha Sahayata Yojana

    51: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRjjmjiEZ_tktif1ouYTSwj1H4xY4qasC9Dh9UM6HNorw&s=10", // Atal Awasiya Vidyalaya
    52: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTq31_762ccRJVmeqD4JgFMRhpa6NEr1eisUpCWit145Q&s=10", // BOCW Kanya Vivah Sahayata Yojana
    53: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSkxaYbaE0XXdo63ILgkGwGS8EwZG8c-A7EHFBVM5nvbw&s=10", // Gambhir Bimari Sahayata Yojana
    54: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR1P53QZWmTOEKXcF2Y1dmDcP_sDK5KV80-QAn_9XXJiQ&s=10", // Mahatma Gandhi Pension Yojana
    55: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSrl6_pDVX9oJ5pXDsp3AnwOHvzpdcgdVGew6mtsqI-aA&", // BOCW Death and Disability Assistance
    56: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRrrZn3RBBdzh0lDGK9srfyAREnpbKcR3vuxQfBM0639g&s=10", // BOCW Skill Development Scheme
    57: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSfp4PDFy62-dq5azBlOH-xg4qDXQTYuWQZy245DaHwUQ&s=10", // Interfaith Marriage Incentive Scheme
    58: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQg2Fd-bW0sce4748Nucfo4oUeozqcbdtI7PLmwi-qvXQ&s=10", // Artificial Limbs Assistance Scheme
    59: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRfpWuU2XGXtPOvuSDXK_1wP5DbAnmMLZKSJggMkKZf_A&s=10", // ADIP Scheme
    60: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRrXEVEVGoHoabIShioo3IhGtYYBpTRkA4KN8Y0MKHGpg&s=10", // OBC Shadi Anudan Yojana

    61: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTjgvM7D4_acnOl7walLyh6CVDCktCpZc4H-wAKVQpWVg&s=10", // PM KUSUM Yojana
    62: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQiMdWq-wC4HyEOnXYqqc5aIyAuPWw7fZQW26HdfPoSag&s=10", // Kisan Credit Card
    63: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ7WXPoiZgFzaZDrQ8jT6Jttvy-vaL0u2jjtYWFMV9Pfw&s=10", // PM Kisan Maandhan Yojana
    64: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRTIrPOtQ58KYanVBQk7EUV50jRvXf4tXMoY9W7a2w-MA&s=10", // PM Matsya Sampada Yojana
    65: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQf_gP0-esar-fwjua4OsvBE8fzfGUO63Cg_WwVN_YuYQ&s=10", // PM Matsya Kisan Samridhi Yojana
    66: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRTIrPOtQ58KYanVBQk7EUV50jRvXf4tXMoY9W7a2w-MA&s=10", // National Means Merit Scholarship
    67: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR3ChRDHmqDRhhZBPFnyrMVKxU1b463g_xYZ0ODSjJPwg&s=10", // PM POSHAN Scheme
    68: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ3QMLN261yVZUKQGTT3PACRDYJn6hlVmN0-Vffwnf_Hg&s=10", // National Career Service
    69: "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSuTmx5PxW50b5XMspoIkGBCKTrzhLWiF9dQ9ERh_nlfg&s=10", // National Rural Livelihoods Mission
    70: "https://buddy4study.s3.ap-southeast-1.amazonaws.com/static/images/hindi/2023/03/tablet-1.jpg"  // Swami Vivekananda Yuva Sashaktikaran Yojana (DigiShakti)

};


    // ======================================
    // OPTIONAL SCHEME NAME BASED IMAGES
    // ======================================
// CONNECT ALL 70 GOVERNMENT SCHEME IMAGES

    const schemeImages = Object.fromEntries(
        Object.entries(websiteImages).filter(
            ([id]) => /^\d+$/.test(id)
        )
    );

    window.schemeImages = schemeImages;

    console.log(
        "Connected scheme images:",
        Object.keys(schemeImages).length
    );
    const namedImages = {

        "PM Ujjwala Yojana": "",

        "PM Fasal Bima Yojana": "",

        "Old Age Pension": ""

    };


    // ======================================
    // IMAGE URL VALIDATION
    // ======================================

    function validURL(value) {

        if (!value || typeof value !== "string") {

            return "";
        }

        try {

            const url = new URL(value.trim());

            if (

                !["http:", "https:"]
                    .includes(url.protocol)

                || url.username

                || url.password

            ) {

                return "";
            }

            return url.href;

        } catch {

            return "";
        }
    }


    // ======================================
    // NORMALIZE SCHEME NAMES
    // ======================================

    function normalize(value) {

        return String(value || "")

            .normalize("NFKC")

            .toLowerCase()

            .replace(/\s+/g, " ")

            .trim();
    }


    // ======================================
    // AUTOMATIC SCHEME IMAGE SELECTION
    // ======================================

    window.getSchemeImage = function (scheme) {

        if (!scheme) return "";

        const names = [

            scheme.name,

            scheme.scheme_name,

            scheme.name_hindi,

            scheme.name_hi

        ].map(normalize);

        for (const [name, url] of
            Object.entries(namedImages)) {

            if (names.includes(normalize(name))) {

                const image = validURL(url);

                if (image) return image;
            }
        }

        return (

            validURL(schemeImages[scheme.id])

            || validURL(schemeImages[scheme.scheme_id])

            || validURL(scheme.image_url)

            || validURL(scheme.photo_url)

            || validURL(websiteImages.defaultScheme)

            || ""

        );
    };


    // ======================================
    // PREMIUM UP LOGO
    // ======================================

    function loadLogo() {

        const logo =
            document.getElementById("upEmblem");

        const url = validURL(websiteImages.logo);

        if (!logo || !url) return;

        const previous = logo.getAttribute("src");

        logo.addEventListener("load", () => {

            logo.hidden = false;

        }, { once: true });

        logo.addEventListener("error", () => {

            console.warn("Logo URL could not load.");

            if (previous) {

                logo.src = previous;

            } else {

                logo.hidden = true;
            }

        }, { once: true });

        logo.src = url;

        logo.alt = "Uttar Pradesh Logo";
    }


    // ======================================
    // FULL COVER MONUMENT BACKGROUND
    // ======================================

    function loadHero() {

        const hero = document.getElementById("home");

        const url = validURL(

            websiteImages.heroBackground

        );

        if (!hero || !url) return;

        const image = new Image();

        image.onload = () => {

            hero.style.setProperty(

                "--jan-hero-image",

                `url(${JSON.stringify(url)})`

            );

            hero.classList.add("jan-photo-hero");
        };

        image.onerror = () => {

            console.warn(

                "Header image URL could not load."

            );
        };

        image.src = url;
    }


    // ======================================
    // PREMIUM AUTOMATIC IMAGE STYLING
    // ======================================

    function addImageStyles() {

        const style = document.createElement("style");

        style.id = "janDynamicImageStyles";

        style.textContent = `

            /* UP LOGO */

            #upEmblem {
                width: 76px !important;
                height: 76px !important;
                object-fit: contain !important;
                object-position: center;
                flex-shrink: 0;
                border-radius: 8px;
            }


            /* FULL BACKGROUND HERO */

            #home.jan-photo-hero {
                position: relative !important;
                isolation: isolate;
                overflow: hidden;

                min-height: 420px !important;

                background-image:

                    linear-gradient(
                        90deg,
                        rgba(255,255,255,.97) 0%,
                        rgba(255,255,255,.90) 28%,
                        rgba(255,255,255,.45) 52%,
                        rgba(255,255,255,.03) 100%
                    ),

                    var(--jan-hero-image) !important;

                background-size: cover !important;

                background-position: center !important;

                background-repeat: no-repeat !important;

                display: flex !important;

                align-items: center;
            }

            #home.jan-photo-hero .hero-architecture {
                display: none !important;
            }

            #home.jan-photo-hero .hero-content {
                position: relative;
                z-index: 2;

                width: min(100%, 650px);

                padding: 45px clamp(20px,4vw,60px);

                color: #102c4c;
                text-align: left;
            }

            #home.jan-photo-hero::after {
                content: "";

                position: absolute;

                bottom: 0;
                left: 0;
                right: 0;

                height: 6px;

                background: linear-gradient(
                    90deg,
                    #ff9933 0% 33.33%,
                    #ffffff 33.33% 66.66%,
                    #138808 66.66% 100%
                );
            }


            /* DARK MODE HERO */

            body.dark #home.jan-photo-hero {

                background-image:

                    linear-gradient(
                        90deg,
                        rgba(8,19,33,.98) 0%,
                        rgba(8,19,33,.90) 30%,
                        rgba(8,19,33,.45) 55%,
                        rgba(8,19,33,.12) 100%
                    ),

                    var(--jan-hero-image) !important;
            }

            body.dark #home.jan-photo-hero
            .hero-content {

                color: #edf4ff !important;
            }


            /* POPULAR SCHEME IMAGE BLOCKS */

            #popularSchemeGrid .scheme-image-wrap {

                width: 100%;

                height: 165px !important;

                min-height: 0 !important;

                overflow: hidden;

                position: relative;

                background: var(--background);
            }

            #popularSchemeGrid .scheme-image-wrap img {

                width: 100% !important;

                height: 100% !important;

                display: block;

                object-fit: cover !important;

                object-position: center;
            }


            /* ALL 70 SCHEME IMAGES */

            #janFullCatalog .jc-image {

                position: relative;

                width: 100%;

                aspect-ratio: 16 / 10;

                overflow: hidden;

                background: var(--background);
            }

            #janFullCatalog .jc-image img {

                width: 100% !important;

                height: 100% !important;

                object-fit: cover !important;

                object-position: center;

                display: block;

                transition: transform .4s ease;
            }

            #janFullCatalog .jc-item:hover img {

                transform: scale(1.04);
            }


            /* FEATURED AUTOMATIC SLIDER */

            #sliderTrack .featured-slide .slide-image {

                position: relative;

                width: 100%;

                height: 100%;

                min-height: 280px;

                overflow: hidden;
            }

            #sliderTrack .slide-image img {

                width: 100% !important;

                height: 100% !important;

                min-height: 280px;

                object-fit: cover !important;

                object-position: center;
            }


            /* SCHEME DETAILS POPUP */

            #schemeModalContent .scheme-image-wrap {

                width: 100%;

                aspect-ratio: 16 / 7;

                overflow: hidden;

                border-radius: 12px;

                margin-bottom: 18px;
            }

            #schemeModalContent .scheme-image-wrap img {

                width: 100% !important;

                height: 100% !important;

                max-height: none !important;

                object-fit: cover !important;

                object-position: center;
            }


            /* TABLET AND MOBILE */

            @media(max-width: 700px) {

                #upEmblem {

                    width: 52px !important;

                    height: 52px !important;
                }

                #home.jan-photo-hero {

                    min-height: 480px !important;

                    background-position: center !important;

                    background-image:

                        linear-gradient(
                            180deg,
                            rgba(255,255,255,.96),
                            rgba(255,255,255,.90) 48%,
                            rgba(255,255,255,.25)
                        ),

                        var(--jan-hero-image) !important;

                    align-items: flex-start;
                }

                #home.jan-photo-hero .hero-content {

                    width: 100%;

                    padding: 25px 16px 120px;
                }

                body.dark #home.jan-photo-hero {

                    background-image:

                        linear-gradient(
                            180deg,
                            rgba(8,19,33,.98),
                            rgba(8,19,33,.85) 50%,
                            rgba(8,19,33,.25)
                        ),

                        var(--jan-hero-image) !important;
                }

                #popularSchemeGrid .scheme-image-wrap {

                    height: 125px !important;
                }

                #janFullCatalog .jc-image {

                    aspect-ratio: 4 / 3;
                }

                #sliderTrack .slide-image,

                #sliderTrack .slide-image img {

                    height: 190px !important;

                    min-height: 190px !important;
                }
            }


            @media(prefers-reduced-motion: reduce) {

                #janFullCatalog img {

                    transition: none !important;
                }
            }

        `;

        document.head.appendChild(style);
    }


    // ======================================
    // DISPLAY EXACT BACKEND SCHEME IDs
    // ======================================

    window.showSchemeImageList = function () {

        const catalog =

            window.JanCatalog?.getRecords?.();

        const records = catalog?.length

            ? catalog

            : window.JanSchemes?.getRecords?.() || [];

        console.table(

            records.map(scheme => ({

                ID: scheme.id ?? scheme.scheme_id,

                Scheme: scheme.name || scheme.scheme_name,

                Category: scheme.category,

                Image: window.getSchemeImage(scheme)

            }))

        );

        return records.length;
    };


    // ======================================
    // GENERATE EXACT 70-SCHEME URL TEMPLATE
    // ======================================

    window.getSchemeImageTemplate = function () {

        const catalog =

            window.JanCatalog?.getRecords?.();

        const records = catalog?.length

            ? catalog

            : window.JanSchemes?.getRecords?.() || [];

        const lines = records.map(scheme => {

            const id =

                scheme.id ?? scheme.scheme_id;

            const name = String(

                scheme.name || scheme.scheme_name || ""

            ).replace(/[\r\n]/g, " ");

            const url = window.getSchemeImage(scheme);

            return (

                "    " + JSON.stringify(String(id))

                + ": " + JSON.stringify(url)

                + ", // " + name

            );
        });

        const code =

            "const schemeImages = {\n"

            + lines.join("\n")

            + "\n};";

        console.log(code);

        return code;
    };


    // ======================================
    // INITIALIZE ALL WEBSITE IMAGES
    // ======================================

    addImageStyles();

    // Defer script runs after HTML parsing.

    loadLogo();

    loadHero();

    window.addEventListener(

        "jan:schemesloaded",

        () => {

            console.log(

                "JANSAHAYAK IMAGE SYSTEM READY"

            );

            window.showSchemeImageList();
        }
    );
// =====================================
    // AUTOMATIC MONUMENT SLIDER - 3 SECONDS
    // =====================================

    function startMonumentSlider() {

        const hero =
            document.getElementById("home") ||
            document.querySelector(".hero");

        if (!hero || hero.dataset.sliderStarted) return;

        const images = websiteImages.heroImages;

        if (!Array.isArray(images) || !images.length) return;

        hero.dataset.sliderStarted = "true";

        let index = 0;
function changeImage() {

            hero.classList.add("jan-photo-hero");

            hero.style.removeProperty("background-image");

            hero.style.setProperty(
                "--jan-hero-image",
                `url("${images[index]}")`
            );

            index = (index + 1) % images.length;
        }

        changeImage();

        setInterval(changeImage, 3000);
    }

    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            startMonumentSlider
        );

    } else {

        startMonumentSlider();

    }

})();
// ==========================================
// OFFICIAL PORTAL AND VERIFICATION FIX
// ==========================================

(function () {

    "use strict";

    const fallback =
        "https://www.myscheme.gov.in/search";

    function normalize(value) {
        return String(value || "")
            .trim().toLowerCase().replace(/\s+/g, " ");
    }

    function safePortal(value) {
        try {
            const url = new URL(value);

            if (
                ["https:", "http:"].includes(url.protocol) &&
                /\.(gov|nic)\.in$/i.test(url.hostname) &&
                !url.username && !url.password && !url.port
            ) {
                return url.href;
            }
        } catch {}

        return "";
    }

    function fixPortals() {

        const records = [
            ...(window.JanCatalog?.getRecords?.() || []),
            ...(window.JanSchemes?.getRecords?.() || [])
        ];

        document.querySelectorAll(
            ".jc-item, .scheme-card, #schemeModalContent, .featured-slide"
        ).forEach(card => {

            const title = card.querySelector("h2, h3");

            const name = normalize(title?.textContent);

            const scheme = records.find(s =>
                name && [
                    s.name,
                    s.scheme_name,
                    s.name_hindi,
                    s.name_hi
                ].some(n => normalize(n) === name)
            );

            const portal =
                safePortal(scheme?.official_website) ||
                safePortal(scheme?.rural_website);

            card.querySelectorAll("a, button").forEach(btn => {

                if (btn.dataset.portalFixed) return;

                if (!/official portal|official website|आधिकारिक पोर्टल|आधिकारिक वेबसाइट/i
                    .test(btn.textContent)) return;

                const direct = portal ||
                    safePortal(btn.getAttribute("href"));

                const source =
                    safePortal(scheme?.source_url);

                const link = document.createElement("a");

                link.className = btn.className;
                link.href = direct || source || fallback;
                link.target = "_blank";
                link.rel = "noopener noreferrer";
                link.dataset.portalFixed = "true";

                link.textContent = direct
                    ? "Official Portal ↗"
                    : source
                    ? "Official Source ↗"
                    : "Find on myScheme ↗";

                link.addEventListener("click", e => {
                    e.stopPropagation();
                });

                btn.replaceWith(link);
            });

            card.querySelectorAll(".jc-warning").forEach(el => {

                const message =
                    "Verify eligibility on official portal.";

                if (el.textContent !== message) {
                    el.textContent = message;
                }

                el.style.cssText = `
                    background: transparent;
                    border: none;
                    padding: 4px 0;
                    font-size: 11px;
                    color: inherit;
                    opacity: 0.8;
                `;
            });
        });
    }

    function initialize() {

        fixPortals();

        let scheduled = false;

        const observer = new MutationObserver(() => {

            if (scheduled) return;

            scheduled = true;

            requestAnimationFrame(() => {
                scheduled = false;
                fixPortals();
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });

        window.addEventListener(
            "jan:schemesloaded", fixPortals
        );

        console.log("OFFICIAL PORTAL FIX READY");
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded", initialize
        );
    } else {
        initialize();
    }

})();
// ==========================================
// LIGHT AND DARK MODE BUTTON FIX
// ==========================================

(function () {

    function applyTheme(dark) {

        document.body.classList.toggle("dark", dark);

        document.documentElement.style.colorScheme =
            dark ? "dark" : "light";

        localStorage.setItem(
            "janTheme", dark ? "dark" : "light"
        );

        const button = document.getElementById("themeToggle");

        if (button) {
            button.textContent = dark ? "☀️" : "🌙";

            button.setAttribute(
                "aria-label",
                dark ? "Switch to light mode"
                     : "Switch to dark mode"
            );
        }

        window.dispatchEvent(
            new CustomEvent("jan:themechange", {
                detail: {
                    theme: dark ? "dark" : "light"
                }
            })
        );
    }

    function initialize() {

        applyTheme(
            localStorage.getItem("janTheme") === "dark"
        );

        document.addEventListener("click", function (e) {

            if (!e.target.closest?.("#themeToggle")) return;

            e.preventDefault();
            e.stopImmediatePropagation();

            applyTheme(
                !document.body.classList.contains("dark")
            );

        }, true);

        console.log("DARK AND LIGHT MODE READY");
    }

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded", initialize
        );
    } else {
        initialize();
    }

})();