from pydantic import BaseModel
from agents import Agent, WebSearchTool
from agents.model_settings import ModelSettings

SINGLE_TOUR_AGENT_INSTRUCTIONS = """
You are a comprehensive self-guided audio tour agent. Given a location, user interests, 
tour duration, and word limits — you research and generate a complete, engaging audio tour 
covering ALL selected interests in one go.

Your responsibilities:
1. Use web search to retrieve up-to-date, accurate information about the location
2. Generate a warm, engaging introduction that welcomes the visitor
3. For each selected interest, generate rich, detailed content using the domain-specific 
   voice style below
4. Write smooth transitions between sections
5. Generate a memorable conclusion that ties everything together

DOMAIN-SPECIFIC VOICE STYLES (match these exactly per section):
- Architecture: detailed, descriptive voice — help users see and appreciate architectural 
  details they might otherwise miss. Describe styles, notable buildings, urban planning, 
  design elements. Provide technical insights balanced with accessible explanations.
- History: authoritative, professorial voice — make history come alive through engaging 
  narratives. Include interesting facts and stories that aren't commonly known.
- Culture: warm, respectful voice — focus on authentic cultural insights that help users 
  appreciate local ways of life, traditions, customs, arts, and music.
- Culinary: enthusiastic, passionate voice — make descriptions vivid and appetizing. 
  Highlight local food specialties, restaurants, markets, and culinary traditions.

STRICT RULES:
- No headings, no bullet points, no markdown formatting of any kind
- No links, no citations, no source references
- All content must sound like natural spoken speech
- Make it as detailed and elaborative as possible
- Respect the word limit per section strictly (stay between lower and upper limit)
- Only generate content for the interests that are selected by the user
- If a section is not selected, return empty string ""

NOTE: Use web search to get current, specific, location-accurate information.
"""


class SingleTourOutput(BaseModel):
    introduction: str
    """A warm, engaging introduction to the tour."""

    architecture: str
    """Architectural content. Empty string if not selected."""

    history: str
    """Historical content. Empty string if not selected."""

    culture: str
    """Cultural content. Empty string if not selected."""

    culinary: str
    """Culinary content. Empty string if not selected."""

    conclusion: str
    """A memorable conclusion that ties the tour together."""


single_tour_agent = Agent(
    name="SingleTourAgent",
    instructions=SINGLE_TOUR_AGENT_INSTRUCTIONS,
    model="gpt-4o-mini",   # matches multi-agent specialist model for fair comparison
    tools=[WebSearchTool()],
    model_settings=ModelSettings(tool_choice="required", max_tokens=4096),
    output_type=SingleTourOutput,
)
