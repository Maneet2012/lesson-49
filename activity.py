import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
import config
from config import GEMINI_API_KEY
# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)
# AI Teaching Assistant
def run_ai_learning():
    st.title("AI Teaching Assistant")
    st.write("Ask me anything about various subjects, and I will provide an insightful answer.")

    if "history_ata" not in st.session_state:
        st.session_state.history_ata = []

    col_clear, col_export = st.columns([1, 2])
    with col_clear:
        if st.button("Clear conversation", key="clear_ata"):
            st.session_state.history_ata = []

    with col_export:
        if st.session_state.history_ata:
            export_text = ""
            for idx, qa in enumerate(st.session_state.history_ata, start=1):
                export_text += f"Q{idx}: {qa['question']}\nA{idx}: {qa['answer']}\n\n"
            bio = BytesIO()
            bio.write(export_text.encode('utf-8'))
            bio.seek(0)
            st.download_button("Export Chat History", data=bio, file_name="AI_Teaching_Assistant_Conversation.txt", mime="text/plain")

    user_input = st.text_input("Enter your question here:", key="input_ata")
    if st.button("Ask", key="ask_ata"):
        if user_input.strip():
            with st.spinner("Generating AI response..."):
                response = generate_response(user_input.strip(), temperature=0.3)
            st.session_state.history_ata.append({"question": user_input.strip(), 'answer': response})
            st.rerun()
        else:
            st.warning("Please enter a question before clicking Ask.")

    st.markdown("### Conversation History")
    for idx, qa in enumerate(st.session_state.history_ata, start=1):
        st.markdown(f"**Q{idx}:** {qa['question']}")
        st.markdown(f"**A{idx}:** {qa['answer']}")


# Safe AI Image Generator
def run_safe_ai_image_generator():
    st.title("Safe AI Story Generator")
    st.write("Give the situtaion, and the AI will generate a safe, creative description or visual plan for it.")

    if "history_img" not in st.session_state:
        st.session_state.history_img = []

    col_clear, col_export = st.columns([1, 2])
    with col_clear:
        if st.button("Clear history", key="clear_img"):
            st.session_state.history_img = []

    with col_export:
        if st.session_state.history_img:
            export_text = ""
            for idx, entry in enumerate(st.session_state.history_img, start=1):
                export_text += f"Prompt {idx}: {entry['prompt']}\nAI Description {idx}: {entry['description']}\n\n"
            bio = BytesIO()
            bio.write(export_text.encode('utf-8'))
            bio.seek(0)
            st.download_button("Export Descriptions", data=bio, file_name="Safe_AI_Image_Descriptions.txt", mime="text/plain")

    st.markdown("### Prompt Input")
    user_prompt = st.text_area("Describe your desired scene:", placeholder="Example: A peaceful mountain village at sunset", height=100)

    if st.button("Generate Description", key="generate_image_desc"):
        if user_prompt.strip():
            with st.spinner("Generating safe AI story description..."):
                prompt = f"""As an AI focused on safe story generation, describe the following scene in a way that is appropriate, family-friendly, and vivid for creative uses such as storytelling, children's books, or educational illustrations.\n\nScene Description: {user_prompt.strip()}"""
                response = generate_response(prompt, temperature=0.4)
            st.session_state.history_img.insert(0, {"prompt": user_prompt.strip(), "description": response})
            st.rerun()
        else:
            st.warning("Please enter a scene description before generating.")

    if st.session_state.history_img:
        st.markdown("### Previous Generated Descriptions")
        for idx, entry in enumerate(st.session_state.history_img, start=1):
            st.markdown(f"**Prompt {idx}:** {entry['prompt']}")
            st.markdown(f"**AI Description {idx}:** {entry['description']}")


# Math Mastermind
def run_math_mastermind():
    st.title("Math Mastermind")
    st.write("Your Expert Mathematical Solver")
    if "history_mm" not in st.session_state:
        st.session_state.history_mm = []
    if "input_key_mm" not in st.session_state:
        st.session_state.input_key_mm = 0
    col_clear, col_export = st.columns([1, 2])
    with col_clear:
        if st.button("Clear conversation", key="clear_mm"):
            st.session_state.history_mm = []
            st.rerun()
    with col_export:
        if st.session_state.history_mm:
            export_text = ""
            for idx, qa in enumerate(st.session_state.history_mm, start=1):
                export_text += f"Q{idx}: {qa['question']}\nA{idx}: {qa['answer']}\n\n"
            bio = BytesIO()
            bio.write(export_text.encode('utf-8'))
            bio.seek(0)
            st.download_button("Export Math Solutions", data=bio, file_name="AI_Teaching_Math.txt", mime="text/plain")

    with st.form(key="math_form", clear_on_submit=True):
        user_input = st.text_area("Enter Your Math Problem Here:", height=100, placeholder="Example: Solve x^2 + 5x + 6 = 0", key=f"user_input_{st.session_state.input_key_mm}")
        col1, col2 = st.columns([3, 1])
        with col1:
            submitted = st.form_submit_button("Solve Problem", use_container_width=True)
        with col2:
            difficulty = st.selectbox("Level", ["Basic", "Intermediate", "Advanced"], index=1)

        if submitted and user_input.strip():
            enhanced_prompt = f"[{difficulty} Level] {user_input.strip()}"
            with st.spinner("Generating AI response..."):
                response = generate_math_response(enhanced_prompt, temperature=0.1)
            st.session_state.history_mm.insert(0, {"question": user_input.strip(), "answer": response, "difficulty": difficulty})
            st.session_state.input_key_mm += 1
            st.rerun()
        elif submitted and not user_input.strip():
            st.warning("Please enter a math problem before clicking Solve.")

    if st.session_state.history_mm:
        st.markdown("### Conversation History")
        for idx, qa in enumerate(st.session_state.history_mm, start=1):
            st.markdown(f"**Q{idx}:** {qa['question']}")
            st.markdown(f"**A{idx}:** {qa['answer']}")


# Generate Generic Response
def generate_response(prompt, temperature=0.3):
    try:
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=prompt)])]
        config_params = types.GenerateContentConfig(temperature=temperature)
        response = client.models.generate_content(model="gemini-2.0-flash", contents=contents, config=config_params)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"


# Generate Math Response
def generate_math_response(prompt, temperature=0.1):
    system_prompt = """
You are a Math Mastermind—an expert mathematics problem solver with exceptional abilities in:
- Algebra, Calculus, Geometry, Trigonometry
- Statistics, Probability, Linear Algebra
- Mathematical Proofs and Logic
- Applied mathematics and word problems

For every math problem:
1. Show clear step-by-step solutions
2. Explain the mathematical reasoning
3. Provide alternative solving methods when applicable
4. Verify your answer when possible

Always be precise, thorough, and educational in your mathematical explanations.
"""
    try:
        full_prompt = f"{system_prompt}\nMath problem: {prompt}"
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=full_prompt)])]
        config_params = types.GenerateContentConfig(temperature=temperature)
        response = client.models.generate_content(model="gemini-2.0-flash", contents=contents, config=config_params)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}"


# Main Selector
def main():
    st.sidebar.title("Choose AI Feature")
    option = st.sidebar.selectbox("", ["AI Teaching Assistant", "Math Mastermind", "Safe AI Image Generator"])
    if option.lower() == "ai teaching assistant":
        run_ai_learning()
    elif option.lower() == "math mastermind":
        run_math_mastermind()
    elif option.lower() == "safe ai image generator":
        run_safe_ai_image_generator()

if __name__ == "__main__":
    main()
