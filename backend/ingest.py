"""Each Markdown file represents one reviewed section and its metadata."""

import json

from .db import ROOT
from .schemas import Procedure


def load(folder=ROOT / "data" / "documents"):
    docs = []
    for path in sorted(folder.glob("*.md")):
        _, header, body = path.read_text(encoding="utf-8-sig").split("---", 2)
        metadata = json.loads(header)
        intro, content = body.split("## ", 1)
        section, passage = content.split("\n", 1)
        if (path.stem != metadata["document_id"] or section.strip() != metadata["section"]
                or not intro.strip().startswith("# " + metadata["title"])):
            raise ValueError(f"Metadata mismatch in {path.name}")
        docs.append(Procedure(**metadata, text=passage.strip()))
    if not docs:
        raise ValueError("Empty procedure collection")
    return docs
