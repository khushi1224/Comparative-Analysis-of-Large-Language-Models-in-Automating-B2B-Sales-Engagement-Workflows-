import os
import time
from dotenv import load_dotenv

load_dotenv()

# Attempt to import LLM libraries if available
try:
    import openai
except ImportError:
    openai = None

try:
    import anthropic
except ImportError:
    anthropic = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    from groq import Groq
except ImportError:
    Groq = None

def build_prompt(sender, role, industry, pain_points):
    return f"""You are an expert B2B sales development representative writing a cold outreach email.
    
Context:
- Your Company/Value Prop: {sender}
- Recipient Role: {role}
- Recipient Industry: {industry}
- Key Pain Points to Address: {pain_points}

Requirements:
1. Keep it under 150 words.
2. Maintain a professional, confident tone.
3. Personalize it for their role and industry.
4. End with a clear, low-friction Call to Action (CTA).
5. Do not use generic buzzwords or overly aggressive sales tactics.

Draft the email now:
"""

def generate_email_gpt4(prompt, use_mock=False):
    api_key = os.getenv("OPENAI_API_KEY")
    if use_mock or not api_key:
        time.sleep(1) # Simulate latency
        return "Hi [Name],\n\nI noticed your recent work in the retail sector and the specific challenges you face with data silos. At [Sender Company], we specialize in unified analytics platforms designed specifically for retail executives like yourself.\n\nOur solution directly integrates with your existing POS and inventory systems, providing real-time insights without the typical implementation headaches. This has helped companies in your space reduce reporting time by 40%.\n\nAre you open to a brief 10-minute chat next Tuesday to see if this aligns with your current Q3 objectives?\n\nBest,\n[Your Name]", True
        
    client = openai.OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=250,
            temperature=0.7
        )
        return response.choices[0].message.content.strip(), False
    except Exception as e:
        return f"Error: {str(e)}", False

def generate_email_claude3(prompt, use_mock=False):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if use_mock or not api_key:
        time.sleep(1)
        return "Hi [Name],\n\nAs a leader in the retail space, managing fragmented data streams is a constant challenge. [Sender Company] helps executives consolidate analytics into a single, actionable dashboard.\n\nWe recently helped a similar retail chain streamline their supply chain analytics, resulting in a 15% reduction in stockouts. Our platform connects directly to your current data warehouse, minimizing disruption to your team.\n\nWould you be opposed to a brief introductory call next week to explore how we could support your data strategy?\n\nRegards,\n[Your Name]", True
        
    client = anthropic.Anthropic(api_key=api_key)
    try:
        response = client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=250,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip(), False
    except Exception as e:
        return f"Error: {str(e)}", False

def generate_email_gemini(prompt, use_mock=False):
    api_key = os.getenv("GOOGLE_API_KEY")
    if use_mock or not api_key:
        time.sleep(1)
        return "Dear [Name],\n\nI hope this email finds you well. I am reaching out from [Sender Company] because we provide an advanced SaaS analytics platform tailored for the retail industry. I understand that retail executives frequently encounter difficulties with integrating disparate data sources.\n\nOur platform offers a comprehensive suite of tools that can seamlessly blend your data, offering actionable insights that drive revenue growth and operational efficiency.\n\nPlease let me know if you would be available for a 15-minute demonstration next Wednesday at 10 AM.\n\nSincerely,\n[Your Name]", True
        
    genai.configure(api_key=api_key)
    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        return response.text.strip(), False
    except Exception as e:
        return f"Error: {str(e)}", False

def generate_email_llama3(prompt, use_mock=False):
    api_key = os.getenv("GROQ_API_KEY")
    if use_mock or not api_key:
        time.sleep(0.5) # Llama via Groq is fast
        return "Hello [Name],\n\nAre you tired of struggling with data analytics in your retail business? [Sender Company] has the ultimate solution for you!\n\nWe provide the best analytics platform on the market, guaranteed to solve your pain points and increase your ROI significantly. Don't let your competitors get ahead of you.\n\nClick here to schedule a demo today!\n\nThanks,\n[Your Name]", True
        
    try:
        client = Groq(api_key=api_key)
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-8b-8192",
        )
        return chat_completion.choices[0].message.content.strip(), False
    except Exception as e:
        return f"Error: {str(e)}", False
