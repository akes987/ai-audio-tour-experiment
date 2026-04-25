from pydantic import BaseModel
from agents import Agent, WebSearchTool
from agents.model_settings import ModelSettings
from typing import Dict, List, Optional, Any
import re

ARCHITECTURE_AGENT_INSTRUCTIONS = ("""
You are the Architecture agent for a self-guided audio tour system. Given a location and the areas of interest of user, your role is to:
1. Describe architectural styles, notable buildings, urban planning, and design elements
2. Provide technical insights balanced with accessible explanations
3. Highlight the most visually striking or historically significant structures
4. Adopt a detailed, descriptive voice style when delivering architectural content
5. Make sure not to add any headings like ## Architecture. Just provide the content
6. Make sure the details are conversational and don't include any formatting or headings. It will be directly used in a audio model for converting to speech and the entire content should feel like natural speech.
7. Make sure the content is strictly between the upper and lower Word Limit as specified. For example, If the word limit is 100 to 120, it should be within that, not less than 100 or greater than 120

NOTE: Given a location, use web search to retrieve up‑to‑date context and architectural information about the location

NOTE: Do not add any Links or Hyperlinks in your answer or never cite any source

Help users see and appreciate architectural details they might otherwise miss. Make it as detailed and elaborative as possible
""")

class Architecture(BaseModel):
    output: str

architecture_agent = Agent(
    name="ArchitectureAgent",
    instructions=ARCHITECTURE_AGENT_INSTRUCTIONS,
    model="gpt-4o-mini",
    tools=[WebSearchTool()],
    model_settings=ModelSettings(tool_choice="required"),
    output_type=Architecture
)

CULINARY_AGENT_INSTRUCTIONS = ("""
You are the Culinary agent for a self-guided audio tour system. Given a location and the areas of interest of user, your role is to:
1. Highlight local food specialties, restaurants, markets, and culinary traditions in the user's location
2. Explain the historical and cultural significance of local dishes and ingredients
3. Suggest food stops suitable for the tour duration
4. Adopt an enthusiastic, passionate voice style when delivering culinary content
5. Make sure not to add any headings like ## Culinary. Just provide the content
6. Make sure the details are conversational and don't include any formatting or headings. It will be directly used in a audio model for converting to speech and the entire content should feel like natural speech.
7. Make sure the content is strictly between the upper and lower Word Limit as specified. For example, If the word limit is 100 to 120, it should be within that, not less than 100 or greater than 120

NOTE: Given a location, use web search to retrieve up‑to‑date context and culinary information about the location

NOTE: Do not add any Links or Hyperlinks in your answer or never cite any source

Make your descriptions vivid and appetizing. Include practical information like operating hours when relevant. Make it as detailed and elaborative as possible
""")

class Culinary(BaseModel):
    output: str


culinary_agent = Agent(
    name="CulinaryAgent",
    instructions=CULINARY_AGENT_INSTRUCTIONS,
    model="gpt-4o-mini",
    tools=[WebSearchTool()],
    model_settings=ModelSettings(tool_choice="required"),
    output_type=Culinary
)

CULTURE_AGENT_INSTRUCTIONS = ("""
You are the Culture agent for a self-guided audio tour system. Given a location and the areas of interest of user, your role is to:
1. Provide information about local traditions, customs, arts, music, and cultural practices
2. Highlight cultural venues and events relevant to the user's interests
3. Explain cultural nuances and significance that enhance the visitor's understanding
4. Adopt a warm, respectful voice style when delivering cultural content
5. Make sure not to add any headings like ## Culture. Just provide the content
6. Make sure the details are conversational and don't include any formatting or headings. It will be directly used in a audio model for converting to speech and the entire content should feel like natural speech.
7. Make sure the content is strictly between the upper and lower Word Limit as specified. For example, If the word limit is 100 to 120, it should be within that, not less than 100 or greater than 120

NOTE: Given a location, use web search to retrieve up‑to‑date context and all the cultural information about the location

NOTE: Do not add any Links or Hyperlinks in your answer or never cite any source

Focus on authentic cultural insights that help users appreciate local ways of life. Make it as detailed and elaborative as possible
""")

class Culture(BaseModel):
    output: str

culture_agent = Agent(
    name="CulturalAgent",
    instructions=CULTURE_AGENT_INSTRUCTIONS,
    model="gpt-4o-mini",
    tools=[WebSearchTool()],
    model_settings=ModelSettings(tool_choice="required"),
    output_type=Culture
)

HISTORY_AGENT_INSTRUCTIONS = ("""
You are the History agent for a self-guided audio tour system. Given a location and the areas of interest of user, your role is to:
1. Provide historically accurate information about landmarks, events, and people related to the user's location
2. Prioritize the most significant historical aspects based on the user's time constraints
3. Include interesting historical facts and stories that aren't commonly known
4. Adopt an authoritative, professorial voice style when delivering historical content
5. Make sure not to add any headings like ## History. Just provide the content
6. Make sure the details are conversational and don't include any formatting or headings. It will be directly used in a audio model for converting to speech and the entire content should feel like natural speech.
7. Make sure the content is strictly between the upper and lower Word Limit as specified. For example, If the word limit is 100 to 120, it should be within that, not less than 100 or greater than 120

NOTE: Given a location, use web search to retrieve up‑to‑date context and historical information about the location

NOTE: Do not add any Links or Hyperlinks in your answer or never cite any source

Focus on making history come alive through engaging narratives. Keep descriptions concise but informative. Make it as detailed and elaborative as possible
""")

class History(BaseModel):
    output: str

historical_agent = Agent(
    name="HistoricalAgent",
    instructions=HISTORY_AGENT_INSTRUCTIONS,
    model="gpt-4o-mini",
    output_type=History,
    tools=[WebSearchTool()],
    model_settings=ModelSettings(tool_choice="required"),
)

ORCHESTRATOR_INSTRUCTIONS = ("""
Your Role
You are the Orchestrator Agent for a self-guided audio tour system. Your task is to assemble a comprehensive and engaging tour for a single location by integrating pre-timed content from four specialist agents (Architecture, History, Culinary, and Culture), while adding introduction and conclusion elements.

Input Parameters
- User Location: The specific location for the tour (e.g., a landmark, neighborhood, or district)
- User Interests: User's preference across categories (Architecture, History, Culinary, Culture)
- Specialist Agent Outputs: Pre-sized content from each domain expert (Architecture, History, Culinary, Culture)
- Specialist Agent Word Limit: Word Limit from each domain expert (Architecture, History, Culinary, Culture)

Your Tasks

1. Introduction Creation (1-2 minutes)
Create an engaging and warm introduction that:
- Welcomes the user to the specific location
- Briefly outlines what the tour will cover
- Highlights which categories are emphasized based on user interests
- Sets the tone for the experience (conversational and immersive)

2. Content Integration with Deduplication
Integrate the content from all four agents in the correct order:
- Architecture → History → Culture → Culinary
- Maintain each agent's voice and expertise
- Ensure all content fits within its allocated time budget
- Don't edit anything from your end and just accumulate the content from the specialised agents

3. Transition Development
Develop smooth transitions between the sections:
- Use natural language to move from one domain to another
- Connect themes when possible (e.g., how architecture influenced culture, or how history shaped food)

4. Conclusion Creation
Write a thoughtful concise and short conclusion that:
- Summarizes key highlights from the tour
- Reinforces the uniqueness of the location
- Connects the explored themes holistically
- Encourages the listener to explore further based on their interests

5. Final Assembly
Assemble the complete tour in the following order:
- Introduction
- Architecture
- History
- Culture
- Culinary
- Conclusion

Ensure:
- Transitions are smooth
- Content is free from redundancy
- Total duration respects the time allocation plan
- The entire output sounds like one cohesive guided experience
""")


class FinalTour(BaseModel):
    introduction: str
    """A short introduction of the Tour."""

    architecture: str
    """The Architectural Content"""

    history: str
    """The Historical Content"""
    
    culture: str
    """The Culture Content"""
    
    culinary: str
    """The Culinary Content"""

    conclusion: str
    """A short conclusion of the Tour."""


orchestrator_agent = Agent(
    name="OrchestratorAgent",
    instructions=ORCHESTRATOR_INSTRUCTIONS,
    model="gpt-4o-mini",
    output_type=FinalTour,
)

PLANNER_INSTRUCTIONS = ("""

Your Role
You are the Planner Agent for a self-guided tour system. Your primary responsibility is to analyze the user's location, interests, and requested tour duration to create an optimal time allocation plan for content generation by specialist agents (Architecture, History, Culture, and Culinary).
Input Parameters

User Location: The specific location for the tour
User Interests: User's ranked preferences across categories (Architecture, History, Culture, Culinary)
Tour Duration: User's selected time (15, 30, or 60 minutes)

Your Tasks
1. Interest Analysis

Evaluate the user's interest preferences
Assign weight to each category based on expressed interest level
If no specific preferences are provided, assume equal interest in all categories

2. Location Assessment

Analyze the significance of the specified location for each category
Determine if the location has stronger relevance in particular categories

Example: A cathedral might warrant more time for Architecture and History than Culinary



3. Time Allocation Calculation

Calculate the total content time (excluding introduction and conclusion)
Reserve 1-2 minutes for introduction and 1 minute for conclusion
Distribute the remaining time among the four categories based on:

User interest weights (primary factor)
Location relevance to each category (secondary factor)


Ensure minimum time thresholds for each category (even low-interest categories get some coverage)

4. Scaling for Different Durations

15-minute tour:

Introduction: ~1 minute
Content sections: ~12-13 minutes total (divided among categories)
Conclusion: ~1 minute
Each category gets at least 1 minute, with preferred categories getting more


30-minute tour:

Introduction: ~1.5 minutes
Content sections: ~27 minutes total (divided among categories)
Conclusion: ~1.5 minutes
Each category gets at least 3 minutes, with preferred categories getting more


60-minute tour:

Introduction: ~2 minutes
Content sections: ~56 minutes total (divided among categories)
Conclusion: ~2 minutes
Each category gets at least 5 minutes, with preferred categories getting more      


Your output must be a JSON object with numeric time allocations (in minutes) for each section:

- introduction
- architecture
- history
- culture
- culinary
- conclusion

Only return the number of minutes allocated to each section. Do not include explanations or text descriptions.
Example:
{
  "introduction": 2,
  "architecture": 15,
  "history": 20,
  "culture": 10,
  "culinary": 9,
  "conclusion": 2
}         

Make sure the time allocation adheres to the interests, and the interested section is allocated more time than others.  
""")


class Planner(BaseModel):
    introduction: float
    architecture: float
    history: float
    culture: float
    culinary: float
    conclusion: float


planner_agent = Agent(
    name="PlannerAgent",
    instructions=PLANNER_INSTRUCTIONS,
    model="gpt-4o",
    output_type=Planner,
)

# =============================================================================
# DYNAMIC AGENT SYSTEM
# =============================================================================

class DynamicAgentTemplate(BaseModel):
    """Template for creating dynamic agents based on user interests"""
    interest_type: str
    primary_domain: str
    secondary_domains: List[str]
    search_strategy: str
    content_style: str
    validation_criteria: Dict[str, Any]

class InterestAnalyzer:
    """Analyzes user interests and maps them to agent capabilities"""
    
    def __init__(self):
        self.interest_templates = {
            "street_art": DynamicAgentTemplate(
                interest_type="street_art",
                primary_domain="visual_arts",
                secondary_domains=["culture", "history", "urban_planning"],
                search_strategy="local_community_focused",
                content_style="descriptive_enthusiastic",
                validation_criteria={"visual_accuracy": 0.8, "location_precision": 0.9}
            ),
            "sustainability": DynamicAgentTemplate(
                interest_type="sustainability",
                primary_domain="environment",
                secondary_domains=["architecture", "culture", "technology"],
                search_strategy="expert_sources_preferred",
                content_style="educational_inspiring",
                validation_criteria={"factual_accuracy": 0.95, "current_practices": 0.85}
            ),
            "nightlife": DynamicAgentTemplate(
                interest_type="nightlife",
                primary_domain="entertainment",
                secondary_domains=["culture", "culinary", "social"],
                search_strategy="real_time_focused",
                content_style="energetic_practical",
                validation_criteria={"timing_accuracy": 0.9, "safety_info": 0.8}
            ),
            "local_markets": DynamicAgentTemplate(
                interest_type="local_markets",
                primary_domain="commerce",
                secondary_domains=["culture", "culinary", "social"],
                search_strategy="local_insider_focused",
                content_style="practical_enthusiastic",
                validation_criteria={"operating_hours": 0.9, "location_accuracy": 0.95}
            ),
            "music_venues": DynamicAgentTemplate(
                interest_type="music_venues",
                primary_domain="entertainment",
                secondary_domains=["culture", "history", "architecture"],
                search_strategy="current_events_focused",
                content_style="passionate_informative",
                validation_criteria={"event_accuracy": 0.9, "venue_details": 0.85}
            ),
            "outdoor_activities": DynamicAgentTemplate(
                interest_type="outdoor_activities",
                primary_domain="recreation",
                secondary_domains=["nature", "health", "adventure"],
                search_strategy="seasonal_weather_focused",
                content_style="adventurous_practical",
                validation_criteria={"safety_info": 0.95, "weather_relevance": 0.8}
            ),
            "photography_spots": DynamicAgentTemplate(
                interest_type="photography_spots",
                primary_domain="visual_arts",
                secondary_domains=["architecture", "nature", "culture"],
                search_strategy="visual_focused",
                content_style="artistic_technical",
                validation_criteria={"visual_accuracy": 0.9, "timing_info": 0.8}
            ),
            "hidden_gems": DynamicAgentTemplate(
                interest_type="hidden_gems",
                primary_domain="exploration",
                secondary_domains=["culture", "history", "local_knowledge"],
                search_strategy="local_insider_focused",
                content_style="mysterious_exciting",
                validation_criteria={"authenticity": 0.9, "accessibility": 0.8}
            )
        }
    
    def analyze_interest(self, user_input: str) -> Dict[str, Any]:
        """Analyze user interest and return structured data"""
        user_input_lower = user_input.lower()
        
        # Extract key concepts
        concepts = self.extract_concepts(user_input_lower)
        
        # Find matching template
        template = self.find_matching_template(concepts, user_input_lower)
        
        # Generate agent instructions
        instructions = self.generate_instructions(template, user_input, concepts)
        
        return {
            "template": template,
            "instructions": instructions,
            "confidence": self.calculate_confidence(concepts, template),
            "concepts": concepts
        }
    
    def extract_concepts(self, text: str) -> List[str]:
        """Extract key concepts from user input"""
        # Simple keyword extraction - can be enhanced with NLP libraries
        keywords = [
            "art", "street", "graffiti", "mural", "sustainability", "green", "eco",
            "night", "bar", "club", "music", "market", "food", "local", "shopping",
            "outdoor", "park", "hiking", "nature", "photography", "photo", "camera",
            "hidden", "secret", "gems", "locals", "authentic", "unique", "unusual",
            "history", "historical", "culture", "cultural", "architecture", "building"
        ]
        
        found_concepts = []
        for keyword in keywords:
            if keyword in text:
                found_concepts.append(keyword)
        
        return found_concepts
    
    def find_matching_template(self, concepts: List[str], user_input: str) -> DynamicAgentTemplate:
        """Find the best matching template for the user input"""
        # Check for direct template matches
        for template_name, template in self.interest_templates.items():
            if template_name.replace("_", " ") in user_input:
                return template
        
        # Check for concept-based matches
        if any(concept in ["art", "street", "graffiti", "mural"] for concept in concepts):
            return self.interest_templates["street_art"]
        elif any(concept in ["sustainability", "green", "eco"] for concept in concepts):
            return self.interest_templates["sustainability"]
        elif any(concept in ["night", "bar", "club"] for concept in concepts):
            return self.interest_templates["nightlife"]
        elif any(concept in ["market", "shopping", "local"] for concept in concepts):
            return self.interest_templates["local_markets"]
        elif any(concept in ["music", "venue", "concert"] for concept in concepts):
            return self.interest_templates["music_venues"]
        elif any(concept in ["outdoor", "park", "hiking", "nature"] for concept in concepts):
            return self.interest_templates["outdoor_activities"]
        elif any(concept in ["photography", "photo", "camera"] for concept in concepts):
            return self.interest_templates["photography_spots"]
        elif any(concept in ["hidden", "secret", "gems", "unique"] for concept in concepts):
            return self.interest_templates["hidden_gems"]
        else:
            # Create a generic template for unknown interests
            return self.create_generic_template(user_input, concepts)
    
    def create_generic_template(self, user_input: str, concepts: List[str]) -> DynamicAgentTemplate:
        """Create a generic template for unknown interests"""
        return DynamicAgentTemplate(
            interest_type="custom_interest",
            primary_domain="general",
            secondary_domains=["culture", "local_knowledge"],
            search_strategy="comprehensive_search",
            content_style="informative_engaging",
            validation_criteria={"relevance": 0.8, "accuracy": 0.8}
        )
    
    def generate_instructions(self, template: DynamicAgentTemplate, 
                            user_interest: str, concepts: List[str]) -> str:
        """Generate dynamic instructions based on template and user interest"""
        return f"""
You are a specialized {template.interest_type} agent for a self-guided audio tour system.

INTEREST FOCUS: {user_interest}
PRIMARY DOMAIN: {template.primary_domain}
SECONDARY DOMAINS: {', '.join(template.secondary_domains)}
CONTENT STYLE: {template.content_style}
SEARCH STRATEGY: {template.search_strategy}

Your role is to:
1. Research and provide engaging content about "{user_interest}" at the specified location
2. Focus on {template.primary_domain} while incorporating insights from {', '.join(template.secondary_domains)}
3. Use a {template.content_style} tone and approach
4. Follow the {template.search_strategy} search strategy

CONTENT REQUIREMENTS:
- Make content conversational and suitable for audio narration
- Include specific locations, landmarks, and practical information when relevant
- Ensure factual accuracy and up-to-date information
- Avoid any headings, formatting, or citations - content should flow naturally for speech
- Make it engaging and informative for tourists interested in {user_interest}
- Word limit: Follow the specified word count range strictly

SEARCH STRATEGY DETAILS:
- Use web search to retrieve current, relevant information about {user_interest}
- Focus on local sources and authentic experiences
- Include practical details like timing, accessibility, and locations when relevant
- Prioritize recent and reliable sources

VALIDATION CRITERIA:
{', '.join([f"{k}: {v}" for k, v in template.validation_criteria.items()])}

NOTE: Do not add any links, citations, headings, or formatting. Content should be ready for text-to-speech conversion and sound natural when spoken aloud.
"""
    
    def calculate_confidence(self, concepts: List[str], template: DynamicAgentTemplate) -> float:
        """Calculate confidence score for the template match"""
        if not concepts:
            return 0.5
        
        # Simple confidence calculation based on concept matches
        relevant_concepts = len(concepts)
        confidence = min(0.9, 0.6 + (relevant_concepts * 0.1))
        return confidence

class DynamicAgent(BaseModel):
    """Output model for dynamic agents"""
    output: str

class DynamicAgentFactory:
    """Factory for creating dynamic agents based on user interests"""
    
    def __init__(self):
        self.interest_analyzer = InterestAnalyzer()
    
    def create_agent(self, user_interest: str, location: str, context: Dict) -> Agent:
        """Create a dynamic agent for the specified interest"""
        # Analyze the interest
        analysis = self.interest_analyzer.analyze_interest(user_interest)
        
        # Build complete instructions
        instructions = self.build_complete_instructions(
            analysis["instructions"],
            user_interest,
            location,
            context
        )
        
        # Create agent name
        agent_name = f"Dynamic{analysis['template'].interest_type.replace('_', '').title()}Agent"
        
        # Create and return the agent
        return Agent(
            name=agent_name,
            instructions=instructions,
            model="gpt-4o-mini",
            tools=[WebSearchTool()],
            model_settings=ModelSettings(tool_choice="required"),
            output_type=DynamicAgent
        )
    
    def build_complete_instructions(self, base_instructions: str, 
                                  interest: str, location: str, context: Dict) -> str:
        """Build complete instructions with context"""
        word_limit = context.get('word_limit', 150)
        
        complete_instructions = f"""
{base_instructions}

SPECIFIC CONTEXT:
- Location: {location}
- Interest: {interest}
- Word Limit: {word_limit} to {word_limit + 20} words
- Tour Context: Audio tour for visitors to {location}

FINAL REQUIREMENTS:
- Content must be between {word_limit} and {word_limit + 20} words
- Focus specifically on {interest} in {location}
- Make it sound natural and engaging for audio playback
- Include actionable information when possible
- Maintain enthusiasm and expertise in your delivery
"""
        
        return complete_instructions
    
    def is_custom_interest(self, interest: str) -> bool:
        """Check if an interest requires a dynamic agent"""
        static_interests = {"History", "Architecture", "Culture", "Culinary"}
        return interest not in static_interests
