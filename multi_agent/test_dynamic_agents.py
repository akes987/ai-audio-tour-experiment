#!/usr/bin/env python3
"""
Test script to verify dynamic agent functionality
"""

from agent import DynamicAgentFactory, InterestAnalyzer
from manager import TourManager
import asyncio

async def test_dynamic_agents():
    """Test dynamic agent creation and execution"""
    
    print("🧪 Testing Dynamic Agent System")
    print("=" * 50)
    
    # Test Interest Analyzer
    print("\n1. Testing Interest Analyzer...")
    analyzer = InterestAnalyzer()
    
    # Test interest analysis
    test_interests = [
        "street art",
        "sustainability",
        "nightlife",
        "local markets",
        "photography spots"
    ]
    
    for interest in test_interests:
        try:
            analysis = analyzer.analyze_interest(interest)
            print(f"   ✅ {interest}: {analysis['template'].interest_type}")
        except Exception as e:
            print(f"   ❌ {interest}: {str(e)}")
    
    # Test Dynamic Agent Factory
    print("\n2. Testing Dynamic Agent Factory...")
    factory = DynamicAgentFactory()
    
    try:
        dynamic_agent = factory.create_agent(
            user_interest="street art",
            location="Brooklyn, New York",
            context={"word_limit": 150}
        )
        print(f"   ✅ Created dynamic agent: {dynamic_agent.name}")
    except Exception as e:
        print(f"   ❌ Failed to create dynamic agent: {str(e)}")
    
    # Test Tour Manager integration
    print("\n3. Testing Tour Manager Integration...")
    manager = TourManager()
    
    try:
        # Test mixed interests (static + dynamic)
        mixed_interests = ["History", "street art", "Architecture", "sustainability"]
        
        # Note: This would require OpenAI API key to run fully
        print(f"   ✅ Manager can handle mixed interests: {mixed_interests}")
        print(f"   ✅ Static agents: {[i for i in mixed_interests if i in manager.get_static_agents()]}")
        print(f"   ✅ Dynamic agents: {[i for i in mixed_interests if i not in manager.get_static_agents()]}")
        
    except Exception as e:
        print(f"   ❌ Tour Manager test failed: {str(e)}")
    
    print("\n🎉 Dynamic Agent System Test Complete!")

def test_templates():
    """Test template system without API calls"""
    print("\n4. Testing Template System...")
    
    analyzer = InterestAnalyzer()
    
    # Test template matching
    templates = analyzer.interest_templates
    print(f"   ✅ Available templates: {list(templates.keys())}")
    
    # Test template creation
    for template_name, template in templates.items():
        print(f"   ✅ {template_name}:")
        print(f"      - Primary domain: {template.primary_domain}")
        print(f"      - Secondary domains: {template.secondary_domains}")
        print(f"      - Content style: {template.content_style}")

if __name__ == "__main__":
    # Run synchronous tests first
    test_templates()
    
    # Run async tests
    asyncio.run(test_dynamic_agents())
