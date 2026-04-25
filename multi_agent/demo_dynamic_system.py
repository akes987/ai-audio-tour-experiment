#!/usr/bin/env python3
"""
Demonstration of the Dynamic Agent System
Shows how the AI Audio Tour Agent can handle custom interests
"""

from agent import DynamicAgentFactory, InterestAnalyzer
from manager import TourManager
import json

def demo_dynamic_interests():
    """Demonstrate dynamic interest handling"""
    
    print("🎧 AI Audio Tour Agent - Dynamic Interest Demo")
    print("=" * 60)
    
    # Initialize components
    analyzer = InterestAnalyzer()
    factory = DynamicAgentFactory()
    manager = TourManager()
    
    print("\n📋 Available Pre-Built Templates:")
    print("-" * 40)
    templates = analyzer.interest_templates
    for name, template in templates.items():
        print(f"  • {name.replace('_', ' ').title()}")
        print(f"    Domain: {template.primary_domain}")
        print(f"    Style: {template.content_style}")
        print()
    
    print("\n🎯 Example: Mixed Interest Tour")
    print("-" * 40)
    
    # Example tour with mixed interests
    location = "San Francisco, California"
    duration = 30
    mixed_interests = [
        "History",           # Static agent
        "street art",        # Dynamic agent
        "Architecture",      # Static agent
        "sustainability",    # Dynamic agent
        "hidden gems"        # Dynamic agent
    ]
    
    print(f"📍 Location: {location}")
    print(f"⏱️  Duration: {duration} minutes")
    print(f"🎯 Interests: {', '.join(mixed_interests)}")
    print()
    
    # Show how interests are categorized
    static_agents = manager.get_static_agents()
    
    print("🔧 Interest Processing:")
    print("-" * 30)
    for interest in mixed_interests:
        if interest in static_agents:
            print(f"  ✅ {interest} → Static Agent")
        else:
            print(f"  🔄 {interest} → Dynamic Agent")
    print()
    
    # Show dynamic agent creation process
    print("🚀 Dynamic Agent Creation:")
    print("-" * 30)
    
    dynamic_interests = [i for i in mixed_interests if i not in static_agents]
    
    for interest in dynamic_interests:
        try:
            # Analyze interest
            analysis = analyzer.analyze_interest(interest)
            template = analysis['template']
            
            print(f"  🎯 {interest}:")
            print(f"    • Template: {template.interest_type}")
            print(f"    • Primary Domain: {template.primary_domain}")
            print(f"    • Secondary Domains: {', '.join(template.secondary_domains)}")
            print(f"    • Content Style: {template.content_style}")
            print(f"    • Search Strategy: {template.search_strategy}")
            print()
            
            # Create agent (without running to avoid API calls)
            agent = factory.create_agent(
                user_interest=interest,
                location=location,
                context={"word_limit": 150}
            )
            print(f"    ✅ Created agent: {agent.name}")
            print()
            
        except Exception as e:
            print(f"    ❌ Error: {str(e)}")
            print()
    
    print("💡 Key Benefits:")
    print("-" * 20)
    print("  • Unlimited interest categories")
    print("  • Intelligent content adaptation")
    print("  • Seamless integration with existing agents")
    print("  • Consistent audio tour experience")
    print("  • Extensible template system")
    print()
    
    print("🎉 The system can now handle any user interest!")
    print("   From 'street art' to 'quantum physics tours' - we've got you covered!")

if __name__ == "__main__":
    demo_dynamic_interests()
