"""Generate synthetic rows only. No production uploads are needed."""

from io import BytesIO


def sample(count, revised=False):
    out = BytesIO()
    out.write(b"ID,Team,Amount\n")
    for index in range(count):
        value = index + int(revised and index % 10 == 0)
        out.write(f"{index:08d}, North ,{value}.25\n".encode())
    out.seek(0)
    return out
