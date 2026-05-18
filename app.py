import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.database.operations import init_db, save_scenario, save_evaluation, get_analytics_data, get_scenarios
from src.services.llm_services import build_prompt, generate_email_gpt4, generate_email_claude3, generate_email_gemini, generate_email_llama3
import time

# Initialize Database
try:
    init_db()
except Exception as e:
    pass

st.set_page_config(page_title="B2B Sales LLM Comparator", layout="wide", page_icon="📊")

# Custom CSS for better UI and larger text
st.markdown("""
<style>
    /* Global font size increase */
    html, body, [class*="css"]  {
        font-size: 1.15rem !important;
    }
    /* Gradient headers */
    h1, h2, h3 {
        background: -webkit-linear-gradient(45deg, #4facfe, #00f2fe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    /* Enhance the st.info blocks (the generated emails) */
    div.stAlert > div {
        font-size: 1.15rem !important;
        line-height: 1.6 !important;
        background-color: rgba(0, 242, 254, 0.05);
        border: 1px solid rgba(0, 242, 254, 0.2);
        border-radius: 8px;
        padding: 15px;
    }
    /* Style buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 242, 254, 0.3);
        border-color: #00f2fe !important;
        color: #00f2fe !important;
    }
    /* Custom tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 4px 4px 0px 0px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

st.title("B2B Sales LLM Comparator Tool")
st.markdown("Compare GPT-4, Claude 3, Llama 3, and Gemini Pro for automated cold outreach.")

tab1, tab2, tab3, tab4 = st.tabs(["1. Scenario Setup", "2. Generation", "3. Human Evaluation", "4. Analytics"])

# Initialize session state for holding generated emails
if 'generated_emails' not in st.session_state:
    st.session_state['generated_emails'] = None
if 'current_scenario_id' not in st.session_state:
    st.session_state['current_scenario_id'] = None

with tab1:
    st.header("Define the Cold Outreach Scenario")
    col1, col2 = st.columns(2)
    
    with col1:
        sender_identity = st.text_input("Sender Identity & Value Prop", "SaaS Analytics Platform (Rapidise)")
        recipient_role = st.text_input("Recipient Role", "Retail Executive / VP of Operations")
    
    with col2:
        industry_context = st.text_input("Industry Context", "Retail and E-commerce")
        pain_points = st.text_area("Pain Points to Address", "Fragmented data silos, slow reporting cycles, supply chain inefficiencies.")
        
    use_mock = st.checkbox("Use Mock Responses (No API Keys Required)", value=True, help="Simulates model responses based on the paper's findings if you don't have API keys.")

    if st.button("Generate Emails across all LLMs", type="primary"):
        with st.spinner("Initializing models and generating responses..."):
            scenario_id = save_scenario(sender_identity, recipient_role, industry_context, pain_points)
            st.session_state['current_scenario_id'] = scenario_id
            
            prompt = build_prompt(sender_identity, recipient_role, industry_context, pain_points)
            
            gpt4_text, gpt4_mock = generate_email_gpt4(prompt, use_mock)
            claude3_text, claude3_mock = generate_email_claude3(prompt, use_mock)
            gemini_text, gemini_mock = generate_email_gemini(prompt, use_mock)
            llama3_text, llama3_mock = generate_email_llama3(prompt, use_mock)
            
            st.session_state['generated_emails'] = {
                'GPT-4': {'text': gpt4_text, 'is_mock': gpt4_mock},
                'Claude 3': {'text': claude3_text, 'is_mock': claude3_mock},
                'Gemini Pro': {'text': gemini_text, 'is_mock': gemini_mock},
                'Llama 3': {'text': llama3_text, 'is_mock': llama3_mock}
            }
        st.success("Generation complete! Proceed to the 'Generation' or 'Human Evaluation' tab.")

with tab2:
    st.header("Model Outputs")
    if st.session_state['generated_emails']:
        cols = st.columns(4)
        models = ['GPT-4', 'Claude 3', 'Gemini Pro', 'Llama 3']
        
        for i, model in enumerate(models):
            with cols[i]:
                data = st.session_state['generated_emails'][model]
                st.subheader(model)
                if data['is_mock']:
                    st.caption("⚠️ Using Mock API")
                st.info(data['text'])
                st.caption(f"Word Count: {len(data['text'].split())}")
    else:
        st.info("Please generate emails in the Scenario Setup tab first.")

with tab3:
    st.header("Human Rater Evaluation Rubric")
    st.markdown("Score each model from 1 (Poor) to 5 (Excellent) on the following dimensions.")
    
    if st.session_state['generated_emails']:
        eval_forms = {}
        cols = st.columns(4)
        models = ['GPT-4', 'Claude 3', 'Gemini Pro', 'Llama 3']
        
        for i, model in enumerate(models):
            with cols[i]:
                st.subheader(model)
                with st.form(key=f"form_{model}"):
                    tone = st.slider("1. Tone Appropriateness", 1, 5, 3, key=f"tone_{model}")
                    personalization = st.slider("2. Personalization Depth", 1, 5, 3, key=f"pers_{model}")
                    cta = st.slider("3. CTA Clarity", 1, 5, 3, key=f"cta_{model}")
                    relevance = st.slider("4. Role/Industry Relevance", 1, 5, 3, key=f"rel_{model}")
                    conciseness = st.slider("5. Conciseness", 1, 5, 3, key=f"conc_{model}")
                    
                    submit = st.form_submit_button(f"Save {model} Score")
                    if submit:
                        scores = {
                            'tone': tone, 'personalization': personalization,
                            'cta': cta, 'relevance': relevance, 'conciseness': conciseness
                        }
                        is_mock = st.session_state['generated_emails'][model]['is_mock']
                        email_text = st.session_state['generated_emails'][model]['text']
                        
                        save_evaluation(st.session_state['current_scenario_id'], model, email_text, scores, is_mock)
                        st.success(f"Scores saved for {model}!")
    else:
        st.info("Please generate emails in the Scenario Setup tab first.")

with tab4:
    st.header("Analytics & Findings")
    st.markdown("This tab aggregates historical evaluation data to reproduce the paper's findings.")
    
    if st.button("Refresh Data"):
        st.rerun()
        
    try:
        df = get_analytics_data()
        if not df.empty:
            st.dataframe(df)
            
            # Radar Chart
            st.subheader("Model Performance Radar")
            categories = ['Tone', 'Personalization', 'CTA', 'Relevance', 'Conciseness']
            
            fig = go.Figure()
            for index, row in df.iterrows():
                fig.add_trace(go.Scatterpolar(
                    r=[row['Tone'], row['Personalization'], row['CTA'], row['Relevance'], row['Conciseness']],
                    theta=categories,
                    fill='toself',
                    name=row['model_name']
                ))
            
            fig.update_layout(
                polar=dict(
                    radialaxis=dict(visible=True, range=[0, 5])
                ),
                showlegend=True
            )
            st.plotly_chart(fig, use_container_width=True)
            
        else:
            st.info("No evaluation data available yet. Please score some models in the Human Evaluation tab.")
    except Exception as e:
        st.error(f"Could not load analytics: {str(e)}")
