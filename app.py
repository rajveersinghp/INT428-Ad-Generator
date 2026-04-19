import streamlit as st
import google.generativeai as genai
import urllib.parse

# --- Configuration & Setup ---
st.set_page_config(page_title="AI Ad Campaign Generator", page_icon="📈", layout="wide")
st.title("📈 AI Advertising Campaign Generator")
st.markdown("Brainstorm marketing ideas, generate ad slogans, and create poster concepts.")

# Get API Key from user securely
api_key = st.sidebar.text_input("Enter your Gemini API Key:", type="password")
if api_key:
    genai.configure(api_key=api_key)

# Model Configuration Parameters
st.sidebar.header("Model Configuration")
temperature = st.sidebar.slider("Temperature (Creativity)", min_value=0.0, max_value=2.0, value=0.7, step=0.1)
top_p = st.sidebar.slider("Top-p (Nucleus Sampling)", min_value=0.0, max_value=1.0, value=0.9, step=0.05)

# Initialize session state for memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- System Prompt for Domain Constraint ---
SYSTEM_PROMPT = """You are an expert Chief Marketing Officer (CMO) and advertising specialist. 
Your primary domain is marketing, advertising, branding, and campaign strategy. 
You must constrain your responses to these domains. If a user asks about unrelated topics, politely decline and steer the conversation back to marketing."""

# --- Tabs for different functionalities ---
tab1, tab2 = st.tabs(["💬 Brainstorming Chatbot", "🎨 Campaign Assets (Slogans & Posters)"])

# --- TAB 1: Chatbot ---
with tab1:
    st.header("Marketing Brainstorming Assistant")
    
    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # Chat Input
    if prompt := st.chat_input("Ask for campaign ideas or branding strategies..."):
        if not api_key:
            st.warning("Please enter your Google Gemini API key in the sidebar first.")
            st.stop()
            
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        with st.chat_message("assistant"):
            try:
                # Configure the Gemini Model
                model = genai.GenerativeModel(
                    model_name="gemini-2.5-flash",
                    system_instruction=SYSTEM_PROMPT,
                    generation_config=genai.GenerationConfig(
                        temperature=temperature,
                        top_p=top_p,
                    )
                )
                
                # Format history for Gemini
                gemini_history = []
                for msg in st.session_state.messages[:-1]: # Exclude the current prompt
                    role = "model" if msg["role"] == "assistant" else "user"
                    gemini_history.append({"role": role, "parts": [msg["content"]]})
                
                # Start chat and send message
                chat = model.start_chat(history=gemini_history)
                response = chat.send_message(prompt)
                
                bot_reply = response.text
                st.markdown(bot_reply)
                st.session_state.messages.append({"role": "assistant", "content": bot_reply})
                
            except Exception as e:
                st.error(f"Error: {e}")

# --- TAB 2: Asset Generator ---
with tab2:
    st.header("Generate Campaign Assets")
    product_name = st.text_input("Product/Service Name:")
    target_audience = st.text_input("Target Audience:")
    key_benefit = st.text_input("Key Benefit or Value Proposition:")
    
    if st.button("Generate Slogans and Poster Concept"):
        if not api_key:
            st.warning("Please enter your Google Gemini API key in the sidebar first.")
            st.stop()
            
        if product_name and target_audience and key_benefit:
            with st.spinner("Generating assets..."):
                # 1. Generate Slogans (using Gemini)
                slogan_prompt = f"Create 5 catchy advertising slogans for a product called '{product_name}'. The target audience is '{target_audience}' and the key benefit is '{key_benefit}'."
                try:
                    slogan_model = genai.GenerativeModel(
                        model_name="gemini-2.5-flash",
                        system_instruction=SYSTEM_PROMPT,
                        generation_config=genai.GenerationConfig(temperature=0.8, top_p=0.9)
                    )
                    slogan_response = slogan_model.generate_content(slogan_prompt)
                    st.subheader("📝 Suggested Slogans")
                    st.write(slogan_response.text)
                    
                    # 2. Generate Poster (using free Pollinations API)
                    st.subheader("🖼️ Poster Generation")
                    image_description = f"A professional advertising poster for {product_name}, emphasizing {key_benefit}. Target audience: {target_audience}. High quality, marketing material."
                    
                    # URL encode the prompt for the image API
                    encoded_prompt = urllib.parse.quote(image_description)
                    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true"
                    
                    st.image(image_url, caption=f"Poster Concept for {product_name}")
                    
                except Exception as e:
                    st.error(f"Error generating assets: {e}")
        else:
            st.warning("Please fill in all the fields.")