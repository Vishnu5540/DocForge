import streamlit as st

from docforge.core.contracts import Clean


def options(names, partial):
    columns = st.multiselect("Format these columns", names)
    trim = st.checkbox("Trim edges")
    collapse = st.checkbox("Collapse whitespace and trim")
    case = st.selectbox("Change case", ["", "Upper", "Lower", "Title"])
    conversion = st.selectbox(
        "Convert selected text", ["Keep original type", "Date", "Decimal text"]
    )
    date = (
        st.selectbox("Source date format", ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"])
        if conversion == "Date"
        else ""
    )
    decimal = (
        st.radio("Decimal mark • no thousands separators", [".", ","])
        if conversion == "Decimal text"
        else ""
    )
    blanks = st.checkbox("Remove fully blank rows")
    keys = st.multiselect(
        "Remove duplicates by these columns • missing keys stay", names
    )
    last = bool(keys) and st.radio("Keep occurrence", ["First", "Last"]) == "Last"
    return Clean(columns, trim, collapse, case, blanks, keys, last, date, decimal)
