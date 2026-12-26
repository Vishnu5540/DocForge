from .storage import discard


def invalidate(state, key):
    if state.get("signature") != key:
        old = state.pop("result", None)
        if old and old.artifacts:
            discard(old.artifacts[0].path.parent)
        state["signature"] = key
