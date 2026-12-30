
import streamlit as st
import json
import base64
import hashlib
import uuid
import difflib
from urllib.parse import quote, unquote
from datetime import datetime

st.set_page_config(
    page_title="DevDesk | Developer Toolkit",
    page_icon="🛠️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}
h1, h2, h3 {
    color: #f8fafc !important;
}
[data-testid="stSidebar"] {
    background: #111827;
}
.stButton button {
    border-radius: 9px;
    background: #6366f1;
    color: white;
    border: none;
    font-weight: 600;
}
.stTextArea textarea, .stTextInput input {
    background: #151d30;
    color: white;
    border: 1px solid #334155;
    border-radius: 8px;
}
.tool-card {
    background: #151d30;
    border: 1px solid #293449;
    padding: 18px;
    border-radius: 14px;
    margin-bottom: 12px;
}
.small {
    color: #94a3b8;
}
</style>
""", unsafe_allow_html=True)

st.title("🛠️ DevDesk")
st.markdown("### Your everyday developer productivity toolkit")
st.caption("Format • Encode • Decode • Hash • Compare • Generate")

tools = [
    "Dashboard",
    "JSON Formatter",
    "Base64 Converter",
    "URL Encoder / Decoder",
    "Hash Generator",
    "Text Comparator",
    "UUID Generator"
]

if "history" not in st.session_state:
    st.session_state.history = []

if "uuid_list" not in st.session_state:
    st.session_state.uuid_list = []

def record(tool, result):
    st.session_state.history.insert(0, {
        "tool": tool,
        "time": datetime.now().strftime("%H:%M:%S"),
        "result": str(result)[:100]
    })

with st.sidebar:
    st.markdown("## 🛠️ DevDesk")
    st.caption("Developer workspace")
    page = st.radio("NAVIGATION", tools)
    st.divider()
    st.markdown("**Quick Stats**")
    st.metric("Operations performed", len(st.session_state.history))
    st.metric("UUIDs generated", len(st.session_state.uuid_list))
    st.caption("Built for developers 💻")

if page == "Dashboard":
    st.title("Welcome to DevDesk 👋")
    st.write("Everything you need for quick developer tasks, in one place.")

    c1, c2, c3 = st.columns(3)
    c1.metric("Available Tools", "6")
    c2.metric("Operations", len(st.session_state.history))
    c3.metric("UUIDs Created", len(st.session_state.uuid_list))

    st.markdown("## Explore your toolkit")
    cards = [
        ("📋 JSON Formatter", "Format and validate JSON data."),
        ("🔐 Base64 Converter", "Encode and decode Base64 strings."),
        ("🔗 URL Converter", "Encode and decode URL text."),
        ("#️⃣ Hash Generator", "Generate SHA-256 and SHA-512 hashes."),
        ("🔍 Text Comparator", "Compare two text files or snippets."),
        ("🆔 UUID Generator", "Create unique identifiers instantly.")
    ]

    cols = st.columns(3)
    for i, (name, desc) in enumerate(cards):
        with cols[i % 3]:
            st.markdown(
                f'<div class="tool-card"><h4>{name}</h4>'
                f'<p class="small">{desc}</p></div>',
                unsafe_allow_html=True
            )

    st.markdown("## Recent activity")
    if st.session_state.history:
        st.dataframe(st.session_state.history, use_container_width=True)
    else:
        st.info("Your activity will appear here.")

elif page == "JSON Formatter":
    st.title("📋 JSON Formatter")
    st.write("Format, validate and minify JSON data.")

    raw = st.text_area(
        "Paste your JSON",
        height=240,
        placeholder='{"name":"DevDesk","version":1}'
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("✨ Format JSON", use_container_width=True):
            try:
                data = json.loads(raw)
                result = json.dumps(data, indent=4, ensure_ascii=False)
                st.session_state.json_result = result
                record("JSON Formatter", "Formatted successfully")
                st.success("Valid JSON!")
            except Exception as e:
                st.error(f"Invalid JSON: {e}")

    with col2:
        if st.button("Minify JSON", use_container_width=True):
            try:
                data = json.loads(raw)
                result = json.dumps(data, separators=(",", ":"))
                st.session_state.json_result = result
                record("JSON Formatter", "Minified successfully")
                st.success("JSON minified!")
            except Exception as e:
                st.error(f"Invalid JSON: {e}")

    if "json_result" in st.session_state:
        st.code(st.session_state.json_result, language="json")
        st.download_button(
            "⬇️ Download JSON",
            st.session_state.json_result,
            file_name="formatted.json",
            mime="application/json"
        )

elif page == "Base64 Converter":
    st.title("🔐 Base64 Converter")
    st.write("Convert text into Base64 or decode Base64 into text.")

    mode = st.radio("Choose operation", ["Encode", "Decode"], horizontal=True)
    value = st.text_area("Enter your text", height=180)

    if st.button("Convert", use_container_width=True):
        try:
            if mode == "Encode":
                result = base64.b64encode(value.encode("utf-8")).decode("utf-8")
            else:
                result = base64.b64decode(value, validate=True).decode("utf-8")

            st.success("Conversion successful!")
            st.code(result)
            record("Base64 Converter", mode + " completed")

            st.download_button(
                "Download result",
                result,
                file_name="base64_result.txt"
            )
        except Exception as e:
            st.error(f"Conversion failed: {e}")

elif page == "URL Encoder / Decoder":
    st.title("🔗 URL Encoder / Decoder")
    st.write("Safely encode or decode URL text.")

    mode = st.radio("Operation", ["Encode", "Decode"], horizontal=True)
    value = st.text_area("Enter URL or text", height=150)

    if st.button("Convert URL", use_container_width=True):
        try:
            result = quote(value, safe="") if mode == "Encode" else unquote(value)
            st.success("Done!")
            st.code(result)
            record("URL Converter", mode + " completed")
        except Exception as e:
            st.error(str(e))

elif page == "Hash Generator":
    st.title("#️⃣ Hash Generator")
    st.write("Generate secure hash digests from text.")

    value = st.text_area("Enter text to hash", height=160)
    algorithm = st.selectbox("Select algorithm", ["SHA-256", "SHA-512"])

    if st.button("Generate Hash", use_container_width=True):
        try:
            encoded = value.encode("utf-8")
            if algorithm == "SHA-256":
                result = hashlib.sha256(encoded).hexdigest()
            else:
                result = hashlib.sha512(encoded).hexdigest()

            st.success(f"{algorithm} generated!")
            st.code(result)
            record("Hash Generator", algorithm + " generated")
        except Exception as e:
            st.error(str(e))

elif page == "Text Comparator":
    st.title("🔍 Text Comparator")
    st.write("Compare two text snippets and view their differences.")

    col1, col2 = st.columns(2)

    with col1:
        text1 = st.text_area("Original text", height=220)

    with col2:
        text2 = st.text_area("Modified text", height=220)

    if st.button("Compare Text", use_container_width=True):
        if not text1 and not text2:
            st.warning("Enter text in at least one box.")
        else:
            diff = list(difflib.unified_diff(
                text1.splitlines(),
                text2.splitlines(),
                fromfile="Original",
                tofile="Modified",
                lineterm=""
            ))

            if diff:
                st.markdown("### Differences")
                st.code("\n".join(diff), language="diff")
            else:
                st.success("Both texts are identical!")

            record("Text Comparator", "Comparison completed")

elif page == "UUID Generator":
    st.title("🆔 UUID Generator")
    st.write("Generate unique UUID version 4 identifiers.")

    quantity = st.number_input(
        "Number of UUIDs",
        min_value=1,
        max_value=100,
        value=5
    )

    if st.button("Generate UUIDs", use_container_width=True):
        generated = [str(uuid.uuid4()) for _ in range(quantity)]
        st.session_state.uuid_list = generated + st.session_state.uuid_list
        st.success(f"{quantity} UUIDs generated!")
        record("UUID Generator", f"{quantity} UUIDs generated")

    if st.session_state.uuid_list:
        st.markdown("### Generated UUIDs")
        output = "\n".join(st.session_state.uuid_list)
        st.code(output)

        st.download_button(
            "⬇️ Download UUIDs",
            output,
            file_name="generated_uuids.txt"
        )

st.divider()
st.caption("DevDesk • Built with Python & Streamlit")
