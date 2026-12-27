"""Person and voice resolution (Defects B and C).

Resolution is by exact normalized name only.  Similar names are never merged
(רב / רב אסי / רב יהודה; רבה / רבא; רבי אליעזר / רבי אלעזר) and an ambiguous
abbreviation keeps its candidates and no person ID.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache

from . import ids

CANON = {
    "רבי שמעון בן לקיש": "ריש לקיש", "רשבל": "ריש לקיש", "בר לקיש": "ריש לקיש", "ריש לקיש": "ריש לקיש", "שמעון בן לקיש": "ריש לקיש",
    "רשבג": "רבן שמעון בן גמליאל", "רג": "רבן גמליאל", "רע": "רבי עקיבא", "רמ": "רבי מאיר",
    "רשבי": "רבי שמעון בן יוחאי", "רבי שמעון בן יוחי": "רבי שמעון בן יוחאי", "ריבל": "רבי יהושע בן לוי",
    "ראבע": "רבי אלעזר בן עזריה", "ריהג": "רבי יוסי הגלילי", "רשבא": "רבי שמעון בן אלעזר",
    "רבי": "רבי יהודה הנשיא", "רבי יהודה הנשיא": "רבי יהודה הנשיא", "רבינו הקדוש": "רבי יהודה הנשיא",
    "רנבי": "רב נחמן בר יצחק", "רבי יוסי בר יהודה": "רבי יוסי ברבי יהודה", "רבי אלעזר בר שמעון": "רבי אלעזר ברבי שמעון",
    "רבי אלעזר ברבי צדוק": "רבי אלעזר בר צדוק", "רב הושעיא": "רב אושעיא", "רבי הושעיא": "רבי אושעיא",
    "רב הונא בריה דרבי יהושע": "רב הונא בריה דרב יהושע", "רב נחמן בר יעקב": "רב נחמן בר יעקב",
}
AMBIGUOUS = {
    "רא": ["רבי אליעזר", "רבי אלעזר"], "רי": ["רבי יוחנן", "רבי יהודה", "רבי יהושע", "רבי יוסי", "רבי ישמעאל"],
    "רש": ["רבי שמעון"], "רנ": ["רב נחמן", "רבי נתן"], "רל": ["ריש לקיש", "רבי לוי"], "רח": ["רב חסדא", "רבי חנינא", "רבי חייא"],
    "רה": ["רב הונא"], "רפ": ["רב פפא"], "רז": ["רבי זירא"], "ראבי": ["רבי אליעזר בן יעקב"], "רב או רבה": ["רב", "רבה"],
}
# Names borne by more than one sage: the ID is a name key, not a historical identification.
HOMONYMS = {
    "רבי אלעזר": "Tanna (ben Shammua) or Amora (ben Pedat)", "רב כהנא": "several Amoraim", "רבה": "manuscript/print confusion with רבא is known",
    "רבא": "manuscript/print confusion with רבה is known", "רבי יהודה": "normally bar Ilai; other bearers exist",
    "רבן גמליאל": "several Patriarchs", "רבן שמעון בן גמליאל": "several Patriarchs", "רבי יונתן": "Tanna and Amora",
    "רבי ישמעאל": "several bearers", "רבי חנינא": "several bearers", "רבינא": "earlier and later bearer", "רב הונא": "several bearers",
    "רבי יעקב": "several bearers", "רבי יצחק": "several bearers", "רבי יוסי": "Tanna and Amora", "רב אחא": "several bearers",
}
SCHOOLS = {"בית שמאי": "בית שמאי", "בש": "בית שמאי", "בית הלל": "בית הלל", "בה": "בית הלל"}
COLLECTIVE = {
    "חכמים", "רבנן", "וחכא", "חכא", "נהרדעי", "נהרדעאי", "אחרים", "יש אומרים", "זקנים", "אמוראי", "תנאי", "רבנן דבי רב", "בני מערבא",
    "אמרי במערבא", "פומבדיתאי", "סוראי", "חכמים אומרים", "דברי חכמים", "כולי עלמא", "כע", "אמרי נהרדעי", "בני יהודה", "בני גליל",
    "אנשי ירושלים", "sages", "the sages", "rabbis", "the rabbis", "nehardeans",
}
ANON = {
    "", "סתם", "סתמא", "גמרא", "הגמרא", "תלמוד", "התלמוד", "תלמודא", "משנה", "המשנה", "מתני", "מתניתין", "ברייתא", "הברייתא", "תנא", "התנא", "תנא קמא",
    "תק", "תר", "תנו רבנן", "תניא", "דתניא", "כדתניא", "והתניא", "תנן", "דתנן", "והתנן", "תש", "תא שמע", "מיתיבי", "איכא דאמרי", "אמרי לה", "ואמרי לה", "אידך", "ואידך",
    "איבעיא להו", "חד אמר", "גמ", "אמרי", "אמרו", "אמר", "אל", "אמר ליה", "אמר לו", "אמר להו", "אמר להם", "מר", "מר סבר", "אמר מר", "תנא ברא", "anonymous", "stam", "narrator",
    "narrative", "mishnah", "baraita", "gemara", "none", "null", "unknown", "unnamed", "explicit",
}
NONPERSON = {
    "קרא", "הכתוב", "כתוב", "פסוק", "מקרא", "תורה", "רחמנא", "אמר קרא", "דכתיב", "שנאמר", "תל", "תלמוד לומר", "אמר רחמנא", "דאמר קרא", "אמר הכתוב", "מסורת השס",
    "scriptural quotation", "biblical quotation", "scripture", "torah", "verse",
}
COMMENTATORS = {
    "שטיינזלץ": "Steinsaltz", "steinsaltz": "Steinsaltz", "ביאור שטיינזלץ": "Steinsaltz", "פירוש שטיינזלץ": "Steinsaltz", "הרב שטיינזלץ": "Steinsaltz",
    "עדין שטיינזלץ": "Steinsaltz", "רשי": "Rashi", "rashi": "Rashi", "תוספות": "Tosafot", "tosafot": "Tosafot", "שטיינזלץ מבאר": "Steinsaltz",
}
ANON_PREFIX = ("סתם", "סתמא", "ברייתא", "משנה", "משנת", "מתני", "תנא קמא", "תנא ד", "תנא ב", "הגמרא", "המשנה", "הברייתא", "איכא דאמרי", "חד אמר", "חד מ", "אנונימי", "גמרא",
               "קול ", "המקשה", "המתרץ", "השואל", "התרצן", "מקשה", "משיב", "בעל ")
LATIN_ANON = re.compile(r"\b(anonymous|unnamed|unattributed|baraita|baraitot|mishnah|gemara|narrat\w*|quoted|cited|teaching|discussion|exposit\w*|hypothetical|"
                        r"framing|voice|continuation|argument|explanation|objection|reply|answer|discourse|interpreter|tanna)\b", re.I)
LONE = set("אביי רבא רבה שמואל עולא רבינא אמימר חזקיה לוי זעירי סומכוס הלל שמאי רבין רב רבי רפרם מרימר אדמון קרנא גניבא אבימי שילא יהודה רמי טבי אילפא בלוריא שמעיה אבטליון".split()) | \
    {"בר קפרא", "בר פדא", "בן עזאי", "בן זומא", "בן בתירא", "בן ננס", "בן בג בג", "בר הדיא", "אבא שאול", "מר זוטרא", "מר עוקבא", "אבוה דשמואל", "אבא חנן", "איסי בן יהודה",
     "רמי בר חמא", "רמי בר אבא", "ריש לקיש", "ריש גלותא", "נחום איש גם זו", "עקביא בן מהללאל", "שמעון הצדיק", "חוני המעגל", "איסי", "אבא יוסי בן דוסתאי",
     "בן בוכרי", "בן ננוס", "עולא בר רב", "חנן", "רבה בר בר חנה", "אבא חלקיה", "חנניה", "רחבה", "איו", "אייבו", "בבא בן בוטא", "שמעון בן שטח", "אבא בר זבדא"}
TITLES = ("רב", "רבי", "רבן", "רבה", "רבא", "מר", "אבא", "רבין", "רמי", "עולא", "לוי", "בר", "בן", "איסי", "שמעון", "יהודה", "חנניה", "שמואל", "רבינא", "אביי", "מרימר", "רבנא", "נתן", "יוסי",
          "חנן", "אבימי", "אבין", "רפרם", "אושעיא", "רבינו", "יוסף", "אלעזר", "אליעזר", "מנחם", "אחא", "חייא", "זעירא", "אבוה")
CONNECT = {"בר", "בן", "ברבי", "בריה", "ברה", "בנו", "בנן", "אחי", "אחוה", "חתניה", "חתנו", "בריבי", "דבי"}
EPITHET = {"נפחא", "סבא", "זעירא", "רבה", "הגלילי", "הסנדלר", "הנשיא", "הכהן", "איש", "דמן", "מן", "הקפר", "הבבלי", "המודעי", "ברוקה", "נשיאה", "קשישא", "מדפתי", "דיינא", "גבורה", "נוראי", "סגן", "חסידא",
           "אריכא", "החורני", "התימני", "מחוזנאה", "טבחא", "ציידנאה", "ספרא", "קרטיגנאה", "עמסוני", "מדוכרתא", "מהגרוניא", "מנהרדעא", "מפומבדיתא"}
VERB = re.compile(r"^(?:ו|ד|כד|וה|דה|ה)?(?:אמר ליה|אמר להו|אמר לו|אמר|אמרו|מתיב|מתקיף לה|מתקיף|בעי מיניה|בעי|בעא|רמי ליה|תני|מתני|דרש|פריך|סבר|קסבר) ")

EN = {
    "rabbi": "רבי", "rav": "רב", "rabban": "רבן", "rava": "רבא", "rabbah": "רבה", "rabba": "רבה", "abaye": "אביי", "shmuel": "שמואל", "samuel": "שמואל", "ulla": "עולא",
    "ravina": "רבינא", "ameimar": "אמימר", "hizkiyah": "חזקיה", "hezekiah": "חזקיה", "levi": "לוי", "yohanan": "יוחנן", "yochanan": "יוחנן", "johanan": "יוחנן", "yehuda": "יהודה",
    "yehudah": "יהודה", "judah": "יהודה", "meir": "מאיר", "shimon": "שמעון", "simeon": "שמעון", "simon": "שמעון", "eliezer": "אליעזר", "elazar": "אלעזר", "eleazar": "אלעזר", "akiva": "עקיבא",
    "akiba": "עקיבא", "yehoshua": "יהושע", "joshua": "יהושע", "yosi": "יוסי", "yose": "יוסי", "yossi": "יוסי", "yosei": "יוסי", "jose": "יוסי", "ishmael": "ישמעאל", "yishmael": "ישמעאל",
    "hisda": "חסדא", "chisda": "חסדא", "huna": "הונא", "nahman": "נחמן", "nachman": "נחמן", "yosef": "יוסף", "joseph": "יוסף", "ashi": "אשי", "pappa": "פפא", "papa": "פפא", "sheshet": "ששת",
    "zeira": "זירא", "zera": "זירא", "abbahu": "אבהו", "yitzhak": "יצחק", "yitzchak": "יצחק", "isaac": "יצחק", "hanina": "חנינא", "chanina": "חנינא", "hiyya": "חייא", "chiyya": "חייא",
    "ami": "אמי", "ammi": "אמי", "asi": "אסי", "assi": "אסי", "abba": "אבא", "kahana": "כהנא", "yirmeya": "ירמיה", "yirmiyah": "ירמיה", "jeremiah": "ירמיה", "gamliel": "גמליאל",
    "gamaliel": "גמליאל", "natan": "נתן", "nathan": "נתן", "yonatan": "יונתן", "jonathan": "יונתן", "oshaya": "אושעיא", "hoshaya": "אושעיא", "yannai": "ינאי", "tarfon": "טרפון",
    "nehemiah": "נחמיה", "nehemya": "נחמיה", "yaakov": "יעקב", "jacob": "יעקב", "dimi": "דימי", "hamnuna": "המנונא", "zevid": "זביד", "adda": "אדא", "ahava": "אהבה", "aha": "אחא",
    "acha": "אחא", "ravin": "רבין", "bar": "בר", "ben": "בן", "resh": "ריש", "lakish": "לקיש", "kappara": "קפרא", "kapara": "קפרא", "mar": "מר", "zutra": "זוטרא", "ukva": "עוקבא",
    "rami": "רמי", "hama": "חמא", "safra": "ספרא", "mesharshiya": "משרשיא", "shimi": "שימי", "nahmani": "נחמני", "azzai": "עזאי", "zoma": "זומא", "azarya": "עזריה", "azaryah": "עזריה",
    "hillel": "הלל", "shammai": "שמאי", "beit": "בית", "yohai": "יוחאי", "yochai": "יוחאי", "tzadok": "צדוק", "zadok": "צדוק", "giddel": "גידל", "gidel": "גידל", "matna": "מתנה", "shila": "שילא",
    "bibi": "ביבי", "idi": "אידי", "avin": "אבין", "abin": "אבין", "evyatar": "אביתר", "shaul": "שאול", "saul": "שאול", "sumchus": "סומכוס", "hana": "חנה", "hananya": "חנניה", "hananiah": "חנניה",
    "zakkai": "זכאי", "beroka": "ברוקה", "elisha": "אלישע", "korha": "קרחה", "karha": "קרחה", "avuh": "אבוה", "avuha": "אבוה", "the": "", "galilean": "הגלילי", "galili": "הגלילי", "menasya": "מנסיא",
    "yoshiya": "יאשיה", "yoshiyah": "יאשיה", "helbo": "חלבו", "ila": "אילעא", "tavyomi": "טביומי", "pinhas": "פנחס", "yair": "יאיר", "bava": "בבא", "bizna": "ביזנא", "yemar": "יימר",
}


def norm_name(s: str) -> str:
    s = re.sub(r"\s*\([^\)]*\)", " ", str(s or ""))      # parenthetical gloss
    s = s.replace("[", "").replace("]", "")              # bracketed text is part of the producer's name
    s = re.sub(r"[\u0591-\u05c7]", "", s)
    s = s.replace("\u05be", " ").replace("־", " ").replace("–", " ")
    s = re.sub(r"(?:^|(?<=\s))([ולד]?)ר['׳’](?=\s|$)", r"\1רבי", s)       # ר' -> רבי
    s = re.sub(r"(?:^|(?<=\s))([ודה]?)א[\"״”]ר(?=\s)", r"\1אמר רבי", s)          # א"ר -> אמר רבי
    s = re.sub(r"ר[\"״”]([א-ת])(?=\s\S)", lambda m: "רבי " + {"ש": "שמעון", "א": "\u0001", "י": "\u0002", "נ": "\u0003", "ל": "\u0004"}.get(m.group(1), "\u0005"), s) \
        if re.match(r"^ר[\"״”][שאינל]\s+(?:בן|בר|ברבי)\s", s) else s
    s = s.replace("רבי \u0001", 'ר"א').replace("רבי \u0002", 'ר"י').replace("רבי \u0003", 'רב נחמן').replace("רבי \u0004", 'ר"ל').replace("רבי \u0005", 'ר"')
    s = re.sub(r"[\"'׳״’‘“”.,:;!?]", "", s)
    s = re.sub(r"^ר (?=[א-ת]{2})", "רבי ", s).replace("בנו של", "בנו")
    return " ".join(s.split())


@dataclass(frozen=True)
class Resolution:
    person_id: str | None
    state: str           # exact_name | ambiguous | unresolved | not_applicable
    category: str        # individual | school | collective | anonymous_voice | non_person | modern_commentator | unresolved
    name: str | None = None
    candidates: tuple = field(default_factory=tuple)


def person_key(category, name):
    return ids.derived_id("per_", category, name)


def _latin(s: str) -> str | None:
    t = re.sub(r"\(.*?\)", " ", s)
    t = re.sub(r"\bson of (?=Rav\b|Rava\b|Rabbah?\b)", "bar_of ", t, flags=re.I)
    t = re.sub(r"\bson of Rabbi\b", "berabbi", t, flags=re.I)
    t = re.sub(r"\bson of\b", "bar", t, flags=re.I)
    out = []
    for w in re.findall(r"[A-Za-z_']+", t):
        lw = w.lower().strip("'")
        if lw == "bar_of":
            out.append("בריה ד+")
        elif lw == "berabbi":
            out.append("ברבי")
        elif lw in EN:
            if EN[lw]:
                out.append(EN[lw])
        else:
            return None
    return " ".join(out).replace("ד+ ", "ד") if out else None


SPLIT_MULTI = re.compile(r"[,/;]|\s(?:או|נגד|and|or|vs)\s|\sו(?=(?:רבי|רב|רבא|רבה|אביי|שמואל|עולא|רמי|ריש|לוי|חכמים|רבנן|רבינא|מר|בית)\b)")


def _name_shaped(n: str) -> bool:
    w = n.split()
    if n in LONE:
        return True
    if not 2 <= len(w) <= 8 or w[0] not in TITLES:
        return False
    if any(x in ("אמר", "אומר", "דאמר", "לא", "כי", "את", "של", "על", "הוא", "אם", "היא", "בשם", "משום", "לפי", "דברי") for x in w):
        return False
    if w[0] in ("בר", "בן") and len(w) > 4:
        return False
    # Grammar: TITLE NAME [epithet] (CONNECTOR [TITLE] NAME [epithet])*
    i, titled = 0, {"רב", "רבי", "רבן", "מר", "אבא", "רבנא", "רבינו"}
    while i < len(w):
        if w[i] in titled and i + 1 < len(w) and w[i + 1] not in CONNECT:
            i += 1
        if re.match(r"^[כשו](?:רב|רבי|רבא|רבה|אביי|שמואל|עולא)$", w[i]) or w[i] in ("רב", "רבי") and i + 1 < len(w) and w[i + 1] not in CONNECT:
            return False
        i += 1
        if i < len(w) and (w[i] in EPITHET or re.match(r"^(?:ה|דמן|מ|ד)[א-ת]{3,}$", w[i])) and w[i] not in CONNECT:
            i += 2 if w[i] in ("איש", "דמן", "מן") else 1
        if i >= len(w):
            return True
        if w[i] not in CONNECT:
            return False
        i += 1
        if i < len(w) and re.match(r"^ד(?:רב|רבי|רבא|רבה|אביי|מר|שמואל|רבינא|לוי|עולא)$", w[i]):
            w[i] = w[i][1:]
    return False


@lru_cache(maxsize=None)
def classify(raw: str) -> Resolution:
    s = str(raw or "").strip()
    if not re.search(r"[א-ת]", s):
        low = s.lower()
        if low in COMMENTATORS:
            return Resolution(person_key("modern_commentator", COMMENTATORS[low]), "exact_name", "modern_commentator", COMMENTATORS[low])
        if low in NONPERSON:
            return Resolution(None, "not_applicable", "non_person")
        if low in ("rabbis", "the rabbis", "sages", "the sages"):
            return Resolution(person_key("collective", "חכמים"), "exact_name", "collective", "חכמים")
        heb = _latin(s) if s else None
        if heb:
            r = classify(heb)
            if r.category in ("individual", "school", "collective"):
                return r
        if low in ANON or LATIN_ANON.search(low):
            return Resolution(None, "not_applicable", "anonymous_voice")
        return Resolution(None, "unresolved", "unresolved")
    if re.search(r"\((?:או|ואיתימא|ואמרי לה|or)\s", s):
        alts = tuple(norm_name(x) for x in re.split(r"\((?:או|ואיתימא|ואמרי לה|or)\s", s.replace(")", "")) if norm_name(x))
        return Resolution(None, "ambiguous", "unresolved", None, alts)
    n = norm_name(s)
    for form in dict.fromkeys([n, VERB.sub("", n), re.sub(r"^[ולד](?=רב|אביי|שמואל|עולא|ריש|בית|חכמים|מר )", "", VERB.sub("", n)), re.sub(r" (?:אמר|אומר)$", "", n)]):
        if form in COMMENTATORS:
            return Resolution(person_key("modern_commentator", COMMENTATORS[form]), "exact_name", "modern_commentator", COMMENTATORS[form])
        if form in SCHOOLS:
            return Resolution(person_key("school", SCHOOLS[form]), "exact_name", "school", SCHOOLS[form])
        if form in COLLECTIVE:
            c = "חכמים" if form in ("חכמים", "וחכא", "חכא", "חכמים אומרים", "דברי חכמים") else form
            return Resolution(person_key("collective", c), "exact_name", "collective", c)
        if form in AMBIGUOUS:
            return Resolution(None, "ambiguous", "unresolved", None, tuple(AMBIGUOUS[form]))
        if form in ("שטיינזלץ",) or "שטיינזלץ" in form:
            return Resolution(person_key("modern_commentator", "Steinsaltz"), "exact_name", "modern_commentator", "Steinsaltz")
        if form in NONPERSON:
            return Resolution(None, "not_applicable", "non_person")
        if form.startswith("תנא דבי ") or form.startswith("דבי ") or form.startswith("תני דבי "):
            c = "דבי " + form.split("דבי ", 1)[1]
            return Resolution(person_key("school", c), "exact_name", "school", c)
        if form in CANON:
            return Resolution(person_key("individual", CANON[form]), "exact_name", "individual", CANON[form])
        if SPLIT_MULTI.search(re.sub(r"[()\[\]]", " ", s)):
            parts = tuple(p for p in (x.strip() for x in SPLIT_MULTI.split(s)) if p)
            if len(parts) > 1:
                return Resolution(None, "ambiguous", "unresolved", None, tuple(norm_name(p) for p in parts))
        if _name_shaped(form):
            return Resolution(person_key("individual", form), "exact_name", "individual", form)
        if form in ANON or form.startswith(ANON_PREFIX):
            return Resolution(None, "not_applicable", "anonymous_voice")
    return Resolution(None, "unresolved", "unresolved")


def is_commentator(surface) -> bool:
    return classify(str(surface or "")).category == "modern_commentator"


def split_chain(surface: str) -> list[str]:
    """Ordered members of a transmission chain, exactly as reported (outermost first)."""
    s = " ".join(str(surface).split())
    s = re.sub(r"^(?:(?:ו|ד|וה|דה)?אמר(?: ליה| להו)?|(?:ו|ד)?א[\"״]ר) ", lambda m: "רבי " if "ר " in m.group()[-3:] and "א" in m.group()[:2] and "אמר" not in m.group() else "", s)
    parts = re.split(r"\s(?:בשם|משמיה ד?|משום|via|in the name of|reporting|->|→|←)\s*|\s[ודה]?אמר(?: ליה)?\s|\s(?=א[\"״]ר\s)", " " + s)
    out = []
    for p in parts:
        p = re.sub(r"^א[\"״]ר\s", "רבי ", p.strip())
        p = p.strip(" ,;:")
        if p:
            out.append(p)
    return out or [s]


_W = r"(?:\S+ ){1,7}?"


def transmission_marker(quotes, holder_surface) -> bool:
    """True when the quotation itself shows somebody reporting the holder's words."""
    from .source import normalize
    r = classify(str(holder_surface or ""))
    if not r.name or r.category != "individual":
        return False
    core = re.sub(r"^(?:רבי|רבן|רב) ", "", r.name)
    names = {re.escape(core)}
    if r.name == "רבי יהודה הנשיא":
        names = {"רבי"}
    if r.name == "ריש לקיש":
        names |= {"רל", "רשבל", "שמעון בן לקיש"}
    title = r"(?:רבי |ר |רב |רבן )?"
    alt = "|".join(sorted(names))
    pat = re.compile(rf"(?:(?:^| )[ודה]?(?:אמר|אר|מתני|תני) {_W}(?:אמר|אר)|(?:^| )(?:משום|משמיה|משמיה דרב|בשם)) {title}ד?{title}(?:{alt})(?= |$)")
    return any(q and pat.search(normalize(q)) for q in quotes)


def opening_speaker(quotes):
    """The person named in an opening `אמר X`, using the longest exact name of up to five words."""
    for q in quotes:
        m = re.match(r"^\W*(?:אמר|א[\"״]ר)\s+(.*)", re.sub(r"<[^>]+>", "", q or ""), re.S)
        if m:
            words = m.group(1).split()[:5]
            if re.match(r"^\W*א[\"״]ר", q or ""):
                words = ["רבי"] + words
            for n in range(len(words), 0, -1):
                r = classify(" ".join(words[:n]).strip(" ,:."))
                if r.state == "exact_name" and r.category == "individual":
                    return r
    return None


class Registry:
    def __init__(self):
        self.seen: dict[str, tuple] = {}
        self.mentions: Counter = Counter()
        self._cache: dict = {}

    def resolve(self, surface, resolution=None, hint=None) -> Resolution:
        """Resolve one mention and count it, whatever the outcome."""
        key = (str(surface), resolution if isinstance(resolution, str) else None, tuple(h for h in hint or () if isinstance(h, str)))
        res = self._cache.get(key)
        if res is None:
            res = self._cache[key] = self._resolve(surface, resolution, hint)
        if res.person_id:
            self.seen[res.person_id] = (res.category, res.name)
        self.mentions[("" if surface is None else str(surface), res)] += 1
        return res

    def _resolve(self, surface, resolution=None, hint=None) -> Resolution:
        surf = "" if surface is None else str(surface)
        res = None
        if isinstance(resolution, str) and resolution.strip() and resolution.strip().lower() not in ("explicit", "named", "resolved"):
            low = resolution.strip().lower()
            if low.startswith("anonymous") or low in ("stam", "unnamed"):
                res = Resolution(None, "not_applicable", "anonymous_voice")
            else:
                res = classify(resolution)
                if res.state == "unresolved":
                    alt = classify(surf)
                    # Keep the mention unresolved unless its own surface is an exact or a known ambiguous name.
                    res = alt if alt.state in ("exact_name", "ambiguous") else res
        if res is None:
            res = classify(surf)
            if res.state == "unresolved" and hint:
                names = tuple(dict.fromkeys(h for h in hint if isinstance(h, str)))
                if len(names) == 1:
                    # One candidate is not ambiguity: use it if it is a known name, else stay unresolved.
                    c = classify(names[0])
                    res = c if c.state in ("exact_name", "ambiguous") else res
                elif names:
                    res = Resolution(None, "ambiguous", "unresolved", None, names)
        return res

    def export(self):
        total: Counter = Counter()
        aliases = []
        for (surf, res), n in self.mentions.items():
            if res.person_id:
                total[res.person_id] += n
            aliases.append(dict(person_id=res.person_id, surface=surf, identity_state=res.state, identity_category=res.category, candidates=list(res.candidates or ()), mentions=n))
        people = [dict(person_id=pid, canonical_name=name, category=cat, homonym_note=HOMONYMS.get(name), identity_basis="exact_normalized_name", historically_disambiguated=False, mentions=total[pid])
                  for pid, (cat, name) in sorted(self.seen.items())]
        return people, aliases
