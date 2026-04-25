"""
eval_factual.py
───────────────
Grounded factual accuracy evaluation for AI audio tour content.

Pipeline per tour:
  1. Read eval_full_text_asia.csv
  2. Extract factual claims (places, dates, landmarks, food facts) via LLM
  3. For each claim, retrieve evidence via web search
  4. Ask LLM judge: is the claim supported by the evidence?
  5. Save per-claim verdict with source, confidence, explanation
  6. Aggregate factual accuracy by agent type

Outputs:
  - eval_factual_claims.csv     one row per claim
  - eval_factual_summary.csv    aggregated accuracy by agent type & city
"""

import asyncio
import csv
import json
import os
import sys
import time
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

# ── Path setup ────────────────────────────────────────────────────────────────
EVALS_DIR  = os.path.dirname(os.path.abspath(__file__))
MULTI_DIR  = os.path.join(EVALS_DIR, "../multi_agent")
sys.path.insert(0, MULTI_DIR)

from agents import Agent, Runner, WebSearchTool, set_default_openai_key
from pydantic import BaseModel

# ── Config ────────────────────────────────────────────────────────────────────
INPUT_CSV   = os.path.join(EVALS_DIR, "eval_full_text_asia.csv")
CLAIMS_CSV  = os.path.join(EVALS_DIR, "eval_factual_claims.csv")
SUMMARY_CSV = os.path.join(EVALS_DIR, "eval_factual_summary.csv")

MAX_CLAIMS_PER_TOUR = 5   # reduced from 8 to cut cost; increase for deeper eval


# ══════════════════════════════════════════════════════════════════════════════
# STEP 1 — Data models
# ══════════════════════════════════════════════════════════════════════════════

class ExtractedClaims(BaseModel):
    claims: List[str]
    """
    List of discrete, verifiable factual claims extracted from the tour text.
    Each claim should be a single sentence containing a specific entity
    (place, date, person, landmark, food, measurement) that can be verified.
    """


class FactCheckVerdict(BaseModel):
    verdict: str
    """SUPPORTED, REFUTED, or UNVERIFIABLE"""

    confidence: float
    """0.0 to 1.0 — how confident the judge is in the verdict"""

    evidence_summary: str
    """1-2 sentences summarising what the web evidence says"""

    explanation: str
    """1-2 sentences explaining why the claim is supported, refuted, or unverifiable"""


@dataclass
class ClaimResult:
    run_id: str
    agent_type: str
    location: str
    claim: str
    verdict: str
    confidence: float
    evidence_summary: str
    explanation: str
    timestamp: str


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2 — Extract factual claims from tour text
# ══════════════════════════════════════════════════════════════════════════════

async def extract_claims(run_id: str, location: str, tour_text: str) -> List[str]:
    extractor = Agent(
        name="ClaimExtractor",
        instructions=f"""You are a precise fact extractor for audio tour content about {location}.

Your job: extract up to {MAX_CLAIMS_PER_TOUR} discrete, verifiable factual claims from the tour text.

RULES:
- Each claim must be a single sentence with a specific, checkable fact
- Focus on: dates, names, measurements, historical events, architectural details, 
  food origins, landmark descriptions, geographical facts
- Skip vague, subjective, or opinion-based statements
- Skip anything that cannot be verified (e.g. "you'll feel the energy")
- Prioritise claims with specific numbers, dates, names or measurements

GOOD examples:
  "The Senso-ji Temple was established in 645 AD."
  "The Tokyo Tower stands 333 meters tall."
  "Bun Cha was made famous internationally by Barack Obama's visit in 2016."

BAD examples (skip these):
  "Tokyo is a vibrant city."
  "The food is delicious."
  "You'll enjoy the tour."
""",
        model="gpt-4o-mini",   # cheaper than gpt-4o; sufficient for claim extraction
        output_type=ExtractedClaims,
    )

    result = await Runner.run(extractor, f"Extract factual claims from this tour:\n\n{tour_text[:2500]}")
    claims = result.final_output_as(ExtractedClaims).claims
    return claims[:MAX_CLAIMS_PER_TOUR]


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3+4 — Search evidence + judge each claim
# ══════════════════════════════════════════════════════════════════════════════

async def verify_claim(claim: str, location: str) -> FactCheckVerdict:
    judge = Agent(
        name="FactCheckJudge",
        instructions=f"""You are a rigorous fact-checker verifying claims about {location}.

For the given claim:
1. Use the web search tool to find reliable evidence (Wikipedia, official tourism sites, 
   reputable news sources, encyclopedias)
2. Based on what you find, return a structured verdict:
   - SUPPORTED: evidence clearly confirms the claim
   - REFUTED: evidence clearly contradicts the claim  
   - UNVERIFIABLE: insufficient reliable evidence found

Be strict:
- Partial matches should be UNVERIFIABLE, not SUPPORTED
- Only mark SUPPORTED if evidence directly confirms the specific detail
- Confidence 0.9+ = very clear evidence; 0.5-0.7 = some evidence; below 0.5 = weak
""",
        model="gpt-4o-mini",   # cheaper than gpt-4o; sufficient for fact-checking
        tools=[WebSearchTool(search_context_size="low")],  # low context = fewer tokens per search
        output_type=FactCheckVerdict,
    )

    prompt = f"""Fact-check this claim about {location}:

CLAIM: "{claim}"

Search for evidence and return your verdict."""

    result = await Runner.run(judge, prompt)
    return result.final_output_as(FactCheckVerdict)


# ══════════════════════════════════════════════════════════════════════════════
# STEP 5 — Process one tour
# ══════════════════════════════════════════════════════════════════════════════

async def process_tour(run_id: str, agent_type: str, location: str,
                        tour_text: str) -> List[ClaimResult]:
    print(f"\n  📖 [{run_id}] Extracting claims from {location} ({agent_type})...")
    claims = await extract_claims(run_id, location, tour_text)
    print(f"     → {len(claims)} claims extracted")

    results = []
    for i, claim in enumerate(claims, 1):
        print(f"     🔍 [{i}/{len(claims)}] Verifying: {claim[:80]}...")
        try:
            verdict = await verify_claim(claim, location)
            results.append(ClaimResult(
                run_id          = run_id,
                agent_type      = agent_type,
                location        = location,
                claim           = claim,
                verdict         = verdict.verdict,
                confidence      = round(verdict.confidence, 2),
                evidence_summary= verdict.evidence_summary,
                explanation     = verdict.explanation,
                timestamp       = datetime.now().isoformat(),
            ))
            icon = {"SUPPORTED": "✅", "REFUTED": "❌", "UNVERIFIABLE": "❓"}.get(verdict.verdict, "·")
            print(f"        {icon} {verdict.verdict} (conf: {verdict.confidence:.2f})")
        except Exception as e:
            print(f"        ⚠️  Error verifying claim: {e}")

    return results


# ══════════════════════════════════════════════════════════════════════════════
# STEP 6 — Save CSVs
# ══════════════════════════════════════════════════════════════════════════════

def save_claims_csv(all_claims: List[ClaimResult]):
    with open(CLAIMS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "run_id", "agent_type", "location", "claim",
            "verdict", "confidence", "evidence_summary", "explanation", "timestamp"
        ])
        for c in all_claims:
            w.writerow([
                c.run_id, c.agent_type, c.location, c.claim,
                c.verdict, c.confidence, c.evidence_summary, c.explanation, c.timestamp
            ])
    print(f"\n   📄 {CLAIMS_CSV}")


def save_summary_csv(all_claims: List[ClaimResult]):
    # Group by run_id
    runs = {}
    for c in all_claims:
        key = (c.run_id, c.agent_type, c.location)
        runs.setdefault(key, []).append(c)

    rows = []
    for (run_id, agent_type, location), claims in sorted(runs.items()):
        total      = len(claims)
        supported  = sum(1 for c in claims if c.verdict == "SUPPORTED")
        refuted    = sum(1 for c in claims if c.verdict == "REFUTED")
        unverifiabl= sum(1 for c in claims if c.verdict == "UNVERIFIABLE")
        accuracy   = round(supported / total, 2) if total else 0.0
        avg_conf   = round(sum(c.confidence for c in claims) / total, 2) if total else 0.0
        rows.append({
            "run_id":          run_id,
            "agent_type":      agent_type,
            "location":        location,
            "total_claims":    total,
            "supported":       supported,
            "refuted":         refuted,
            "unverifiable":    unverifiabl,
            "accuracy_rate":   accuracy,
            "avg_confidence":  avg_conf,
        })

    with open(SUMMARY_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"   📊 {SUMMARY_CSV}")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7 — Print aggregate summary
# ══════════════════════════════════════════════════════════════════════════════

def print_aggregate_summary(all_claims: List[ClaimResult]):
    for agent_type in ["multi", "single"]:
        claims = [c for c in all_claims if c.agent_type == agent_type]
        if not claims:
            continue
        total     = len(claims)
        supported = sum(1 for c in claims if c.verdict == "SUPPORTED")
        refuted   = sum(1 for c in claims if c.verdict == "REFUTED")
        unverif   = sum(1 for c in claims if c.verdict == "UNVERIFIABLE")
        accuracy  = round(supported / total * 100, 1)
        avg_conf  = round(sum(c.confidence for c in claims) / total, 2)
        print(f"\n  {agent_type.upper():8s} | {total:3d} claims | "
              f"✅ {supported} supported ({accuracy}%) | "
              f"❌ {refuted} refuted | "
              f"❓ {unverif} unverifiable | "
              f"avg conf: {avg_conf}")

    print("\n  Per city:")
    locations = sorted(set(c.location for c in all_claims))
    for loc in locations:
        for agent_type in ["multi", "single"]:
            claims = [c for c in all_claims if c.location == loc and c.agent_type == agent_type]
            if not claims:
                continue
            total    = len(claims)
            supported= sum(1 for c in claims if c.verdict == "SUPPORTED")
            accuracy = round(supported / total * 100, 1)
            print(f"    {loc:<28} {agent_type:7s} → {accuracy}% ({supported}/{total})")


# ══════════════════════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════════════════════

async def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌  OPENAI_API_KEY not set. Run:")
        print("    export OPENAI_API_KEY=sk-...")
        return

    set_default_openai_key(api_key)

    # Read tours
    tours = []
    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            tours.append(row)

    print(f"\n🔬  Grounded Factual Accuracy Eval")
    print(f"   Input  : {INPUT_CSV}")
    print(f"   Tours  : {len(tours)}")
    print(f"   Max claims per tour: {MAX_CLAIMS_PER_TOUR}")
    print(f"   Est. cost: ~${len(tours) * MAX_CLAIMS_PER_TOUR * 0.002:.2f} (gpt-4o-mini + web search)\n")

    all_claims: List[ClaimResult] = []

    for tour in tours:
        claims = await process_tour(
            run_id     = tour["run_id"],
            agent_type = tour["agent_type"],
            location   = tour["location"],
            tour_text  = tour["full_text"],
        )
        all_claims.extend(claims)

    print("\n💾  Saving outputs...")
    save_claims_csv(all_claims)
    save_summary_csv(all_claims)

    print("\n" + "=" * 65)
    print("📊  FACTUAL ACCURACY SUMMARY — Asia Experiment")
    print("=" * 65)
    print_aggregate_summary(all_claims)

    print("\n✅  Done! Import eval_factual_claims.csv and eval_factual_summary.csv into Google Sheets.")


if __name__ == "__main__":
    asyncio.run(main())
