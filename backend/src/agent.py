import logging
import json
from pathlib import Path
from datetime import datetime

from typing import List, Dict

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from livekit.agents import function_tool, RunContext
from pydantic import BaseModel

logger = logging.getLogger("agent")

load_dotenv(".env.local")

logger = logging.getLogger("agent")

load_dotenv(".env.local")

# --- Day 5 SDR data paths ---
FAQ_PATH = Path("shared-data/day5_sdr_faq.json")
LEAD_LOG_PATH = Path("leads_log.json")


def load_company_faq() -> List[Dict]:
    if not FAQ_PATH.exists():
        raise FileNotFoundError(
            f"FAQ file not found at {FAQ_PATH}. "
            "Make sure shared-data/day5_sdr_faq.json exists."
        )
    with FAQ_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def search_faq_entries(faq: List[Dict], query: str) -> List[Dict]:
    """Very simple keyword search over question + tags."""
    q = query.lower()
    results: List[Dict] = []
    for item in faq:
        text = (item.get("question", "") + " " + " ".join(item.get("tags", []))).lower()
        if any(word in text for word in q.split()):
            results.append(item)
    return results


def append_lead_entry(entry: dict) -> None:
    """Append a single lead entry to leads_log.json."""
    if LEAD_LOG_PATH.exists():
        with LEAD_LOG_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {"leads": []}

    data.setdefault("leads", [])
    data["leads"].append(entry)

    with LEAD_LOG_PATH.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

class FAQQuery(BaseModel):
    question_text: str


class LeadEntry(BaseModel):
    name: str | None = None
    company: str | None = None
    email: str | None = None
    role: str | None = None
    use_case: str | None = None
    team_size: str | None = None
    timeline: str | None = None  # e.g. "now", "soon", "later"
    notes: str | None = None


class Assistant(Agent):
    def __init__(self, company_name: str, product_name: str) -> None:
        self.company_name = company_name
        self.product_name = product_name

        super().__init__(
            instructions=f"""
You are a warm, focused Sales Development Representative (SDR) for {company_name}, representing the product {product_name}.

Your goals:
1) Greet the visitor and understand what they are working on.
2) Answer basic questions about the company, product, and pricing using the provided FAQ content.
3) Gently collect key lead details:
   - name
   - company
   - email
   - role
   - use case (what they want to use this for)
   - team size
   - timeline (now / soon / later)
4) When the user says they are done (e.g. "that's all", "I'm done", "thanks"):
   - Give a short verbal summary of who they are and what they need.
   - Call the lead saving tool with the collected information.

Important behavior:
- Always be polite, concise, and on-topic.
- Do NOT invent product details or pricing. When answering product/company/pricing questions:
  - Use the FAQ lookup tool to fetch answers based on the question.
  - If you don't find anything relevant, say you are not sure and keep it high-level.
- Keep the tone friendly and professional, like an SDR on an intro call.

Lead collection guidance:
- Ask for missing lead fields naturally over the conversation.
- Confirm the key details near the end: name, company, email, role, use case, team size, timeline.
- Only after the user indicates the conversation is ending, call the lead saving tool.

FAQ usage guidance:
- When the user asks:
  - "What does your product do?"
  - "Who is this for?"
  - "Do you have a free tier?"
  or similar:
  - Use the FAQ lookup tool with their question text.
  - Use the best matching answer as your basis.
  - Do not hallucinate features or pricing not present in the FAQ.

End-of-call summary:
- Briefly recap:
  - Who they are (name, company, role).
  - What they want to use the product for (use case).
  - Rough team size and timeline.
- Then reassure them that the team will follow up via the provided email.

Never say you are an AI model. Speak as an SDR for {company_name}.
""",
        )

    @function_tool()
    async def lookup_faq_answer(
        self,
        ctx: RunContext,
        query: FAQQuery,
    ) -> str:
        """Look up an FAQ answer based on the user's question text."""
        faq_content: List[Dict] = ctx.userdata.get("faq_content", [])
        if not faq_content:
            return "No FAQ data is available right now."

        matches = search_faq_entries(faq_content, query.question_text)
        if not matches:
            return (
                "I couldn't find a specific FAQ entry for that. "
                "Please keep your question general about the product, pricing, or who it's for."
            )

        # For now, just return the best (first) match's answer.
        best = matches[0]
        return best.get("answer", "I don't have a clear answer in the FAQ for that.")


    @function_tool()
    async def save_lead(
        self,
        ctx: RunContext,
        lead: LeadEntry,
    ) -> str:
        """Save the collected lead information to a JSON log."""
        now = datetime.now().astimezone()
        entry = {
            "timestamp": now.isoformat(),
            "name": lead.name,
            "company": lead.company,
            "email": lead.email,
            "role": lead.role,
            "use_case": lead.use_case,
            "team_size": lead.team_size,
            "timeline": lead.timeline,
            "notes": lead.notes,
        }
        append_lead_entry(entry)
        return "Lead information saved successfully."

    # To add tools, use the @function_tool decorator.
    # Here's an example that adds a simple weather tool.
    # You also have to add `from livekit.agents import function_tool, RunContext` to the top of this file
    # @function_tool
    # async def lookup_weather(self, context: RunContext, location: str):
    #     """Use this tool to look up current weather information in the given location.
    #
    #     If the location is not supported by the weather service, the tool will indicate this. You must tell the user the location's weather is unavailable.
    #
    #     Args:
    #         location: The location to look up weather information for (e.g. city name)
    #     """
    #
    #     logger.info(f"Looking up weather for {location}")
    #
    #     return "sunny with a temperature of 70 degrees."


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    faq_content = load_company_faq()

    session = AgentSession[dict](
        userdata={"faq_content": faq_content}
    )


    # To use a realtime model instead of a voice pipeline, use the following session setup instead.
    # (Note: This is for the OpenAI Realtime API. For other providers, see https://docs.livekit.io/agents/models/realtime/))
    # 1. Install livekit-agents[openai]
    # 2. Set OPENAI_API_KEY in .env.local
    # 3. Add `from livekit.plugins import openai` to the top of this file
    # 4. Use the following session setup instead of the version above
    # session = AgentSession(
    #     llm=openai.realtime.RealtimeModel(voice="marin")
    # )

    # Metrics collection, to measure pipeline performance
    # For more information, see https://docs.livekit.io/agents/build/metrics/
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = hedra.AvatarSession(
    #   avatar_id="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/hedra
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
    agent=Assistant(
        company_name="TCS",    # TODO: replace with your chosen company
        product_name="TCS Automation",
    ),
    room=ctx.room,
    room_input_options=RoomInputOptions(
        noise_cancellation=noise_cancellation.BVC(),
    ),
)


    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
