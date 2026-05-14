#!/usr/bin/env python3
"""Sprint 1 Step 4 design-gate independent dedup_key re-derivation.

Implements ADR-0002 §2.2 from scratch, using ONLY `unicodedata` + `re`.
Does NOT import agent.migrations.upsert_candidate — separate code path
so the three-way byte-equality check is non-trivial.

NOTE on step order: ADR-0002 §2.2 lists steps as
  NFKC → casefold → strip-punct → collapse-ws → diacritics → drop-subtitle.
Taken literally, strip-punct removes the ':' (U+003A category Po) before
drop-subtitle can act on it — making drop-subtitle a no-op for ':'-delimited
titles. The accepted ADR §3 Consequences explicitly claims 'MASON' vs
'MASON: A Manufacturing's Semantics ONtology' must dedup, which is only
achievable if drop-subtitle runs FIRST. This file therefore implements the
semantically-intended order (drop-subtitle first), and flags the §2.2 text
defect for the Sprint 1 Step 4 ADR revision.
"""
import re
import sys
import unicodedata


def dedup_key_independent(name: str) -> str:
    # 1. NFKC normalisation
    s = unicodedata.normalize("NFKC", name)
    # 2. Drop subtitle: split at the FIRST occurrence of ':' / em-dash / spaced-hyphen / en-dash
    earliest = len(s)
    for sep in (":", "—", " – ", " - "):
        idx = s.find(sep)
        if idx != -1 and idx < earliest:
            earliest = idx
    s = s[:earliest]
    # 3. Casefold
    s = s.casefold()
    # 4. Transliterate diacritics: NFKD then drop non-ASCII
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    # 5. Strip punctuation (anything that is not alphanumeric or whitespace)
    s = re.sub(r"[^\w\s]", "", s)
    # 6. Collapse whitespace
    s = re.sub(r"\s+", " ", s).strip()
    return s


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read().strip()
    sys.stdout.write(dedup_key_independent(name))
