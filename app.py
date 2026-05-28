import streamlit as st
import importlib
from src.agent.universal import generate_and_run
from src.agent import schema as schema_mod
from src.mcp.observability import update_feedback
importlib.reload(schema_mod)

st.title("🔍 AI Database Query Agent (Universal)")

query = st.text_input("Enter your question:")

# debug / schema display
if st.sidebar.checkbox("Show schema (cached)"):
    s = schema_mod.introspect_schema()
    st.sidebar.json(s)

if st.button("Run") and query.strip():
    with st.spinner("Thinking with Universal SQL Agent..."):
        res = generate_and_run(query)
        if res.get("error"):
            err_text = str(res.get("error"))
            st.error("Universal agent failed: " + err_text)
            if "quota exceeded" in err_text.lower():
                st.warning(
                    "Gemini quota is exhausted. Wait a bit and retry, or switch to an API key/project with available quota."
                )
            st.json(res.get("logs"))
        else:
            st.subheader("Generated SQL")
            st.code(res["sql"])
            st.subheader("Params")
            st.json(res["params"])
            if "answer" in res:
                st.subheader("Answer")
                st.success(res["answer"])
            st.subheader("Results (first rows)")
            st.write(res["rows"])
            st.subheader("Logs")
            st.json(res["logs"])

        log_id = res.get("log_id")
        if log_id:
            st.caption(f"Log ID: {log_id}")
            c1, c2 = st.columns(2)
            if c1.button("👍 Mark Good", key=f"good_{log_id}"):
                ok = update_feedback(log_id, "good")
                if ok:
                    st.success("Feedback saved as good.")
                else:
                    st.error("Could not save feedback.")
            if c2.button("👎 Mark Bad", key=f"bad_{log_id}"):
                ok = update_feedback(log_id, "bad")
                if ok:
                    st.success("Feedback saved as bad.")
                else:
                    st.error("Could not save feedback.")
