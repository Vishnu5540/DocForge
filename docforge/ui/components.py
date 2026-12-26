from dataclasses import replace

import streamlit as st

from docforge.core.contracts import Clean, Combine, Compare, Source
from docforge.core.errors import ValidationError
from docforge.core.jobs import run
from docforge.core.session import invalidate
from docforge.engines.tabular.schema import norm


def reset():
    state = st.session_state
    invalidate(state, None)
    for k in ("inspection", "review", "inputs"):
        state.pop(k, None)
    state.generation = state.get("generation", 0) + 1


def submit(files, specs, options, mode):
    try:
        with st.spinner(
            {
                "inspect": "Checking files…",
                "preview": "Reviewing rows…",
                "process": "Building and verifying exports…",
            }[mode]
        ):
            r = run([(f.name, f) for f in files], specs, options, mode)
    except ValidationError as exc:
        st.error(exc.code + " · " + str(exc))
        st.stop()
    if r.status in ("failed", "rejected"):
        for warning in r.warnings:
            st.text(warning)
        if r.preview:
            st.table(r.preview)
        st.stop()
    return r


def report(r):
    if r.status == "partial":
        st.warning("Partial batch. Review skipped files before using these rows.")
    for warning in r.warnings:
        st.text(warning)
    st.table([r.counts])
    if r.preview:
        st.table(r.preview)


def workspace(tool, options):
    state = st.session_state
    gen = state.get("generation", 0)
    multi = tool.startswith("Combine")
    pair = tool.startswith("Compare")
    st.button("Reset workspace", on_click=reset)
    st.subheader("1 · Add files")
    st.caption(
        "Uploads go to the server. Avoid sensitive records. XLSX up to 10 MiB, CSV up to 25 MiB. Total 50 MiB, 100 files, 100,000 rows and 2 million cells. Use values only. Exports contain new tables without original styles or charts."
    )
    st.download_button(
        "Example CSV",
        "ID,Team,Amount\n001, North ,12.50\n002,West,19.75\n",
        "sample.csv",
        on_click="ignore",
    )
    if pair:
        st.download_button(
            "Revised example CSV",
            "ID,Team,Amount\n002,West,20.00\n003,East,15.00\n",
            "revised.csv",
            on_click="ignore",
        )
    files = st.file_uploader(
        "Choose files in order • original then revised"
        if pair
        else "Choose spreadsheet files",
        type=["csv", "xlsx"],
        accept_multiple_files=True,
        key=f"upload{gen}",
    )
    if not files:
        invalidate(state, None)
        state.pop("inspection", None)
        state.pop("review", None)
        return
    if (
        len(files) > 100
        or sum(f.size for f in files) > 50 * 1024**2
        or (not multi and len(files) != (2 if pair else 1))
    ):
        st.warning(
            "Choose two files."
            if pair
            else "Reduce the batch."
            if multi
            else "Choose one file."
        )
        invalidate(state, None)
        return
    partial = multi and st.checkbox(
        "Skip unreadable files and include an issues report"
    )
    header = st.number_input("Header row", 1, 100, 1)
    sheet = st.text_input("Worksheet name • blank uses first sheet")
    delimiter = st.selectbox(
        "CSV separator",
        [",", ";", "\t", "|"],
        format_func=lambda x: "Tab" if x == "\t" else x,
    )
    encoding = st.selectbox("CSV encoding", ["utf-8-sig", "cp1252", "utf-16"])
    specs = [Source(sheet, header, delimiter, encoding)] * len(files)
    choices = {f"{i + 1} · {f.name}": i for i, f in enumerate(files)}
    for label in st.multiselect(
        "Override settings for individual files", list(choices)
    ):
        i = choices[label]
        with st.container(border=True):
            st.text(label)
            specs[i] = Source(
                st.text_input("Sheet", sheet, key=f"s{gen}-{i}"),
                st.number_input("Header", 1, 100, header, key=f"h{gen}-{i}"),
                st.selectbox("Separator", [",", ";", "\t", "|"], key=f"d{gen}-{i}"),
                st.selectbox(
                    "Encoding", ["utf-8-sig", "cp1252", "utf-16"], key=f"e{gen}-{i}"
                ),
            )
    identity = ([f.file_id for f in files], list(specs), partial)
    if state.get("inputs") != identity:
        invalidate(state, None)
        state.pop("inspection", None)
        state.pop("review", None)
        state.inputs = identity
    if st.button("Inspect files"):
        state.inspection = submit(
            files,
            specs,
            Combine(partial=partial) if multi else Compare() if pair else Clean(),
            "inspect",
        )
    if "inspection" not in state:
        return
    st.subheader("2 · Review columns")
    info = state.inspection
    report(info)
    labels = {}
    valid = True
    schemas = []
    for item in info.preview:
        i = item["id"]
        with st.expander(
            f"File {i + 1} · {item['rows']:,} rows", expanded=len(files) <= 2
        ):
            st.text(item["name"])
            st.text("Sheets · " + ", ".join(item["sheets"]))
            if item["sample"]:
                st.dataframe(item["sample"])
            mapped = [labels.get(norm(k), k) for k in item["header"]]
            if st.checkbox("Edit column mapping", key=f"edit{gen}-{files[i].file_id}"):
                mapped = [
                    st.text_input(
                        f"Column {j + 1}",
                        v,
                        key=f"m{gen}-{files[i].file_id}-{header}-{j}",
                    )
                    for j, v in enumerate(mapped)
                ]
            st.text("Output columns · " + " | ".join(mapped))
            schemas.append(set(map(norm, mapped)))
            specs[i] = replace(specs[i], mapping=tuple(mapped))
            if not all(map(norm, mapped)) or len(set(map(norm, mapped))) != len(mapped):
                valid = False
            for k in mapped:
                labels.setdefault(norm(k), k)
    common = set.intersection(*schemas)
    available = [v for k, v in labels.items() if not pair or k in common]
    opts = options(available, partial)
    if multi and not opts.union and any(s != common for s in schemas):
        valid = False
        st.warning("Map differing columns or choose union to include every column.")
    signature = repr((identity, specs, opts))
    if state.get("signature") != signature:
        state.pop("review", None)
        invalidate(state, signature)
    if not valid or pair and not opts.keys:
        st.info("Resolve duplicate or blank columns and choose any required keys.")
        return
    if not multi:
        if st.button("Preview changes"):
            state.review = submit(files, specs, opts, "preview")
        if "review" not in state:
            return
        report(state.review)
    st.subheader("3 · Export")
    if st.button("Process", type="primary"):
        invalidate(state, None)
        state.signature = signature
        state.result = submit(files, specs, opts, "process")
    if "result" in state:
        r = state.result
        report(r)
        try:
            for a in r.artifacts:
                with a.path.open("rb") as stream:
                    st.download_button(
                        "Download " + a.path.name,
                        stream,
                        a.path.name,
                        a.mime,
                        on_click="ignore",
                    )
        except OSError:
            st.info("Download expired. Process again.")
