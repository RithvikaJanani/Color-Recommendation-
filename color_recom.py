import streamlit as st
import google.generativeai as genai
import matplotlib.pyplot as plt
import ast
import re
import os 

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

st.set_page_config(page_title="Color Branding Generator", layout="wide")
st.title("Gemini Color Branding Recommender")
st.subheader("Use this tool to generate a perfect color palette for your product branding.")
# Inputs
age = st.selectbox("Select Consumer Age Group", ['18-24', '25-34', '35-44', '45-60', '60+'])
income = st.selectbox("Select Consumer Income Level", ['low', 'medium', 'high'])
product = st.text_area("Product")
region = st.selectbox("Target Region", ['North America', 'Europe', 'Asia', 'Middle East', 'Africa', 'Latin America'])
text = st.text_area("More specifications (optional)")

# Helper function to extract colors ---
def extract_colors(text):
    try:
        match = re.search(r'\[(.*?)\]', text, re.DOTALL)
        if match:
            color_list = ast.literal_eval('[' + match.group(1) + ']')
            return [c for c in color_list if isinstance(c, str) and re.match(r'^#(?:[0-9a-fA-F]{6})$', c)]
    except:
        pass
    return None

# --- On button click ---
if st.button("Generate Colors and Preview Prompt"):
    with st.spinner("Crafting your branding palette..."):
        prompt = f"""
        You are a branding expert.
        Suggest 2 to 3 HEX color codes (like #FF5733) for a {product}.
        The target audience is aged {age}, has a {income} income level, and is located in {region}. 
        Consider color psychology, cultural preferences, and current trends.
        Give a mix of bold and muted colors that are not too similar to each other.
        Review other brands in the same category ({product}) and suggest colors that feel familiar but also unique.

        Color Psychology Guidelines:
        - Red stimulates appetite and creates excitement
        - Blue conveys trust but can suppress appetite
        - Green suggests health, freshness, and sustainability
        - Yellow creates happiness and stimulates appetite
        - Orange suggests value and enthusiasm
        - Brown creates comfort and reliability
        - Black suggests luxury and sophistication
        - White conveys purity and simplicity
        Do not use all of them—just the ones that fit.

        Output only HEX codes in a Python list.
        """
        if text:
            prompt += f"\nAdditional instructions: {text.strip()}"

        response = model.generate_content(prompt)
        raw_output = response.text
        colors = extract_colors(raw_output)

        if colors:
            st.subheader("Suggested Color Palette")
            st.markdown("#### Fine-tune the colors if needed:")
            adjusted_colors = []

            for i, color in enumerate(colors):
                new_color = st.color_picker(f"Adjust color {i+1}", color)
                adjusted_colors.append(new_color)

            # Show swatches
            st.markdown("#### Final Branding Palette")
            fig, ax = plt.subplots(figsize=(len(adjusted_colors) * 2, 2))
            for i, color in enumerate(adjusted_colors):
                ax.add_patch(plt.Rectangle((i, 0), 1, 1, color=color, ec='black', lw=1.5))
                ax.text(i + 0.5, 0.5, color.upper(), ha='center', va='center',
                        fontsize=12, fontweight='bold',
                        color='black' if color.lower() in ['#ffff00', '#ffffff'] else 'white')
            ax.set_xlim(0, len(adjusted_colors))
            ax.set_ylim(0, 1)
            ax.axis('off')
            st.pyplot(fig, use_container_width=True)
        else:
            st.error("❌ Could not parse the color response.")
            st.code(raw_output)
