import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="النحوي الذكي", page_icon="📖")
st.title("📖 النحوي الذكي")

system_instruction = """
أنت «النحوي الذكي»، مساعد تعليمي متخصص في مادة النحو العربي.
اشرح القواعد بوضوح، وأعرب الكلمات والجمل إعراباً تاماً ومفصلاً مع بيان النوع، الموقع الإعرابي، الحالة، العلامة، والسبب، باللغة العربية الفصحى السليمة.
"""

raw_key = st.secrets.get("GEMINI_API_KEY") or st.text_input(
    "أدخلي مفتاح Gemini API Key هنا:", type="password"
)
api_key = raw_key.strip() if raw_key else ""

if not api_key:
    st.warning("يرجى إدخال مفتاح API للبدء.")
    st.stop()

client = genai.Client(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("اكتبي جملة أو سؤالاً نحوياً هنا...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history = [
        types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[types.Part.from_text(text=m["content"])],
        )
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        with st.spinner("جاري التحليل..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                    ),
                )
                reply = response.text or "لم أتمكن من توليد رد."
            except Exception as e:
                reply = f"حدث خطأ أثناء الاتصال بالنموذج:\n\n`{e}`"
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
