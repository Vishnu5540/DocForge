import streamlit as st

from docforge.core.contracts import Compare


def options(names, partial):
    keys = st.multiselect("Match by one or more columns", names)
    trim = st.checkbox("Ignore outer whitespace")
    fold = st.checkbox("Ignore case")
    date = st.selectbox(
        "Interpret dates using", ["", "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
    )
    normalize = st.checkbox("Apply text and date rules to keys too")
    tolerance = st.text_input(
        "Absolute tolerance for numbers and numeric text • blank for exact"
    )
    return Compare(
        keys,
        trim,
        fold,
        normalize,
        tolerance,
        date,
        st.checkbox("Include unchanged rows"),
    )
