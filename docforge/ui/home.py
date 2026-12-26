import streamlit as st

from .components import reset, workspace
from .registry import TOOLS


def home():
    st.caption("DOCFORGE   /   EXCEL & BUSINESS")
    tool = st.selectbox("Choose a workflow", ["Home", *TOOLS], on_change=reset)
    if tool == "Home":
        st.title("Make sense of your spreadsheets.")
        st.write("Combine, clean and compare tables without an account.")
        for name, (description, _) in TOOLS.items():
            with st.container(border=True):
                st.subheader(name)
                st.write(description)
        return
    description, options = TOOLS[tool]
    st.title(tool)
    st.write(description)
    workspace(tool, options)
