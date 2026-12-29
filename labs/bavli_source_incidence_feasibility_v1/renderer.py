"""K4 additive, deliberately small approval vocabulary. Python Unicode offsets."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import re

def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()

@dataclass(frozen=True)
class Span:
    kind: str
    sha: str
    start: int
    end: int
    exact: str
    approver: str
    role: str = "scholarly_attribution"

# Secondary restriction, never a detector or automatic permission.
NAMES = frozenset(("שמואל", "ר' אלעזר", "רבי חנינא בן עגיל", "רבי חייא בר אבא",
                   "רב", "רב יהודה", "רבי יהודה", "אביי"))
MARKS = re.compile("[\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]")
METADATA = re.compile(r"[A-Za-z0-9_]|[✓✔]|תשובה נכונה|נבחר[הת]?|אפשרות [א-ד]|דף\s+[א-ת]+")
WORD = re.compile("[א-ת\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]")

def require(ok):
    if not ok:
        raise ValueError("outside reviewed input contract")

def render(text, kind, source_sha, spans, *, protected, reviewed):
    """Identity normalization. Caller supplies reviewed roles and protected intervals.

    No transfer of approvals across versions. Returns learner string and separate
    audit metadata. Mapping is per code point, None for replacements.
    """
    require(kind in ("source", "paraphrase", "formulation"))
    require(reviewed is True and source_sha == digest(text) and text.strip())
    require(not METADATA.search(text))
    protected = tuple(protected)
    for a,b in protected:
        require(0 <= a < b <= len(text))
    output, mapping, trace = [], [None]*len(text), []
    last = 0
    def copy_until(stop):
        mapping[last:stop] = range(len(output),len(output)+stop-last)
        output.extend(text[last:stop])
    for s in spans:
        require(type(s) is Span and s.kind == kind and s.sha == source_sha)
        require(s.role == "scholarly_attribution" and s.approver.strip())
        a,b = s.start,s.end
        require(type(a) is int and type(b) is int and last <= a < b <= len(text))
        require(text[a:b] == s.exact and MARKS.sub("",s.exact) in NAMES)
        require(not any(a < y and b > x for x,y in protected))
        require(b == len(text) or not WORD.match(text[b]))
        # Only one unedited Hebrew clitic may attach on the left.
        if a and WORD.match(text[a-1]):
            left = re.search(r"[א-ת\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7]+$",text[:a])
            require(MARKS.sub("",left.group()) in tuple("ובלכמשה"))
        # Reject a truncated shorter approval inside a known longer alias.
        clean = MARKS.sub("",text[a:])
        require(not any(len(n)>len(MARKS.sub("",s.exact)) and
                        n.startswith(MARKS.sub("",s.exact)+" ") and clean.startswith(n)
                        for n in NAMES))
        copy_until(a)
        start = len(output)
        output.extend("[חכם]")
        trace.append(dict(source=[a,b], output=[start,len(output)], role=s.role,
                          approved_by=s.approver, span_sha256=digest(s.exact)))
        last=b
    copy_until(len(text))
    learner="".join(output)
    # Narrow residue guard. Human/AI review of all other names is still required.
    require(not any(re.search(r"(?<![א-ת])[ובלכמשה]?"+re.escape(n)+r"(?![א-ת])",
                              MARKS.sub("",learner)) for n in NAMES))
    return learner, dict(kind=kind,source_sha256=source_sha,edits=trace,
                         source_to_output=mapping,output_sha256=digest(learner))

def query_adapter(queries, support, *, authorized_queries, authorized_support):
    """Validate against trusted frozen manifests before any feature construction.

    Queries are keys only. Authorized support maps keys to menu cardinalities.
    """
    require(type(queries) in (list,tuple) and type(support) is dict and queries)
    for pair in (*queries,*support):
        require(type(pair) is tuple and len(pair)==2 and
                all(type(k) is str and re.fullmatch("[A-Za-z0-9_-]{1,96}",k) for k in pair))
    require(len(set(queries))==len(queries) and set(queries)==set(authorized_queries))
    require(set(support)==set(authorized_support))
    require({g for s,g in queries}.isdisjoint(g for s,g in support))
    require(Counter(s for s,g in support)=={s:4 for s,g in queries})
    for pair,y in support.items():
        require(type(y) is int and 0<=y<authorized_support[pair]<=4 and authorized_support[pair]>=2)
    return tuple(queries),dict(support)

def polar_menu(affirmative, negative, *, question_affirms):
    """A yes/no display projects onto two explicit propositions, never labels."""
    require(type(question_affirms) is bool and affirmative != negative)
    for proposition in (affirmative,negative):
        require(type(proposition) is str and len(proposition.split())>=2)
    return (affirmative,negative) if question_affirms else (negative,affirmative)
