# 🎧 Self-Guided AI Audio Tour Agent

A conversational voice agent system that generates immersive, self-guided audio tours based on the user’s **location**, **areas of interest**, and **tour duration**. Built on a multi-agent architecture using OpenAI Agents SDK, real-time information retrieval, and expressive TTS for natural speech output.

---

## 🚀 Features

### 🎙️ Multi-Agent Architecture

- **Orchestrator Agent**  
  Coordinates the overall tour flow, manages transitions, and assembles content from all expert agents.

- **History Agent**  
  Delivers insightful historical narratives with an authoritative voice.

- **Architecture Agent**  
  Highlights architectural details, styles, and design elements using a descriptive and technical tone.

- **Culture Agent**  
  Explores local customs, traditions, and artistic heritage with an enthusiastic voice.

- **Culinary Agent**  
  Describes iconic dishes and food culture in a passionate and engaging tone.

---

### 📍 Location-Aware Content Generation

- Dynamic content generation based on user-input **location**
- Real-time **web search integration** to fetch relevant, up-to-date details
- Personalized content delivery filtered by user **interest categories**

---

### ⏱️ Customizable Tour Duration

- Selectable tour length: **15, 30, or 60 minutes**
- Time allocations adapt to user interest weights and location relevance
- Ensures well-paced and proportioned narratives across sections

---

### 🔊 Expressive Speech Output

- High-quality audio generated using **Gpt-4o Mini Audio**

---

### 🤖 Dynamic Agent System

The AI Audio Tour Agent features an extensible dynamic agent architecture that can adapt to custom user interests beyond the default categories.

#### **Dynamic Agent Framework**

```python
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from agents import Agent, WebSearchTool
from agents.model_settings import ModelSettings

class DynamicAgentTemplate(BaseModel):
    """Base template for creating dynamic agents"""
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
            )
        }
    
    def analyze_interest(self, user_input: str) -> Dict[str, Any]:
        """Analyze user interest and return structured data"""
        # Extract key concepts using NLP
        concepts = self.extract_concepts(user_input)
        
        # Map to existing templates or create new one
        template = self.find_or_create_template(concepts)
        
        # Generate agent instructions
        instructions = self.generate_instructions(template, concepts)
        
        return {
            "template": template,
            "instructions": instructions,
            "confidence": self.calculate_confidence(concepts, template)
        }
    
    def extract_concepts(self, text: str) -> List[str]:
        """Extract key concepts from user input"""
        # Implementation would use NLP libraries
        pass
    
    def find_or_create_template(self, concepts: List[str]) -> DynamicAgentTemplate:
        """Find matching template or create new one"""
        # Check for exact matches
        for template_name, template in self.interest_templates.items():
            if any(concept in template_name for concept in concepts):
                return template
        
        # Create new template for novel interests
        return self.create_custom_template(concepts)
    
    def create_custom_template(self, concepts: List[str]) -> DynamicAgentTemplate:
        """Create a new template for novel interests"""
        # Analyze concepts to determine domains and strategies
        primary_domain = self.determine_primary_domain(concepts)
        secondary_domains = self.determine_secondary_domains(concepts)
        
        return DynamicAgentTemplate(
            interest_type="_".join(concepts),
            primary_domain=primary_domain,
            secondary_domains=secondary_domains,
            search_strategy=self.determine_search_strategy(concepts),
            content_style=self.determine_content_style(concepts),
            validation_criteria=self.determine_validation_criteria(concepts)
        )

class DynamicAgent(BaseModel):
    """Dynamically generated agent for specific interests"""
    output: str

class DynamicAgentFactory:
    """Factory for creating dynamic agents"""
    
    def __init__(self):
        self.interest_analyzer = InterestAnalyzer()
    
    def create_agent(self, user_interest: str, location: str, context: Dict) -> Agent:
        """Create a dynamic agent for the specified interest"""
        
        # Analyze the interest
        analysis = self.interest_analyzer.analyze_interest(user_interest)
        
        # Generate dynamic instructions
        instructions = self.build_instructions(
            analysis["template"], 
            user_interest, 
            location, 
            context
        )
        
        # Create the agent
        agent = Agent(
            name=f"Dynamic{analysis['template'].interest_type.title()}Agent",
            instructions=instructions,
            model="gpt-4o-mini",
            tools=[WebSearchTool()],
            model_settings=ModelSettings(tool_choice="required"),
            output_type=DynamicAgent
        )
        
        return agent
    
    def build_instructions(self, template: DynamicAgentTemplate, 
                         interest: str, location: str, context: Dict) -> str:
        """Build customized instructions for the dynamic agent"""
        
        base_instructions = f"""
You are a specialized {template.interest_type} agent for a self-guided audio tour system.

INTEREST FOCUS: {interest}
LOCATION: {location}
PRIMARY DOMAIN: {template.primary_domain}
SECONDARY DOMAINS: {', '.join(template.secondary_domains)}

Your role is to:
1. Research and provide engaging content about {interest} in {location}
2. Focus on {template.primary_domain} while incorporating insights from {', '.join(template.secondary_domains)}
3. Use a {template.content_style} tone and style
4. Follow {template.search_strategy} search strategy

CONTENT REQUIREMENTS:
- Make content conversational and suitable for audio narration
- Include specific locations, landmarks, and practical information
- Ensure factual accuracy with validation criteria: {template.validation_criteria}
- Avoid any headings or formatting - content should flow naturally for speech
- Word limit: {context.get('word_limit', 150)} - {context.get('word_limit', 150) + 20} words

SEARCH STRATEGY:
Use web search to retrieve up-to-date information about {interest} in {location}.
Focus on authoritative sources and local knowledge.

NOTE: Do not add any links, citations, or formatting. Content should be ready for text-to-speech conversion.
"""
        
        return base_instructions

class DynamicTourManager:
    """Enhanced tour manager with dynamic agent support"""
    
    def __init__(self):
        self.dynamic_factory = DynamicAgentFactory()
        self.static_agents = {
            "History": "historical_agent",
            "Architecture": "architecture_agent", 
            "Culture": "culture_agent",
            "Culinary": "culinary_agent"
        }
    
    async def process_interests(self, interests: List[str], location: str, 
                              duration: int) -> Dict[str, Any]:
        """Process both static and dynamic interests"""
        
        results = {}
        word_limit = self.calculate_word_limit(duration, len(interests))
        
        for interest in interests:
            if interest in self.static_agents:
                # Use existing static agent
                results[interest] = await self.run_static_agent(
                    self.static_agents[interest], location, word_limit
                )
            else:
                # Create and run dynamic agent
                dynamic_agent = self.dynamic_factory.create_agent(
                    interest, location, {"word_limit": word_limit}
                )
                results[interest] = await self.run_dynamic_agent(
                    dynamic_agent, interest, location, word_limit
                )
        
        return results
    
    def calculate_word_limit(self, duration: int, num_interests: int) -> int:
        """Calculate word limit per interest based on duration"""
        words_per_minute = 150
        total_words = duration * words_per_minute
        return total_words // num_interests
    
    async def run_dynamic_agent(self, agent: Agent, interest: str, 
                               location: str, word_limit: int) -> DynamicAgent:
        """Run a dynamic agent and return results"""
        from agents import Runner
        
        prompt = f"""
        Interest: {interest}
        Location: {location}
        Word Limit: {word_limit}
        
        Generate engaging audio tour content for this specific interest.
        """
        
        result = await Runner.run(agent, prompt)
        return result.final_output_as(DynamicAgent)
```

#### **Usage Example**

```python
# Initialize dynamic tour manager
dynamic_manager = DynamicTourManager()

# Process mixed interests (static + dynamic)
interests = ["History", "street_art", "sustainability", "local_markets"]
location = "Brooklyn, New York"
duration = 30

# Generate tour content
results = await dynamic_manager.process_interests(interests, location, duration)

# Results will contain both static and dynamic agent outputs
for interest, content in results.items():
    print(f"{interest}: {content.output}")
```

#### **Key Features**

- **Interest Analysis**: Natural language processing to understand custom interests
- **Template System**: Reusable templates for common interest patterns
- **Agent Factory**: Dynamic creation of specialized agents
- **Multi-Domain Support**: Agents can span multiple knowledge domains
- **Validation Framework**: Custom validation criteria for different interest types
- **Seamless Integration**: Works alongside existing static agents

---

### How to get Started?

1. Clone the GitHub repository

```bash
git clone https://github.com/Shubhamsaboo/awesome-llm-apps.git
cd ai_agent_tutorials/ai_audio_tour_agent
```
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```
3. Get your OpenAI API Key

- Sign up for an [OpenAI account](https://platform.openai.com/) (or the LLM provider of your choice) and obtain your API key.

4. Run the Streamlit App
```bash
streamlit run ai_audio_tour_agent.py
```

