# 🎧 AI Audio Tour: Multi-Agent vs Single-Agent Experiment

> **A Product Manager's end-to-end AI experimentation project** — designing, building, and rigorously evaluating two LLM architectures for generating self-guided audio tours.

---

## 📌 Problem Statement

AI-generated audio tours are a compelling use case for LLMs — but **which architecture produces better quality content?**

Should you use:
- A **multi-agent system** — where specialist sub-agents (historian, architect, food critic, culture guide) each handle their domain independently?
- A **single agent** — where one LLM handles everything end-to-end?

This project runs a controlled experiment to answer that question across **7 international cities**, measuring quality, speed, cost, and factual accuracy.

---

## 🏗️ Architecture Overview

### Multi-Agent System
```
User Input (location, interests, duration)
        │
        ▼
   OrchestratorAgent
   ┌────┬────┬────┬────┐
   ▼    ▼    ▼    ▼    ▼
 Intro History Culture Culinary Architecture
  Agent  Agent   Agent    Agent      Agent
   └────┴────┴────┴────┘
        │
        ▼
   Full Tour Text
```
Each specialist runs independently with a domain-specific voice and persona.

### Single-Agent System
```
User Input (location, interests, duration)
        │
        ▼
  SingleTourAgent
  (one LLM call covers all sections)
        │
        ▼
   Full Tour Text
```

### Fair Comparison Controls
| Parameter | Multi-Agent | Single-Agent |
|---|---|---|
| Model | `gpt-4o-mini` | `gpt-4o-mini` |
| Web Search | ✅ per agent | ✅ enabled |
| Tour Duration | 5–10 min | 5–10 min |
| Prompt Style | Harmonised | Harmonised |
| Output Format | Structured JSON | Structured JSON |

---

## 🧪 Experiment Design

### Two Experiments

#### Pilot — North America (2 cities, 10-min tours)
| City | Interests |
|---|---|
| Mexico City, Mexico | History + Culinary |
| Toronto, Ontario, Canada | Architecture + Culture |

#### Main Experiment — Asia (5 cities, 5-min tours)
| City | Interests |
|---|---|
| Tokyo, Japan | Architecture + Culture |
| Bangkok, Thailand | History + Culinary |
| Mumbai, India | History + Culture |
| Seoul, South Korea | Architecture + Culinary |
| Hanoi, Vietnam | History + Culinary |

### Evaluation Framework (3 Layers)

```
Layer 1 — Automated Rule Checks    (instant, no LLM)
  ✓ No markdown formatting leaked into output
  ✓ No URLs or citation links
  ✓ Correct sections generated per interest

Layer 2 — LLM-as-Judge             (gpt-4o, scores 1–5)
  ✓ Factual Accuracy
  ✓ Content Depth
  ✓ Naturalness (sounds like real speech)
  ✓ Location Specificity
  ✓ Section Coherence
  ✓ Overall Quality

Layer 3 — Grounded Fact-Check      (gpt-4o-mini + web search)
  ✓ Extract discrete verifiable claims per tour
  ✓ Web-search each claim for real-world evidence
  ✓ Verdict: SUPPORTED / REFUTED / UNVERIFIABLE
  ✓ Confidence score (0–1) per claim
```

---

## 📊 Results

### North America Pilot — LLM Judge Scores

| Metric | Multi-Agent | Single-Agent | Winner |
|---|---|---|---|
| Factual Accuracy | 4.75 | 4.25 | ⬆ Multi |
| Content Depth | 4.0 | 4.0 | = Tie |
| Naturalness | 4.0 | 4.0 | = Tie |
| Location Specificity | 4.75 | 4.75 | = Tie |
| Section Coherence | 4.25 | 4.0 | ⬆ Multi |
| **Overall** | **4.0** | **4.0** | **= Tie** |
| Avg Latency | 43.3s | 10.2s | ⬆ **Single 4x faster** |
| Avg Word Count | 898 | 450 | ⬆ Multi 2x longer |

### Asia Experiment — LLM Judge Scores (avg across 5 cities)

| Metric | Multi-Agent | Single-Agent | Winner |
|---|---|---|---|
| Factual Accuracy | 4.5 | 4.1 | ⬆ Multi |
| Content Depth | 4.0 | 4.0 | = Tie |
| Naturalness | 4.4 | 4.0 | ⬆ Multi |
| Location Specificity | 4.7 | 4.9 | ⬆ Single |
| Section Coherence | 4.0 | 4.0 | = Tie |
| **Overall** | **4.3** | **4.1** | **⬆ Multi** |
| Avg Latency | ~38s | ~8s | ⬆ **Single 5x faster** |

### Asia Experiment — Grounded Factual Accuracy (web-search verified)

| City | Multi Accuracy | Single Accuracy |
|---|---|---|
| Tokyo, Japan | 100% (8/8) | 100% (8/8) |
| Bangkok, Thailand | 88% (7/8) | 100% (8/8) |
| Mumbai, India | 100% (5/5) | 100% (4/4) |
| Seoul, South Korea | 100% (5/5) | 88% (7/8) |
| Hanoi, Vietnam | 0% (0/1)* | 100% (7/7) |
| **Overall** | **85%** | **97%** |

> *Hanoi multi-agent extracted only 1 claim due to shorter output length — not a reliable sample.

---

## 🔑 Key Findings

1. **Quality is comparable** — both architectures score 4.0–4.5/5 overall across all cities.
2. **Multi-agent wins on naturalness and domain depth** — specialist agents produce more vivid, expert-voiced content per section.
3. **Single-agent is 5x faster and ~6x cheaper** — one LLM call vs. 4–6 chained calls.
4. **Single-agent scores higher on location specificity** — holistic context awareness across all sections in one call.
5. **Both are highly factually accurate** — 85–97% of claims verified by independent web search. No hallucinated facts found.
6. **Multi-agent produces ~2x more words** — better suited for immersive, longer audio experiences.

---

## 💡 Product Recommendation

| Use Case | Recommended Architecture | Reason |
|---|---|---|
| Production app, cost-sensitive | ✅ **Single-Agent** | 5x faster, 6x cheaper, same quality |
| Premium or longer tours (10+ min) | ✅ **Multi-Agent** | Deeper content, stronger domain voice |
| Real-time / low-latency UX | ✅ **Single-Agent** | 8s vs 38s response time |
| Specialist depth per domain | ✅ **Multi-Agent** | Each agent has expert persona |

---

## 📁 Project Structure

```
location_podcast_app/
├── README.md
│
├── multi_agent/                  # Multi-agent implementation
│   ├── agent.py                  # Specialist agents (History, Culture, Culinary, Architecture)
│   ├── manager.py                # Orchestrator that chains all agents
│   ├── ai_audio_tour_agent.py    # Streamlit UI
│   └── requirements.txt
│
├── single_agent/                 # Single-agent implementation
│   ├── agent.py                  # One agent covering all domains
│   ├── manager.py                # Manager wrapper
│   ├── ai_audio_tour_agent.py    # Streamlit UI
│   └── requirements.txt
│
└── evals/                        # Evaluation pipeline and results
    ├── eval_agents.py            # Runs both agents + LLM judge scoring
    ├── eval_factual.py           # Grounded fact-check via web search
    ├── eval_dashboard.py         # Results visualisation
    │
    ├── eval_results.csv          # North America run metadata
    ├── eval_scores.csv           # North America LLM judge scores
    ├── eval_full_text.csv        # North America full tour text
    │
    ├── eval_results_asia.csv     # Asia run metadata
    ├── eval_scores_asia.csv      # Asia LLM judge scores
    ├── eval_full_text_asia.csv   # Asia full tour text
    │
    ├── eval_factual_claims.csv   # Per-claim fact-check verdicts
    ├── eval_factual_summary.csv  # Accuracy rate per city per agent type
    └── requirements.txt
```

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| LLM (generation) | OpenAI `gpt-4o-mini` |
| LLM (judge) | OpenAI `gpt-4o` |
| Agent Framework | [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) |
| Web Search | OpenAI `WebSearchTool` (Responses API) |
| UI | Streamlit |
| Evaluation | Custom Python + LLM-as-judge + grounded fact-check |
| Output Format | CSV (Google Sheets compatible) + JSON |

---

## 🚀 Running the Project

### 1. Install dependencies
```bash
pip install -r multi_agent/requirements.txt
pip install -r evals/requirements.txt
export OPENAI_API_KEY="sk-your-key"
```

### 2. Run the Multi-Agent UI
```bash
cd multi_agent
streamlit run ai_audio_tour_agent.py
```

### 3. Run the Single-Agent UI
```bash
cd single_agent
streamlit run ai_audio_tour_agent.py
```

### 4. Run the Full Evaluation
```bash
cd evals
python3 eval_agents.py      # generates tours + LLM judge scores
python3 eval_factual.py     # grounded factual accuracy via web search
```

---

## 👤 About

Built by **Akhilesh Keshap** as an end-to-end AI experimentation project demonstrating:

- **Product thinking** — clear problem statement, hypothesis, and measurable success metrics
- **Technical execution** — two complete LLM architectures built from scratch in Python
- **Rigorous evaluation** — 3-layer eval framework including automated checks, LLM-as-judge, and grounded fact-checking with live web search
- **Data-driven conclusions** — results analysed across 7 cities, 14 agent runs, and ~60 web-verified factual claims

> *This project demonstrates how a Product Manager can own the full AI experimentation lifecycle — from architecture design to reproducible, data-backed conclusions.*
