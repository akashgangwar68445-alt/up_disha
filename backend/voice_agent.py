import os
import json
import asyncio
import base64
import socket
import traceback

from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from flask_sock import Sock

# ================= ENV =================

load_dotenv(Path(__file__).parent / ".env")

API_KEY = (
    os.getenv("GEMINI_API_KEY")
    or os.getenv("GOOGLE_API_KEY")
)

MODEL = "gemini-4-live"

sock = Sock()

# ================= IPV4 FIX =================

original_getaddrinfo = socket.getaddrinfo


def ipv4_getaddrinfo(
    host, port, family=0,
    type=0, proto=0, flags=0
):

    if (
        host == "generativelanguage.googleapis.com"
        and family == socket.AF_UNSPEC
    ):
        family = socket.AF_INET

    return original_getaddrinfo(
        host, port, family,
        type, proto, flags
    )


socket.getaddrinfo = ipv4_getaddrinfo

# ================= SYSTEM PROMPT =================

SYSTEM_PROMPT = """
You are UP JanSahayak, a multilingual
citizen services voice assistant.

Speak naturally, clearly and politely.

Understand Hindi, English and Hinglish.
Try to understand Bhojpuri, Awadhi and Braj.

Respond in the user's language.
Keep spoken responses short.

Help citizens understand government schemes,
eligibility and required documents.

Never invent government scheme rules.
Never guarantee eligibility or approval.
Never claim an application was submitted.

Do not request Aadhaar numbers, OTPs,
passwords or bank account details.

If information is uncertain, say so.
"""

# ================= LIVE SESSION =================


async def live_session(ws):

    if not API_KEY:
        raise RuntimeError("API key unavailable")

    print("VOICE: Browser connected", flush=True)
    print("VOICE: Connecting to", MODEL, flush=True)

    client = genai.Client(
        api_key=API_KEY,
        vertexai=False,
        http_options=types.HttpOptions(
            api_version="v1beta"
        )
    )

    config = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        system_instruction=SYSTEM_PROMPT
    )

    async with client.aio.live.connect(
        model=MODEL,
        config=config
    ) as session:

        print("VOICE: GEMINI CONNECTED", flush=True)

        ws.send(json.dumps({
            "type": "connected"
        }))

        # Initial spoken greeting

        await session.send_realtime_input(
            text=(
                "Greet the user briefly in Hindi. "
                "Introduce yourself as JanSahayak "
                "and ask how you can help."
            )
        )

        # ================= BROWSER AUDIO =================

        async def receive_browser():

            while True:

                message = await asyncio.to_thread(
                    ws.receive, 1
                )

                if message is None:

                    if not ws.connected:
                        return

                    continue

                if isinstance(message, bytes):

                    if not message:
                        continue

                    await session.send_realtime_input(
                        audio=types.Blob(
                            data=message,
                            mime_type="audio/pcm;rate=16000"
                        )
                    )

                else:

                    data = json.loads(message)

                    if data.get("type") == "stop":
                        return

        # ================= GEMINI AUDIO =================

        async def receive_gemini():

            while True:

                async for response in session.receive():

                    content = response.server_content

                    if content and content.interrupted:

                        ws.send(json.dumps({
                            "type": "interrupted"
                        }))

                    if response.data:

                        audio = base64.b64encode(
                            response.data
                        ).decode("ascii")

                        ws.send(json.dumps({
                            "type": "audio",
                            "data": audio
                        }))

        tasks = [
            asyncio.create_task(receive_browser()),
            asyncio.create_task(receive_gemini())
        ]

        try:

            done, pending = await asyncio.wait(
                tasks,
                return_when=asyncio.FIRST_COMPLETED
            )

            for task in done:
                task.result()

        finally:

            for task in tasks:
                task.cancel()

            await asyncio.gather(
                *tasks,
                return_exceptions=True
            )

            print("VOICE: Session ended", flush=True)


# ================= WEBSOCKET ROUTE =================

@sock.route("/ws/voice")
def voice_socket(ws):

    print("VOICE: WebSocket request received", flush=True)

    try:

        asyncio.run(live_session(ws))

    except Exception as error:

        secret = API_KEY or "unused-key"

        error_message = str(error).replace(
            secret,
            "[REDACTED]"
        )

        print(
            "VOICE ERROR:",
            error_message,
            flush=True
        )

        print(
            traceback.format_exc().replace(
                secret,
                "[REDACTED]"
            ),
            flush=True
        )

        try:

            ws.send(json.dumps({
                "type": "error",
                "message": (
                    "Voice failed: "
                    + error_message[:300]
                )
            }))

        except Exception:
            pass