"""
eval_agents.py
──────────────
Automated evaluation: Multi-Agent vs Single-Agent
Test cities: Mexico City (Mexico) & Toronto (Canada)

Outputs:
  - eval_results.json        raw results
  - eval_results.csv         for Google Sheets import
  - eval_scores.csv          LLM judge scores for Google Sheets
  - eval_full_text.csv       full tour text for reference
"""

import asyncio
import time
import json
import csv
import sys
import os
from dataclasses import dataclass, field, asdict
from typing import List, Dict
from datetime import datetime

# ── Path setup ────────────────────────────────────────────────────────────────
EVALS_DIR  = os.path.dirname(__file__)
MULTI_DIR  = os.path.join(EVALS_DIR, "../multi_agent")
SINGLE_DIR = os.path.join(EVALS_DIR, "../single_agent")
sys.path.insert(0, MULTI_DIR)
sys.path.insert(0, SINGLE_DIR)

from agents import Runner, set_default_openai_key, Agent
from pydantic import BaseModel

# ── Test Cases ────────────────────────────────────────────────────────────────
TEST_CASES = [
    {
        "id": "tc1",
        "location": "Tokyo, Japan",
        "interests": ["Architecture", "Culture"],
        "duration": 5,
    },
    {
        "id": "tc2",
        "location": "Bangkok, Thailand",
        "interests": ["History", "Culinary"],
        "duration": 5,
    },
    {
        "id": "tc3",
        "location": "Mumbai, India",
        "interests": ["History", "Culture"],
        "duration": 5,
    },
    {
        "id": "tc4",
        "location": "Seoul, South Korea",
        "interests": ["Architecture", "Culinary"],
        "duration": 5,
    },
    {
        "id": "tc5",
        "location": "Hanoi, Vietnam",
        "interests": ["History", "Culinary"],
        "duration": 5,
    },
]

# ── Result Container ──────────────────────────────────────────────────────────
@dataclass
class EvalResult:
    run_id: str
    test_id: str
    agent_type: str
    location: str
    interests: List[str]
    duration: int
    timestamp: str
    latency_seconds: float
    total_words: int
    word_counts: Dict[str, int]
    sections_generated: List[str]
    no_markdown_pass: bool
    no_links_pass: bool
    full_text: str
    scores: Dict = field(default_factory=dict)


# ── Automated Checks ──────────────────────────────────────────────────────────
def check_no_markdown(text: str) -> bool:
    return not any(b in text for b in ["##", "**", "- ", "* ", "\n#", "```"])

def check_no_links(text: str) -> bool:
    return "http" not in text and "www." not in text


# ── LLM Judge ─────────────────────────────────────────────────────────────────
class JudgeScores(BaseModel):
    factual_accuracy: float
    content_depth: float
    naturalness: float
    location_specificity: float
    section_coherence: float
    overall: float
    reasoning: str


async def score_with_llm_judge(result: EvalResult) -> Dict:
    judge = Agent(
        name="TourQualityJudge",
        instructions="""You are an expert evaluator of AI-generated audio tour content.
Score the tour strictly on each dimension from 1.0 to 5.0.

Scoring guide:
- factual_accuracy:     5=all facts verifiable & location-specific, 1=vague or incorrect
- content_depth:        5=rich details, stories, specific names/dates, 1=generic filler
- naturalness:          5=sounds like real speech, no formatting artefacts, 1=robotic/listy
- location_specificity: 5=ONLY makes sense for this exact city, 1=could be anywhere
- section_coherence:    5=each section has a clear expert voice & focus, 1=mixed/muddled
- overall:              holistic quality as a guided audio tour experience

Be critical. Score 3 = average. Reserve 4-5 for genuinely impressive output.""",
        model="gpt-4o",
        output_type=JudgeScores,
    )

    prompt = f"""Evaluate this audio tour:

Location: {result.location}
Interests: {', '.join(result.interests)}
Agent Type: {result.agent_type} ({"specialist agents per domain" if result.agent_type == "multi" else "single agent handles everything"})
Duration Target: {result.duration} min | Words Generated: {result.total_words}

--- TOUR CONTENT ---
{result.full_text[:4000]}
--- END ---

Score on all 6 dimensions. Be specific in your 2-3 sentence reasoning."""

    r = await Runner.run(judge, prompt)
    s = r.final_output_as(JudgeScores)
    return {
        "factual_accuracy":     s.factual_accuracy,
        "content_depth":        s.content_depth,
        "naturalness":          s.naturalness,
        "location_specificity": s.location_specificity,
        "section_coherence":    s.section_coherence,
        "overall":              s.overall,
        "reasoning":            s.reasoning,
    }


# ── Run Multi-Agent ───────────────────────────────────────────────────────────
async def run_multi_agent(tc: dict) -> EvalResult:
    import importlib.util

    # Load agent.py first with a unique name to avoid conflicts with single_agent/agent.py
    agent_spec = importlib.util.spec_from_file_location(
        "multi_agent_module", os.path.join(MULTI_DIR, "agent.py")
    )
    agent_mod = importlib.util.module_from_spec(agent_spec)
    agent_spec.loader.exec_module(agent_mod)

    spec = importlib.util.spec_from_file_location(
        "multi_manager", os.path.join(MULTI_DIR, "manager.py")
    )
    mod = importlib.util.module_from_spec(spec)
    # Inject the correctly loaded agent module so manager.py finds it
    import sys as _sys
    _sys.modules["agent"] = agent_mod
    spec.loader.exec_module(mod)

    start = time.time()
    mgr = mod.TourManager()
    tour_data = await mgr.run(tc["location"], tc["interests"], tc["duration"])
    latency = round(time.time() - start, 2)

    sections  = tour_data.get("sections", {})
    full_text = tour_data.get("full_text", "")

    return EvalResult(
        run_id             = f"{tc['id']}_multi",
        test_id            = tc["id"],
        agent_type         = "multi",
        location           = tc["location"],
        interests          = tc["interests"],
        duration           = tc["duration"],
        timestamp          = datetime.now().isoformat(),
        latency_seconds    = latency,
        total_words        = len(full_text.split()),
        word_counts        = {k: len(v.split()) for k, v in sections.items()},
        sections_generated = list(sections.keys()),
        no_markdown_pass   = check_no_markdown(full_text),
        no_links_pass      = check_no_links(full_text),
        full_text          = full_text,
    )


# ── Run Single Agent ──────────────────────────────────────────────────────────
async def run_single_agent(tc: dict) -> EvalResult:
    import importlib.util
    import sys as _sys

    # Load single_agent/agent.py with unique name
    agent_spec = importlib.util.spec_from_file_location(
        "single_agent_module", os.path.join(SINGLE_DIR, "agent.py")
    )
    agent_mod = importlib.util.module_from_spec(agent_spec)
    agent_spec.loader.exec_module(agent_mod)

    spec = importlib.util.spec_from_file_location(
        "single_manager", os.path.join(SINGLE_DIR, "manager.py")
    )
    mod = importlib.util.module_from_spec(spec)
    _sys.modules["agent"] = agent_mod
    spec.loader.exec_module(mod)

    start = time.time()
    mgr = mod.SingleTourManager()
    tour_data = await mgr.run(tc["location"], tc["interests"], tc["duration"])
    latency = round(time.time() - start, 2)

    sections  = tour_data.get("sections", {})
    full_text = tour_data.get("full_text", "")

    return EvalResult(
        run_id             = f"{tc['id']}_single",
        test_id            = tc["id"],
        agent_type         = "single",
        location           = tc["location"],
        interests          = tc["interests"],
        duration           = tc["duration"],
        timestamp          = datetime.now().isoformat(),
        latency_seconds    = latency,
        total_words        = len(full_text.split()),
        word_counts        = {k: len(v.split()) for k, v in sections.items()},
        sections_generated = list(sections.keys()),
        no_markdown_pass   = check_no_markdown(full_text),
        no_links_pass      = check_no_links(full_text),
        full_text          = full_text,
    )


# ── Save CSVs ─────────────────────────────────────────────────────────────────
def save_csvs(results: List[EvalResult]):
    score_keys = ["factual_accuracy", "content_depth", "naturalness",
                  "location_specificity", "section_coherence", "overall"]

    # eval_results_asia.csv — metadata
    with open(os.path.join(EVALS_DIR, "eval_results_asia.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "test_id", "agent_type", "location", "interests",
                    "duration_min", "timestamp", "latency_seconds", "total_words",
                    "sections_generated", "no_markdown_pass", "no_links_pass"])
        for r in results:
            w.writerow([r.run_id, r.test_id, r.agent_type, r.location,
                        " | ".join(r.interests), r.duration, r.timestamp,
                        r.latency_seconds, r.total_words,
                        " | ".join(r.sections_generated),
                        r.no_markdown_pass, r.no_links_pass])

    # eval_scores_asia.csv — LLM judge scores
    with open(os.path.join(EVALS_DIR, "eval_scores_asia.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "test_id", "agent_type", "location",
                    "latency_seconds", "total_words"] + score_keys + ["reasoning"])
        for r in results:
            w.writerow([r.run_id, r.test_id, r.agent_type, r.location,
                        r.latency_seconds, r.total_words]
                       + [r.scores.get(k, "") for k in score_keys]
                       + [r.scores.get("reasoning", "")])

    # eval_full_text_asia.csv — full tour output
    with open(os.path.join(EVALS_DIR, "eval_full_text_asia.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run_id", "agent_type", "location", "full_text"])
        for r in results:
            w.writerow([r.run_id, r.agent_type, r.location, r.full_text])

    print(f"\n   📄 eval_results_asia.csv  → metadata per run")
    print(f"   📊 eval_scores_asia.csv   → LLM judge scores (import to Google Sheets)")
    print(f"   📝 eval_full_text_asia.csv → full tour text for manual review")


# ── Print Summary ─────────────────────────────────────────────────────────────
def print_summary(results: List[EvalResult]):
    multi  = [r for r in results if r.agent_type == "multi"]
    single = [r for r in results if r.agent_type == "single"]

    def avg(lst, key):
        vals = [r.scores.get(key, 0) for r in lst if r.scores]
        return round(sum(vals) / len(vals), 2) if vals else 0.0

    metrics = ["factual_accuracy", "content_depth", "naturalness",
               "location_specificity", "section_coherence", "overall"]

    print("\n" + "=" * 60)
    print("📊  EVAL SUMMARY — Asia Experiment (5 Cities)")
    print("=" * 60)
    print(f"{'Metric':<26} {'Multi-Agent':>14} {'Single-Agent':>14}")
    print("-" * 56)
    for m in metrics:
        winner = "⬆" if avg(multi, m) > avg(single, m) else ("⬇" if avg(multi, m) < avg(single, m) else "=")
        print(f"{m:<26} {avg(multi, m):>13} {avg(single, m):>13}  {winner}")
    print("-" * 56)
    avg_lat_m = round(sum(r.latency_seconds for r in multi)  / len(multi), 1)
    avg_lat_s = round(sum(r.latency_seconds for r in single) / len(single), 1)
    avg_wrd_m = round(sum(r.total_words     for r in multi)  / len(multi))
    avg_wrd_s = round(sum(r.total_words     for r in single) / len(single))
    lat_winner = "⬆" if avg_lat_m < avg_lat_s else "⬇"
    print(f"{'Avg Latency (seconds)':<26} {avg_lat_m:>13}s {avg_lat_s:>13}s  {lat_winner}")
    print(f"{'Avg Total Words':<26} {avg_wrd_m:>14} {avg_wrd_s:>14}")

    print("\n🧠  LLM Judge Reasoning:")
    for r in results:
        print(f"\n  [{r.run_id}] {r.location} — {r.agent_type.upper()}")
        print(f"  Overall: {r.scores.get('overall', 'N/A')}/5")
        print(f"  → {r.scores.get('reasoning', 'N/A')}")


# ── Main ──────────────────────────────────────────────────────────────────────
async def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌  OPENAI_API_KEY not set. Run:")
        print("    export OPENAI_API_KEY=sk-...")
        return

    set_default_openai_key(api_key)
    all_results: List[EvalResult] = []

    print("\n🚀  Eval: Multi-Agent vs Single-Agent — Asia Experiment")
    print(f"   Cities : Tokyo | Bangkok | Mumbai | Seoul | Hanoi")
    print(f"   Runs   : 5 cities × 2 agents = 10 runs + 10 LLM judge calls")
    print(f"   Budget : ~$0.06–0.10\n")

    for tc in TEST_CASES:
        print(f"━━━ {tc['id'].upper()}: {tc['location']} | interests: {tc['interests']} ━━━")

        multi = await run_multi_agent(tc)
        print(f"  ✅ Multi  done | {multi.latency_seconds}s | {multi.total_words} words")

        single = await run_single_agent(tc)
        print(f"  ✅ Single done | {single.latency_seconds}s | {single.total_words} words")

        print(f"  🧑‍⚖️  LLM judging multi...")
        multi.scores  = await score_with_llm_judge(multi)
        print(f"  🧑‍⚖️  LLM judging single...")
        single.scores = await score_with_llm_judge(single)

        print(f"  📌 Multi  score: {multi.scores['overall']}/5")
        print(f"  📌 Single score: {single.scores['overall']}/5\n")

        all_results.extend([multi, single])

    # Save all outputs
    print("💾  Saving outputs...")
    with open(os.path.join(EVALS_DIR, "eval_results_asia.json"), "w") as f:
        json.dump([asdict(r) for r in all_results], f, indent=2)
    print(f"   📦 eval_results_asia.json saved")
    save_csvs(all_results)

    print_summary(all_results)
    print("\n✅  Done! Import eval_scores_asia.csv into Google Sheets.")


if __name__ == "__main__":
    asyncio.run(main())
