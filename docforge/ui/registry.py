from .pages import clean, combine, compare

TOOLS = {
    "Combine Excel & CSV": (
        "Stack tables and trace every row to its source.",
        combine.options,
    ),
    "Clean Excel": (
        "Standardize selected columns and review every edit.",
        clean.options,
    ),
    "Compare & Reconcile Excel": (
        "Match records by key and investigate differences.",
        compare.options,
    ),
}
