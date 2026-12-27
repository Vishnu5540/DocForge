import streamlit as st

from docforge.core.contracts import Combine


def options(names, partial):
    return Combine(
        st.checkbox("Union all columns • leave missing values blank"),
        partial,
        st.checkbox("Also export CSV • prefix formula-like text with an apostrophe"),
    )
