UP JANSAHAYAK | Premium Homepage + Same-Page Schemes

Extract the complete ZIP as a folder called jan_complete_update inside the directory that contains your existing index.html and jan-catalog.js. Open that existing frontend folder in VS Code, open Terminal and run:
    python jan_complete_update/apply_frontend.py --root .
On Mac use python3 if necessary. Keep your existing Flask backend running and refresh the existing Live Server homepage (Ctrl+F5).

The installer writes the permanent HTML links, adds a small image hook to jan-catalog.js, and copies CSS, JS, image map and local assets into separate directories. No backend, login, Disha or voice assistant source is replaced. It backs up modified existing files in .jan-inline-backup-* and refuses unrecognized catalog structures. View All Schemes reveals the existing catalog on the homepage. Existing catalog buttons, filters, pagination and modal handlers are retained. Existing official-logo image is retained when found; the fallback is a custom UP brand mark. Keep independent student project disclaimer visible.

Images: generated representative photos/montage cropped from design concepts, NOT verified official photographs. Related schemes share category images, so every card has a representative image but not 70 unique photos. Local assets work without external image hosting. Optional scheme-image-map.json can map exact scheme IDs or names to authorized HTTPS image URLs or local paths. A broken custom image falls back to a local category image.

Tests: installer and repeat install on previously saved frontend structure; JavaScript syntax checks. The latest local project and full browser/API/voice behavior were not available for end-to-end testing. Existing translations depend on the catalog's Hindi fields. Microphone requires a supported secure browser context and reachable backend. If the installer stops on a different structure, share latest index.html and jan-catalog.js instead of forcing changes.
