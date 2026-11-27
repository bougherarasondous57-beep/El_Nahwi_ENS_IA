import time
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="النحوي الذكي", page_icon="📖")
st.title("النحوي الذكي 📖")

SYSTEM_INSTRUCTION = """
أنت «النحوي الذكي»، مساعد تعليمي متخصص في مادة النحو العربي والإعراب.
بيّن الموقع الإعرابي، والحالة، والعلامة، والسبب، باللغة العربية الفصحى السليمة والواضحة.
"""

secret_key = st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") else ""
input_key = st.text_input("أدخلي مفتاح Gemini API Key هنا:", type="password")
api_key = (input_key or secret_key or "").strip()

if not api_key:
    st.warning("يرجى إدخال مفتاح API للبدء.")
    st.stop()

client = genai.Client(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


def generate_nahwi_reply(prompt: str) -> str:
    models = ("gemini-3.8-flash", "gemini-3.5-flash-lite")
    retries = 3

    for model_name in models:
        for attempt in range(retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                    ),
                )
                if response and response.text:
                    return response.text
                return "لم يرد النموذج بنص واضح، يرجى إعادة المحاولة."
            except Exception as exc:
                err_text = str(exc)
                if "503" in err_text or "UNAVAILABLE" in err_text:
                    if attempt < retries - 1:
                        time.sleep(2 ** (attempt + 1))
                        continue
                    break
                return f"حدث خطأ أثناء الاتصال بالنموذج: {err_text}"

    return "النموذج مضغوط حالياً لكثرة الطلبات، يرجى المحاولة بعد قليل."


user_prompt = st.chat_input("...اكتبي جملة أو سؤالاً نحوياً هنا")

if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("جاري التحليل النحوي..."):
            reply = generate_nahwi_reply(user_prompt)
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
