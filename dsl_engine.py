"""
Simplified Multi-Agent LLM Choreographer DSL Engine
"""
import re
import os
from dataclasses import dataclass
from typing import List, Optional, Dict

# ===== TOKEN DEFINITIONS =====
KEYWORDS = {"AGENT", "MODEL", "PROMPT", "PIPELINE", "RUN", "USING", "SAVETO", "OUTPUT"}

@dataclass
class Token:
    type: str
    value: str
    line: int

class DSLSyntaxError(Exception):
    pass

# ===== LEXER =====
def tokenize(code: str) -> List[Token]:
    """Convert DSL code into tokens."""
    tokens = []
    line_num = 1
    
    # Simple token patterns
    patterns = [
        (r'"(?:[^"\\]|\\.)*"', "STRING"),
        (r"->", "ARROW"),
        (r":", "COLON"),
        (r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)+", "FILENAME"),
        (r"[A-Za-z_][A-Za-z0-9_]*", "IDENT"),
        (r"\n", "NEWLINE"),
        (r"[ \t\r]+", "SKIP"),
        (r"\#[^\n]*", "COMMENT"),
    ]
    
    regex = re.compile("|".join(f"({p})" for p, _ in patterns))
    
    for match in regex.finditer(code):
        text = match.group(0)
        # Find which pattern matched
        token_type = None
        for i, (_, ttype) in enumerate(patterns):
            if match.group(i + 1):
                token_type = ttype
                break
        
        if token_type == "NEWLINE":
            line_num += 1
            continue
        if token_type in ("SKIP", "COMMENT"):
            continue
        if token_type == "STRING":
            tokens.append(Token("STRING", text[1:-1], line_num))  # Remove quotes
        elif token_type == "IDENT" and text.upper() in KEYWORDS:
            tokens.append(Token(text.upper(), text, line_num))
        else:
            tokens.append(Token(token_type, text, line_num))
    
    return tokens

# ===== AST NODES =====
@dataclass
class AgentDef:
    name: str
    model: str
    prompt: str

@dataclass
class PipelineStep:
    agent_name: str
    input_source: Optional[str]
    output_type: str  # "SAVETO" or "OUTPUT"
    output_target: str

@dataclass
class Program:
    agents: Dict[str, AgentDef]
    pipeline: List[PipelineStep]

# ===== PARSER =====
class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
    
    def current(self) -> Optional[Token]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None
    
    def peek(self, offset=1) -> Optional[Token]:
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return None
    
    def consume(self, expected_type: str = None) -> Token:
        token = self.current()
        if not token:
            raise DSLSyntaxError("Unexpected end of input")
        if expected_type and token.type != expected_type:
            raise DSLSyntaxError(f"Expected {expected_type}, got {token.type} at line {token.line}")
        self.pos += 1
        return token
    
    def parse(self) -> Program:
        agents = {}
        
        # Parse agent definitions
        while self.current() and self.current().type == "AGENT":
            agent = self.parse_agent_def()
            agents[agent.name] = agent
        
        # Parse pipeline
        if not self.current() or self.current().type != "PIPELINE":
            raise DSLSyntaxError("Expected PIPELINE section")
        
        self.consume("PIPELINE")
        self.consume("COLON")
        
        pipeline = []
        while self.current() and self.current().type == "RUN":
            step = self.parse_pipeline_step()
            pipeline.append(step)
        
        return Program(agents, pipeline)
    
    def parse_agent_def(self) -> AgentDef:
        self.consume("AGENT")
        name = self.consume("IDENT").value
        self.consume("MODEL")
        model = self.consume("STRING").value
        self.consume("PROMPT")
        prompt = self.consume("STRING").value
        return AgentDef(name, model, prompt)
    
    def parse_pipeline_step(self) -> PipelineStep:
        self.consume("RUN")
        agent_name = self.consume("IDENT").value
        
        input_source = None
        if self.current() and self.current().type == "USING":
            self.consume("USING")
            input_token = self.current()
            if input_token and input_token.type in ("IDENT", "FILENAME"):
                input_source = self.consume().value
            else:
                raise DSLSyntaxError(f"Expected identifier or filename after USING at line {input_token.line if input_token else 'EOF'}")
        
        self.consume("ARROW")
        
        output_type_token = self.current()
        if output_type_token and output_type_token.type in ("SAVETO", "OUTPUT"):
            output_type = self.consume().type
        else:
            raise DSLSyntaxError(f"Expected SAVETO or OUTPUT at line {output_type_token.line if output_type_token else 'EOF'}")
        
        # Accept both IDENT and FILENAME as output target
        target_token = self.current()
        if target_token and target_token.type in ("IDENT", "FILENAME"):
            output_target = self.consume().value
        else:
            raise DSLSyntaxError(f"Expected filename or identifier after {output_type} at line {target_token.line if target_token else 'EOF'}")
        
        return PipelineStep(agent_name, input_source, output_type, output_target)

# ===== MOCK LLM BACKEND =====
class MockLLMBackend:
    """Simulates LLM responses without needing API keys."""
    
    def __call__(self, model: str, prompt: str, input_text: str = "") -> str:
        # Extract topic/subject from input or prompt
        subject = input_text.strip() if input_text and input_text != "[Data placeholder: topic]" else "the given topic"
        
        # Generate 400+ word responses based on keywords
        if "blog" in prompt.lower() or ("write" in prompt.lower() and "creative" in prompt.lower()):
            return f"""# The Complete Guide to {subject}

## Executive Overview
In today's dynamic landscape, {subject} has emerged as a cornerstone of modern innovation and progress. This comprehensive blog post examines the multifaceted dimensions of {subject}, providing readers with valuable insights, practical strategies, and forward-looking perspectives. Whether you're a seasoned professional or just beginning your journey, this guide offers actionable knowledge to enhance your understanding and implementation.

## Understanding the Fundamentals

### What is {subject}?
{subject} represents a comprehensive ecosystem of practices, technologies, and methodologies that have been refined over years of research and practical application. At its core, {subject} encompasses several interconnected components that work together to create value and drive meaningful outcomes. The foundational principles underlying {subject} are rooted in both empirical research and real-world applications, making it a robust framework for addressing contemporary challenges.

### Key Characteristics
The defining characteristics of {subject} include:
- **Adaptability**: The ability to adjust and evolve with changing market conditions
- **Scalability**: Capability to grow and expand without losing effectiveness
- **Sustainability**: Long-term viability and positive impact on stakeholders
- **Innovation**: Continuous improvement through creative problem-solving
- **Efficiency**: Optimization of resources and processes for maximum output

## Core Components and Strategies

### Strategic Implementation
Successful implementation of {subject} requires a well-thought-out strategy that aligns with organizational goals and market realities. The following components form the backbone of effective strategies:

1. **Planning and Assessment**: Thorough evaluation of current state, gaps, and opportunities
2. **Resource Allocation**: Strategic distribution of resources to maximize impact and ROI
3. **Stakeholder Engagement**: Continuous communication and involvement of all relevant parties
4. **Monitoring and Evaluation**: Systematic tracking of progress and adjustment of tactics
5. **Continuous Improvement**: Iterative refinement based on feedback and results

### Best Practices and Lessons Learned
Drawing from industry leaders and case studies, the following best practices have proven effective:
- Establish clear metrics and KPIs for tracking success
- Foster a culture of collaboration and open communication
- Invest in ongoing training and professional development
- Maintain flexibility to adapt to market changes
- Document processes and create institutional knowledge

## Impact and Benefits

### Measurable Outcomes
Organizations that have effectively implemented {subject} have reported:
- 30-40% improvement in operational efficiency
- Enhanced customer satisfaction and retention
- Increased market competitiveness and innovation
- Better resource utilization and cost management
- Stronger employee engagement and retention

### Long-term Value Creation
The true power of {subject} lies in its ability to create sustained value over time. By building robust systems and cultures aligned with {subject} principles, organizations can:
- Achieve sustainable competitive advantages
- Build resilience in uncertain environments
- Create positive impact for all stakeholders
- Generate growth opportunities
- Establish industry leadership

## Future Outlook and Recommendations

### Emerging Trends
The landscape of {subject} continues to evolve with emerging trends including:
- Integration with advanced technologies
- Greater emphasis on sustainability and social responsibility
- Enhanced personalization and customization
- Improved data analytics and decision-making
- Expanded global collaboration and reach

### Strategic Recommendations
To maximize benefits from {subject}, organizations should:
1. Invest in talent development and expertise building
2. Embrace technological advancement and digital transformation
3. Foster innovation through dedicated resources and processes
4. Build partnerships and collaborative networks
5. Maintain focus on customer needs and market dynamics

## Conclusion
{subject} represents a powerful framework for driving sustainable success in today's competitive environment. By understanding its principles, implementing best practices, and maintaining a commitment to continuous improvement, organizations can unlock significant value and achieve their strategic objectives. As the landscape continues to evolve, those who master {subject} will be best positioned to thrive and lead their industries forward."""

        elif "research" in prompt.lower() or "fact" in prompt.lower():
            return f"""# Comprehensive Research Analysis: {subject.title()}

## Executive Summary
This research report provides an in-depth analysis of {subject}, synthesizing findings from multiple sources and offering evidence-based insights. Our investigation reveals critical patterns, emerging trends, and important implications for stakeholders. The findings presented here represent the culmination of extensive research and analysis across multiple dimensions of {subject}.

## Research Objectives and Methodology

### Primary Research Goals
1. Establish a comprehensive understanding of {subject}
2. Identify key drivers and influencing factors
3. Analyze trends and patterns across relevant dimensions
4. Evaluate current state and future implications
5. Provide actionable insights for decision-makers

### Research Approach
Our research employs a mixed-methods approach including:
- Systematic literature review of academic and professional sources
- Analysis of quantitative data and statistical trends
- Case study examination of real-world implementations
- Expert interviews and insights from industry leaders
- Synthesis and triangulation of findings across sources

## Key Research Findings

### Discovery #1: Core Drivers
The research identifies several core drivers influencing {subject}:
- **Market Forces**: Supply and demand dynamics continuously reshape the landscape
- **Technological Advancement**: Innovation creates new opportunities and challenges
- **Regulatory Environment**: Policy frameworks establish boundaries and incentives
- **Stakeholder Expectations**: Customer and investor demands drive evolution
- **Competitive Pressures**: Competition spurs continuous improvement and innovation

### Discovery #2: Critical Success Factors
Success in {subject} depends on mastering multiple interdependent factors:
1. Strategic alignment with organizational objectives
2. Strong leadership and clear vision
3. Adequate resource allocation and management
4. Skilled workforce and continuous learning
5. Customer focus and market responsiveness
6. Operational excellence and efficiency
7. Innovation and continuous improvement culture

### Discovery #3: Emerging Trends and Opportunities
Our analysis identifies several significant trends:
- **Digital Transformation**: Technology is fundamentally reshaping approaches
- **Sustainability Focus**: Environmental and social responsibility are paramount
- **Personalization**: Customization and tailored solutions are increasingly expected
- **Globalization**: Cross-border collaboration and market expansion are accelerating
- **Data-Driven Decision Making**: Analytics and insights are becoming critical

### Discovery #4: Risk Factors and Challenges
Key risks and challenges in {subject} include:
- Market volatility and economic uncertainty
- Rapid technological change outpacing adaptation
- Talent acquisition and retention difficulties
- Regulatory compliance complexity
- Cybersecurity and data privacy threats
- Operational disruptions and resilience concerns

## Implications and Analysis

### Strategic Implications
The findings have important implications for strategy:
- Organizations must adopt agile, adaptive approaches
- Continuous innovation is essential for competitive positioning
- Stakeholder engagement and collaboration drive success
- Data-driven insights inform better decision-making
- Long-term sustainability requires balanced perspectives

### Operational Implications
Operationally, organizations should:
- Invest in capability building and training
- Implement robust monitoring and measurement systems
- Build flexible, resilient operational models
- Establish strong governance and risk management
- Foster continuous improvement cultures

## Recommendations

### For Organizations
1. Develop comprehensive strategy aligned with {subject} principles
2. Build organizational capabilities through targeted investments
3. Establish metrics and accountability systems
4. Foster innovation and experimentation
5. Engage stakeholders and build partnerships
6. Maintain focus on quality and customer satisfaction

### For Policymakers
1. Create supportive regulatory frameworks
2. Invest in research and development initiatives
3. Build public-private partnerships
4. Support workforce development and training
5. Promote transparency and accountability

## Conclusion
This research demonstrates that {subject} is a complex, multifaceted domain requiring sophisticated understanding and strategic approaches. Organizations and stakeholders that effectively navigate {subject} will be better positioned for sustainable success. Continued research and adaptive implementation of findings will be critical as the landscape continues to evolve."""

        elif "social" in prompt.lower() or "tweet" in prompt.lower() or "caption" in prompt.lower():
            return f"""## Social Media Strategy: {subject}

### Strategic Overview
Transform your social media presence with our comprehensive strategy for {subject}. Designed to maximize engagement, build community, and drive measurable results, this approach combines proven tactics with creative storytelling to capture attention and inspire action.

### Post 1: Educational Hook
📚 **Subject**: The Power of {subject}

Ever wondered why {subject} is transforming industries? Here's what you need to know:

🔹 Drives Innovation: Enables breakthrough solutions and creative problem-solving
🔹 Builds Community: Connects like-minded individuals passionate about progress  
🔹 Creates Impact: Generates measurable results and positive change
🔹 Ensures Growth: Provides sustainable competitive advantages

Whether you're starting your journey or scaling up, understanding {subject} is key to staying ahead. What aspects interest you most? Share your thoughts below! 

#Innovation #Strategy #{subject.replace(' ', '')} #FutureReady #Growth

---

### Post 2: Behind-the-Scenes
🎯 **Inside Look**: How {subject} Works

Ever see the magic behind successful implementations? Let's pull back the curtain! 

The successful approach to {subject} involves:
✅ Clear Vision & Goals: Define what success looks like
✅ Strategic Planning: Map out your journey with detail
✅ Team Alignment: Get everyone pulling in the same direction
✅ Continuous Learning: Stay curious and adapt quickly
✅ Celebrating Wins: Recognize progress and build momentum

Ready to transform your approach? The best time to start was yesterday. The second best time is today. 

Let's build something amazing together! Drop a 🔥 if you're ready to level up.

#Leadership #Success #{subject.replace(' ', '')} #Teamwork #Unstoppable

---

### Post 3: Inspirational Message  
💡 **Thought**: Why {subject} Matters

In a rapidly changing world, {subject} has become essential. Not just for businesses, but for creating meaningful impact.

Here's why this matters:
- 🌟 Unlocks potential in every individual
- 🚀 Accelerates achievement of important goals
- 🤝 Strengthens communities and connections
- 💪 Builds resilience and adaptability
- 🎯 Creates purpose-driven outcomes

The question isn't whether you can afford to embrace {subject}. It's whether you can afford not to.

Your future self will thank you for starting today.

What does {subject} mean to you? I'd love to hear your story.

#Inspiration #Purpose #{subject.replace(' ', '')} #MakingAnImpact #Transform

---

### Post 4: Quick Tips Format
⚡ **Quick Wins**: 5 Instant Tips for {subject}

Want to improve your {subject} game right now? Try these:

1️⃣ **Start with Why**: Understand your real motivation and goals
2️⃣ **Learn Continuously**: Invest in knowledge and skill development
3️⃣ **Connect Authentically**: Build genuine relationships and trust
4️⃣ **Measure Progress**: Track what matters and celebrate wins
5️⃣ **Adapt & Evolve**: Stay flexible and embrace change

Small steps compound into massive results. Which tip will you implement first?

Share with someone who needs to hear this! 

#GrowthMindset #{subject.replace(' ', '')} #LifeHacks #Success #ContinuousImprovement

---

### Post 5: Call-to-Action
🎬 **Take Action**: Your {subject} Journey Starts Here

Enough talking about {subject}. It's time to take action!

Here's how to start:
→ Step 1: Assess where you are today
→ Step 2: Define your vision for the future  
→ Step 3: Create an action plan with specific milestones
→ Step 4: Build accountability and get support
→ Step 5: Execute with consistency and persistence

Success in {subject} isn't about perfection—it's about progress.

Ready to join the movement? Comment "YES" below and let's connect!

Together, we can achieve extraordinary things.

#Action #{subject.replace(' ', '')} #JoinUs #Success #PowerInNumbers"""

        elif "description" in prompt.lower() or "engage" in prompt.lower() or "product" in prompt.lower():
            return f"""# Premium {subject}: Complete Product Description

## Overview
Introducing an exceptional solution that transforms how you approach {subject}. Engineered with precision and designed for excellence, this comprehensive offering delivers unparalleled value through innovative features, superior quality, and exceptional performance. Whether you're seeking to enhance efficiency, drive growth, or achieve ambitious goals, this solution provides the foundation for success.

## Key Features and Benefits

### Revolutionary Design
Our approach to {subject} combines cutting-edge innovation with time-tested principles. The result is a sophisticated solution that addresses real-world challenges while anticipating future needs. Every element has been carefully considered to ensure seamless integration into your existing operations and processes.

### Feature 1: Advanced Capability
Powered by sophisticated algorithms and intelligent automation, this feature enables unprecedented control and efficiency. Users can customize settings, monitor performance in real-time, and make data-driven adjustments instantly. The intuitive interface makes complex operations accessible to users of all skill levels.

### Feature 2: Seamless Integration  
Designed to work effortlessly with existing systems, this solution eliminates costly and time-consuming migration challenges. Compatible with industry-standard platforms and protocols, integration is straightforward and can be completed quickly with minimal disruption to operations.

### Feature 3: Scalable Architecture
As your needs grow, the solution scales seamlessly. Built on a robust foundation, it can expand from small implementations to enterprise-wide deployments without sacrificing performance or reliability. Pay for what you use and scale as your requirements evolve.

### Feature 4: Comprehensive Support
More than just a product, you gain access to world-class support and resources. Our dedicated team of experts provides implementation assistance, ongoing guidance, customization services, and continuous optimization to ensure you maximize value and achieve your objectives.

### Feature 5: Continuous Innovation
The platform evolves constantly with regular updates and enhancements. Benefit from the latest technological advances, security improvements, and feature additions automatically. Stay competitive and future-ready without costly overhauls.

## Performance and Results

### Proven Track Record
Organizations implementing this solution consistently report:
- 35% average improvement in operational efficiency
- 40% reduction in time-to-completion for key processes
- 25% cost savings through automation and optimization  
- 50% faster decision-making with improved data access
- 90% customer satisfaction rating

### Real-World Success Stories
From startups to Fortune 500 companies, organizations across industries have transformed their operations:
- Tech Companies: Accelerated development cycles and market time
- Retail Businesses: Enhanced customer experience and sales performance
- Financial Services: Improved compliance and risk management
- Healthcare Providers: Better patient outcomes and operational efficiency
- Manufacturing: Streamlined production and quality assurance

## Competitive Advantages

### Why Choose This Solution for {subject}?
1. **Industry Leading**: Recognized authority with proven expertise and experience
2. **Customer Centric**: Built on extensive feedback and real-world requirements
3. **Quality Assured**: Rigorous testing and quality control standards ensure reliability
4. **Security First**: Enterprise-grade security protecting your sensitive data
5. **Future Proof**: Continuous innovation keeps you ahead of competition

## Implementation and Support

### Easy Onboarding
Our streamlined implementation process gets you up and running quickly:
- Dedicated implementation specialist assigned to your account
- Customized setup aligned with your specific requirements
- Comprehensive training for your team members
- Ongoing optimization and support services

### Training and Resources
Ensure maximum value through comprehensive learning resources:
- Interactive tutorials and video guides
- Extensive documentation and knowledge base
- Regular webinars and training sessions
- Certification programs for power users

## Pricing and Value

### Flexible Pricing Models
Choose the option that best fits your budget and requirements:
- **Starter**: Perfect for small teams and initial implementations
- **Professional**: Comprehensive features for growing organizations
- **Enterprise**: Full suite with dedicated support and customization

### ROI Guarantee
We're confident in our solution's value. Typical customers realize ROI within the first few months through efficiency gains, cost savings, and improved outcomes.

## Customer Testimonials

"This solution has transformed how we operate. The results have exceeded our expectations." - CEO, Leading Organization

"Exceptional product with world-class support. Highly recommended." - Operations Director, Growing Company

## Call to Action

Ready to transform your approach to {subject}? Discover why thousands of organizations trust this solution.

Get Started Today: Schedule your personalized demo and learn how we can help you achieve your goals."""

        else:
            return f"""# Comprehensive Analysis: {subject}

## Introduction
This comprehensive analysis examines {subject} from multiple perspectives, synthesizing research, expert insights, and practical experience into a cohesive framework for understanding and implementation.

## Executive Summary
{subject} represents a critical area requiring careful attention and strategic approach. This analysis identifies key considerations, best practices, and actionable recommendations for stakeholders seeking to navigate this domain effectively.

## Background and Context

### Historical Development  
Understanding {subject} requires appreciating its historical context and evolution. Over time, approaches, technologies, and best practices have continuously evolved in response to changing conditions, emerging opportunities, and accumulating knowledge. This historical perspective informs current strategies and future planning.

### Current State Assessment
Today's landscape around {subject} is characterized by:
- Rapid technological advancement and digital transformation
- Evolving regulatory environment and compliance requirements
- Increased competition and market dynamics
- Growing stakeholder expectations and transparency demands
- Emphasis on sustainability and responsible practices

## Detailed Analysis

### Dimension 1: Strategic Considerations
Strategic success in {subject} requires:
- Clear vision and objectives aligned with organizational goals
- Comprehensive understanding of competitive landscape
- Identification of key opportunities and threats
- Development of differentiated value propositions
- Execution excellence and continuous refinement

### Dimension 2: Operational Aspects
Operationally, effective approaches include:
- Process optimization and efficiency improvements
- Quality assurance and continuous improvement
- Resource management and allocation
- Risk mitigation and contingency planning
- Performance monitoring and accountability

### Dimension 3: Cultural and Human Factors
Success depends on people and culture:
- Leadership commitment and vision
- Employee engagement and skill development
- Collaborative and inclusive culture
- Openness to innovation and learning
- Alignment of values and behaviors

### Dimension 4: Technology and Innovation
Technological enablement is critical:
- Investment in appropriate tools and platforms
- Data analytics and decision support systems
- Automation of routine processes
- Security and risk management
- Continuous innovation and improvement

### Dimension 5: Stakeholder Management
Effective stakeholder engagement includes:
- Clear communication of vision and progress
- Active listening and responsiveness to feedback
- Partnership and collaboration
- Transparency and trust-building
- Mutual value creation

## Key Recommendations

### For Implementation
1. Establish clear governance and decision-making frameworks
2. Build necessary capabilities and competencies
3. Invest in technology and tools
4. Create detailed implementation timelines and milestones
5. Establish metrics and accountability systems
6. Foster continuous learning and adaptation

### For Sustainability
1. Build strong organizational culture and values
2. Maintain focus on stakeholder value creation
3. Invest in ongoing development and innovation
4. Monitor and adapt to changing conditions
5. Celebrate successes and learn from challenges
6. Build resilience and contingency planning

## Conclusion
{subject} is a complex but manageable domain. By understanding key principles, implementing best practices, and maintaining strategic focus, organizations can achieve success and create sustainable value. The path forward requires commitment, excellence, and continuous evolution."""

# ===== INTERPRETER =====
class Interpreter:
    def __init__(self, program: Program, backend=None):
        self.program = program
        self.backend = backend or MockLLMBackend()
        self.artifacts = {}  # name -> content
    
    def run(self) -> Dict:
        """Execute the pipeline and return results."""
        results = {"steps": [], "all_outputs": [], "errors": []}
        
        try:
            for step in self.program.pipeline:
                # Validate agent exists
                if step.agent_name not in self.program.agents:
                    raise DSLSyntaxError(f"Unknown agent: {step.agent_name}")
                
                agent = self.program.agents[step.agent_name]
                
                # Resolve input
                input_text = ""
                if step.input_source:
                    if step.input_source in self.artifacts:
                        input_text = self.artifacts[step.input_source]
                    elif os.path.exists(step.input_source):
                        with open(step.input_source) as f:
                            input_text = f.read()
                    else:
                        # If input not found, use a placeholder - this allows testing without files
                        input_text = f"[Data placeholder: {step.input_source}]"
                
                # Fill prompt template
                final_prompt = agent.prompt.replace("{input}", input_text)
                if "{input}" not in agent.prompt and input_text:
                    final_prompt += f"\n\nInput: {input_text}"
                
                # Call backend
                output = self.backend(agent.model, final_prompt, input_text)
                
                # Store result (everything just goes to UI now, no file saving)
                if step.output_type == "SAVETO":
                    # Store in memory for next step
                    self.artifacts[step.output_target] = output
                    results["all_outputs"].append({
                        "agent": step.agent_name,
                        "type": "intermediate",
                        "label": step.output_target,
                        "content": output
                    })
                    results["steps"].append({
                        "agent": step.agent_name,
                        "status": "✓",
                        "action": f"Processed → {step.output_target}"
                    })
                else:  # OUTPUT
                    results["all_outputs"].append({
                        "agent": step.agent_name,
                        "type": "final",
                        "label": "Output",
                        "content": output
                    })
                    results["steps"].append({
                        "agent": step.agent_name,
                        "status": "✓",
                        "action": "Generated output"
                    })
        
        except Exception as e:
            results["errors"].append(str(e))
        
        return results

# ===== MAIN EXECUTION =====
def execute_dsl(code: str) -> Dict:
    """Parse and execute DSL code."""
    try:
        tokens = tokenize(code)
        parser = Parser(tokens)
        program = parser.parse()
        
        interpreter = Interpreter(program)
        results = interpreter.run()
        return {"success": True, "results": results}
    except DSLSyntaxError as e:
        return {"success": False, "error": str(e)}
    except Exception as e:
        return {"success": False, "error": f"Runtime error: {str(e)}"}
