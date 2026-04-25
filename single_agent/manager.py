from __future__ import annotations

import asyncio
from agents import Runner, gen_trace_id, trace
from agent import SingleTourOutput, single_tour_agent


class SingleTourManager:
    """
    Runs a single agent that handles the entire tour generation end-to-end.
    Same interface as multi_agent TourManager for easy eval comparison.
    """

    async def run(self, location: str, interests: list, duration: int) -> dict:
        trace_id = gen_trace_id()
        with trace("Single Agent Tour trace", trace_id=trace_id):

            words_per_minute = 150
            total_words = int(duration) * words_per_minute
            words_per_section = total_words // max(len(interests), 1)
            # Cap per-section words to avoid JSON truncation with single agent
            words_per_section = min(words_per_section, 200)

            # Build per-section instructions matching multi-agent runtime prompts
            section_instructions = {
                "Architecture": (
                    f"Architecture section (~{words_per_section} to {words_per_section + 20} words): "
                    "Focus on visual descriptions and interesting design details. Make it conversational "
                    "and include specific buildings and their unique features. Describe what visitors "
                    "should look for and why it matters."
                ),
                "History": (
                    f"History section (~{words_per_section} to {words_per_section + 20} words): "
                    "Focus on interesting stories and personal connections. Make it conversational and "
                    "include specific details that would be interesting to hear while walking. Include "
                    "specific locations and landmarks where possible."
                ),
                "Culture": (
                    f"Culture section (~{words_per_section} to {words_per_section + 20} words): "
                    "Focus on local traditions, arts, and community life. Make it conversational and "
                    "include specific cultural venues and events. Describe the atmosphere and significance "
                    "of cultural landmarks."
                ),
                "Culinary": (
                    f"Culinary section (~{words_per_section} to {words_per_section + 20} words): "
                    "Focus on local specialties, food history, and interesting stories about restaurants "
                    "and dishes. Make it conversational and include specific recommendations. Describe "
                    "the flavors and cultural significance of the food."
                ),
            }

            selected_instructions = "\n\n".join(
                section_instructions[i] for i in interests if i in section_instructions
            )

            prompt = (
                f"Location: {location}\n"
                f"Selected Interests: {', '.join(interests)}\n"
                f"Tour Duration: {duration} minutes\n"
                f"Total Target Words: {total_words}\n"
                f"Words Per Section: {words_per_section} to {words_per_section + 20}\n\n"
                f"Per-Section Instructions:\n{selected_instructions}\n\n"
                f"General Instructions:\n"
                f"- Use web search to get accurate, current, location-specific information\n"
                f"- No markdown, no headings, no links — natural speech only\n"
                f"- Use phrases like 'as we walk', 'look to your left', 'notice how' etc.\n"
                f"- Make it feel like a friendly guide walking alongside the visitor\n"
                f"- For sections NOT in selected interests, return empty string\n"
                f"- Introduction: ~{int(duration * 0.1 * 150)} words warm welcome\n"
                f"- Conclusion: ~{int(duration * 0.05 * 150)} words wrap-up"
            )

            result = await Runner.run(single_tour_agent, prompt)
            output: SingleTourOutput = result.final_output_as(SingleTourOutput)

        # Build the same structured dict as multi_agent TourManager
        # so the UI and evals work identically
        section_map = {
            "Architecture": output.architecture,
            "History": output.history,
            "Culture": output.culture,
            "Culinary": output.culinary,
        }

        sections = {}
        section_order = []
        for interest in interests:
            content = section_map.get(interest, "")
            if content and content.strip():
                sections[interest] = content
                section_order.append(interest)

        all_parts = [output.introduction] + [sections[k] for k in section_order] + [output.conclusion]
        full_text = "\n\n".join(p for p in all_parts if p.strip())

        return {
            "introduction": output.introduction,
            "conclusion": output.conclusion,
            "sections": sections,
            "section_order": section_order,
            "full_text": full_text,
        }
