🎙️ Day-5-of-Murf-Falcon-AI

🧾 Sales Development Representative (SDR) Voice Agent + Lead Capture

Welcome to **Day 5** of the **10 Days of Voice Agents 2025** 🚀!
Today’s mission: Transform your voice agent into a **Sales Development Representative** that answers product FAQs and captures qualified lead information — all through natural voice conversation.

---

✅ Day 5 Objective

Build a real-time SDR agent that:

✅ Acts as a friendly company representative
✅ Answers basic product & pricing questions using an FAQ JSON file
✅ Collects lead qualification details conversationally
✅ Detects end-of-call intent
✅ Generates a spoken summary
✅ Saves lead data into a JSON log

This agent behaves like a real SDR intro call — informative, curious, and professional.

---

🎭 Persona — Warm, Helpful SDR

Your agent should:

🗣️ Greet the user politely
💬 Ask what they’re exploring
🔎 Understand needs before pitching
📌 Stay on-topic and product-focused
✨ Never claim unknown details
📥 Ask for lead info naturally

**Tone example:**

“Happy to help! May I know your name and what you're looking to use this for?”

---

📚 Company FAQ Content

A structured FAQ file is stored at:

```
shared-data/day5_sdr_faq.json
```

It includes:

✅ Product description
✅ Who it's for
✅ Pricing basics
✅ Key value props
✅ Tags for keyword matching

The agent uses this content to answer questions like:

✅ “What does your product do?”
✅ “Who is this for?”
✅ “Do you offer a free tier?”
✅ “How much does it cost?”

No hallucinations — only answers from the FAQ.

---

🧲 Lead Capture Requirements

The agent should collect:

📇 Name
🏢 Company
📧 Email
👤 Role
🎯 Use Case
👥 Team Size
⏱️ Timeline (now / soon / later)

Leads are stored in:

```
leads_log.json
```

✅ Example saved entry

```json
{
  "timestamp": "2025-01-26T12:41:19+05:30",
  "name": "Rahul Sharma",
  "company": "TechHive",
  "email": "rahul@techhive.io",
  "role": "Product Manager",
  "use_case": "Internal automation workflows",
  "team_size": "10-20",
  "timeline": "soon",
  "notes": "Interested in pilot rollout"
}
```

---

🧾 End-of-Call Summary

The agent must detect closure cues like:

✅ “That’s all”
✅ “Thanks”
✅ “I’m done”

Then respond with:

✅ A brief spoken summary
✅ Confirmation
✅ Lead data saving

---

🧠 How the Agent Behaves

✅ FAQ Handling

Uses lookup tool → finds best entry via keyword match → replies using FAQ answer.

✅ Lead Collection Flow

Asks missing fields naturally — not interrogating.

✅ Conversation Focus Rules

❌ No technical deep dives
❌ No made-up pricing
✅ Keep discovery-oriented and friendly

---

📍 Where Changes Were Made

✅ Backend

`backend/src/agent.py`

Added:

✅ SDR persona prompt
✅ FAQ loader
✅ Keyword lookup helper
✅ lookup_faq_answer tool
✅ LeadEntry data model
✅ save_lead tool
✅ Lead JSON append logic

✅ Files Added

✅ `shared-data/day5_sdr_faq.json`
✅ `leads_log.json` (auto-generated)

✅ Voice Pipeline

User 🎤
→ Deepgram STT
→ Gemini reasoning
→ Murf Falcon TTS (Matthew recommended)
→ Audio 🔊

Silero VAD manages turn-taking.

---

🔧 Suggested Implementation Steps

✅ Step 1 — Pick Indian company & build FAQ
✅ Step 2 — Add FAQ file to shared-data
✅ Step 3 — Build SDR persona prompt
✅ Step 4 — Add FAQ lookup tool
✅ Step 5 — Add LeadEntry + save tool
✅ Step 6 — Track lead fields through conversation
✅ Step 7 — Detect conversation ending
✅ Step 8 — Save lead + speak summary
✅ Step 9 — Test full call flow

---

🧪 How to Test

✅ Ask product questions

“What does your platform do?”
“Is there a starter plan?”

✅ Provide lead info

“My name is Pratyush…”
“We are a fintech startup…”

✅ Trigger call ending

“Okay that’s all for now.”

Agent should:

✅ Summarize
✅ Save JSON
✅ End gracefully

---

🚀 Day 5 of #10DaysofAIVoiceAgents — I Built an SDR Voice Agent!

🎯 My agent can now:

✅ Answer FAQs using stored content
✅ Ask qualification questions politely
✅ Collect real lead data
✅ Detect end-of-conversation
✅ Generate summary
✅ Save leads to JSON

---

#MurfAI #VoiceAI #LiveKit #Gemini #BuildInPublic
#AIAgents #SalesAI #SDR #LeadGen #TTS #STT #GenAI
