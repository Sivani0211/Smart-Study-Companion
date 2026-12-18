
import re
from io import BytesIO
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from typing import Optional

import pdfplumber
import requests


# ============================================================
# OFFICIAL GOVERNMENT SOURCES
# ============================================================

TGEAPCET_LAST_RANKS_URL = (
    "https://tgeapcet.nic.in/files/"
    "TGEAPCET_2025_LASTRANKS_SecondPhase.pdf"
)

TGEAPCET_DATA_YEAR = 2025

# NIRF publishes national ranks, not a separate state ranking.
# Telangana positions below are derived by ordering the Telangana
# institutions with individual NIRF Engineering 2025 ranks.
NIRF_ENGINEERING_RANKING_YEAR = 2025
NIRF_ENGINEERING_RANKING_URL = (
    "https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html"
)

TELANGANA_NIRF_ENGINEERING_RANKS = {
    "INDIAN INSTITUTE OF TECHNOLOGY HYDERABAD": {
        "state_rank": 1,
    },
    "NATIONAL INSTITUTE OF TECHNOLOGY WARANGAL": {
        "state_rank": 2,
    },
    "INTERNATIONAL INSTITUTE OF INFORMATION TECHNOLOGY HYDERABAD": {
        "state_rank": 3,
    },
    "UNIVERSITY OF HYDERABAD": {
        "state_rank": 4,
    },
    "SR UNIVERSITY": {
        "state_rank": 5,
    },
    "JAWAHARLAL NEHRU TECHNOLOGICAL UNIVERSITY": {
        "state_rank": 6,
    },
}

TAFRC_GO_LINKS_URL = "https://tafrc.telangana.gov.in/golinks.aspx"

REQUEST_TIMEOUT = 45

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
    )
}

NOT_AVAILABLE = "Not available"

# In-memory caches avoid downloading the same PDFs on every search.
_COLLEGE_RECORDS_CACHE = None
_FEE_RECORDS_CACHE = None


# ============================================================
# GENERAL HELPERS
# ============================================================

def clean_text(value) -> str:
    """Convert extracted PDF/HTML values into clean text."""

    if value is None:
        return ""

    value = str(value)
    value = value.replace("\n", " ")
    value = value.replace("\r", " ")
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def normalize_text(value) -> str:
    """Normalize text for comparisons."""

    value = clean_text(value).upper()
    value = re.sub(r"[^A-Z0-9]+", " ", value)

    return value.strip()


def parse_budget(value) -> Optional[float]:
    """Extract a numeric budget from values such as ₹1,50,000."""

    if value is None:
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).replace(",", "")
    match = re.search(r"\d+(?:\.\d+)?", text)

    if not match:
        return None

    try:
        return float(match.group())
    except ValueError:
        return None


def download_pdf(url: str) -> bytes:
    """Download a PDF from an official source."""

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    content = response.content

    if not content.startswith(b"%PDF"):
        raise ValueError(
            f"The official source did not return a valid PDF: {url}"
        )

    return content


def district_code_from_name(district: str) -> Optional[str]:
    """Map common Telangana district names to counselling district codes."""

    if not district:
        return None

    normalized = normalize_text(district)

    mapping = {
        "RANGAREDDY": "RR",
        "RANGA REDDY": "RR",
        "HYDERABAD": "HYD",
        "MEDCHAL MALKAJGIRI": "MDL",
        "MEDCHAL": "MDL",
        "SANGAREDDY": "SRD",
        "VIKARABAD": "VKB",
        "NIZAMABAD": "NZB",
        "KARIMNAGAR": "KRM",
        "WARANGAL": "WGL",
        "HANUMAKONDA": "HNK",
        "KHAMMAM": "KHM",
        "NALGONDA": "NLG",
        "SIDDIPET": "SDP",
        "MAHABUBNAGAR": "MBN",
        "JAGTIAL": "JTL",
        "MANCHERIAL": "MCH",
        "ADILABAD": "ADB",
        "KAMAREDDY": "KMR",
        "BHADRADRI KOTHAGUDEM": "KGM",
        "JANGAON": "JGN",
        "JAYASHANKAR BHUPALPALLY": "JBP",
        "JOGULAMBA GADWAL": "JGW",
        "KUMURAM BHEEM ASIFABAD": "KBA",
        "MAHABUBABAD": "MBD",
        "MULUGU": "MLG",
        "NAGARKURNOOL": "NGK",
        "NARAYANPET": "NRP",
        "PEDDAPALLI": "PDL",
        "RAJANNA SIRCILLA": "RJS",
        "SURYAPET": "SRP",
        "WANAPARTHY": "WNP",
        "YADADRI BHUVANAGIRI": "YBG",
    }

    if normalized in mapping:
        return mapping[normalized]

    # Permit users to enter an official district code directly.
    if len(normalized) <= 4 and normalized.isalpha():
        return normalized

    return None


def district_name_from_code(code: str) -> str:
    """Convert a counselling district code into a readable district name."""

    mapping = {
        "RR": "Rangareddy",
        "HYD": "Hyderabad",
        "MDL": "Medchal-Malkajgiri",
        "SRD": "Sangareddy",
        "VKB": "Vikarabad",
        "NZB": "Nizamabad",
        "KRM": "Karimnagar",
        "WGL": "Warangal",
        "HNK": "Hanumakonda",
        "KHM": "Khammam",
        "NLG": "Nalgonda",
        "SDP": "Siddipet",
        "MBN": "Mahabubnagar",
    }

    return mapping.get(clean_text(code).upper(), clean_text(code))


# ============================================================
# TGEAPCET OFFICIAL COLLEGE AND BRANCH DATA
# ============================================================

def _find_column(header, possible_names):
    """Find a column index by matching possible header names."""

    normalized_headers = [
        normalize_text(value) for value in header
    ]

    for index, value in enumerate(normalized_headers):
        for possible in possible_names:
            if normalize_text(possible) == value:
                return index

    return None


def load_official_college_records():
    """
    Read college and branch records from the official
    TGEAPCET 2025 second-phase last-ranks PDF.
    """

    global _COLLEGE_RECORDS_CACHE

    if _COLLEGE_RECORDS_CACHE is not None:
        return _COLLEGE_RECORDS_CACHE

    pdf_bytes = download_pdf(TGEAPCET_LAST_RANKS_URL)

    grouped = {}

    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:

        current_header = None

        for page in pdf.pages:

            tables = page.extract_tables() or []

            for table in tables:

                for row in table:

                    if not row:
                        continue

                    cells = [clean_text(cell) for cell in row]

                    # Identify the table header.
                    institute_index = _find_column(
                        cells,
                        ["Institute Name", "Institution Name"]
                    )

                    code_index = _find_column(
                        cells,
                        ["Inst Code", "Institute Code"]
                    )

                    branch_index = _find_column(
                        cells,
                        ["Branch Code"]
                    )

                    branch_name_index = _find_column(
                        cells,
                        ["Branch Name"]
                    )

                    if (
                        institute_index is not None
                        and code_index is not None
                        and branch_index is not None
                        and branch_name_index is not None
                    ):
                        current_header = cells
                        continue

                    if not current_header:
                        continue

                    code_index = _find_column(
                        current_header,
                        ["Inst Code", "Institute Code"]
                    )

                    institute_index = _find_column(
                        current_header,
                        ["Institute Name", "Institution Name"]
                    )

                    place_index = _find_column(
                        current_header,
                        ["Place"]
                    )

                    district_index = _find_column(
                        current_header,
                        ["Dist Code", "District Code"]
                    )

                    coeducation_index = _find_column(
                        current_header,
                        ["Co Education", "Co-Education"]
                    )

                    type_index = _find_column(
                        current_header,
                        ["College Type"]
                    )

                    branch_index = _find_column(
                        current_header,
                        ["Branch Code"]
                    )

                    branch_name_index = _find_column(
                        current_header,
                        ["Branch Name"]
                    )

                    required_indices = [
                        code_index,
                        institute_index,
                        place_index,
                        district_index,
                        type_index,
                        branch_index,
                        branch_name_index,
                    ]

                    if any(index is None for index in required_indices):
                        continue

                    if max(required_indices) >= len(cells):
                        continue

                    code = cells[code_index].upper()
                    name = cells[institute_index]
                    place = cells[place_index]
                    district_code = cells[district_index]
                    ownership_type = cells[type_index]
                    branch_code = cells[branch_index].upper()
                    branch_name = cells[branch_name_index]

                    # Reject incomplete rows and repeated headings.
                    if (
                        not code
                        or not name
                        or not branch_code
                        or not branch_name
                        or normalize_text(name) in (
                            "INSTITUTE NAME",
                            "INSTITUTION NAME"
                        )
                    ):
                        continue

                    if len(code) > 12 or len(branch_code) > 12:
                        continue

                    key = code

                    if key not in grouped:
                        grouped[key] = {
                            "college_code": code,
                            "college_name": name,
                            "place": place,
                            "district_code": district_code,
                            "coeducation": (
                                cells[coeducation_index]
                                if coeducation_index is not None
                                and coeducation_index < len(cells)
                                else NOT_AVAILABLE
                            ),
                            "ownership_type": ownership_type,
                            "branches": [],
                            "source_url": TGEAPCET_LAST_RANKS_URL,
                        }

                    branch_record = {
                        "branch_code": branch_code,
                        "branch_name": branch_name,
                    }

                    existing_codes = {
                        item["branch_code"]
                        for item in grouped[key]["branches"]
                    }

                    if branch_code not in existing_codes:
                        grouped[key]["branches"].append(branch_record)

    records = list(grouped.values())

    if not records:
        raise ValueError(
            "The official TGEAPCET PDF was downloaded, "
            "but no college records could be extracted. "
            "The PDF table layout may have changed."
        )

    _COLLEGE_RECORDS_CACHE = records

    return records


# ============================================================
# OFFICIAL TAFRC FEE ORDER DISCOVERY
# ============================================================

class TAFRCLinkParser(HTMLParser):
    """Collect links from the official TAFRC government page."""

    def __init__(self):
        super().__init__()
        self.links = []
        self.current_href = None
        self.current_text = ""

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            attributes = dict(attrs)
            self.current_href = attributes.get("href")
            self.current_text = ""

    def handle_data(self, data):
        if self.current_href:
            self.current_text += data

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self.current_href:
            self.links.append(
                (
                    clean_text(self.current_text),
                    self.current_href
                )
            )

            self.current_href = None
            self.current_text = ""


def find_official_tafrc_fee_pdf():
    """
    Find the B.E./B.Tech fee order through the official
    TAFRC GO links page.

    The PDF URL is discovered from the page rather than guessed.
    """

    response = requests.get(
        TAFRC_GO_LINKS_URL,
        headers=HEADERS,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    parser = TAFRCLinkParser()
    parser.feed(response.text)

    for link_text, href in parser.links:

        normalized = normalize_text(link_text)

        is_engineering_fee_order = (
            "TAFRC" in normalized
            and ("B E B TECH" in normalized or "B TECH" in normalized)
            and "GO NO 06" in normalized
        )

        if not is_engineering_fee_order:
            continue

        full_url = urljoin(TAFRC_GO_LINKS_URL, href)

        hostname = urlparse(full_url).hostname or ""

        if hostname.lower() not in (
            "tafrc.telangana.gov.in",
            "www.tafrc.telangana.gov.in",
        ):
            continue

        return full_url

    return None


# ============================================================
# TAFRC FEE EXTRACTION
# ============================================================

def _extract_fee_from_text(value):
    """
    Extract a fee only when a clear rupee amount is present.
    """

    text = clean_text(value)

    if not text:
        return None

    text = text.replace(",", "")

    matches = re.findall(
        r"(?:₹|Rs\.?|INR)\s*(\d{4,7})",
        text,
        flags=re.IGNORECASE
    )

    if matches:
        try:
            return float(matches[0])
        except ValueError:
            return None

    return None


def load_official_fee_records():
    """
    Attempt to extract college-wise annual tuition fees
    from the official TAFRC B.E./B.Tech fee order.

    If the official document cannot be located or parsed,
    fees remain unavailable. No fee is invented.
    """

    global _FEE_RECORDS_CACHE

    if _FEE_RECORDS_CACHE is not None:
        return _FEE_RECORDS_CACHE

    fee_records = {}

    try:
        fee_pdf_url = find_official_tafrc_fee_pdf()

        if not fee_pdf_url:
            _FEE_RECORDS_CACHE = fee_records
            return fee_records

        pdf_bytes = download_pdf(fee_pdf_url)

        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:

            for page in pdf.pages:

                tables = page.extract_tables() or []

                for table in tables:

                    header = None

                    for row in table:

                        if not row:
                            continue

                        cells = [clean_text(cell) for cell in row]
                        normalized_cells = [
                            normalize_text(cell)
                            for cell in cells
                        ]

                        # Find likely table header.
                        has_college = any(
                            "COLLEGE" in item
                            or "INSTITUTE" in item
                            for item in normalized_cells
                        )

                        has_fee = any(
                            "FEE" in item
                            or "TUITION" in item
                            for item in normalized_cells
                        )

                        if has_college and has_fee:
                            header = cells
                            continue

                        if not header:
                            continue

                        normalized_header = [
                            normalize_text(item)
                            for item in header
                        ]

                        name_index = next(
                            (
                                i for i, item in enumerate(normalized_header)
                                if "COLLEGE" in item
                                or "INSTITUTE" in item
                            ),
                            None
                        )

                        code_index = next(
                            (
                                i for i, item in enumerate(normalized_header)
                                if "CODE" in item
                            ),
                            None
                        )

                        fee_index = next(
                            (
                                i for i, item in enumerate(normalized_header)
                                if "FEE" in item
                                or "TUITION" in item
                            ),
                            None
                        )

                        if (
                            name_index is None
                            or fee_index is None
                            or max(name_index, fee_index) >= len(cells)
                        ):
                            continue

                        college_name = cells[name_index]
                        fee_value = cells[fee_index]

                        fee = _extract_fee_from_text(fee_value)

                        if fee is None:
                            digits = re.sub(r"[^\d]", "", fee_value)

                            if digits and len(digits) >= 4:
                                try:
                                    fee = float(digits)
                                except ValueError:
                                    fee = None

                        if not college_name or fee is None:
                            continue

                        college_code = (
                            cells[code_index].upper()
                            if code_index is not None
                            and code_index < len(cells)
                            else ""
                        )

                        fee_record = {
                            "college_name": college_name,
                            "annual_tuition_fee": fee,
                            "source_url": fee_pdf_url,
                        }

                        if college_code:
                            fee_records[college_code] = fee_record

                        fee_records[
                            normalize_text(college_name)
                        ] = fee_record

    except Exception:
        # A fee extraction problem must not create a false fee.
        fee_records = {}

    _FEE_RECORDS_CACHE = fee_records

    return fee_records


def find_fee_for_college(college, fee_records):
    """Match a fee using the official college code or name."""

    code = college.get("college_code", "")
    name = normalize_text(college.get("college_name", ""))

    if code and code in fee_records:
        return fee_records[code]

    if name and name in fee_records:
        return fee_records[name]

    # Conservative name matching: require the complete normalized
    # name to match, rather than guessing from a partial name.
    return None


# ============================================================
# FILTERING
# ============================================================

def branch_matches(branch, requested_branch):
    """Check whether a college offers the requested branch."""

    if not requested_branch:
        return True

    requested = normalize_text(requested_branch)

    aliases = {
        "CSE": ["CSE", "COMPUTER SCIENCE AND ENGINEERING"],
        "ECE": ["ECE", "ELECTRONICS AND COMMUNICATION ENGINEERING"],
        "EEE": ["EEE", "ELECTRICAL AND ELECTRONICS ENGINEERING"],
        "IT": ["IT", "INFORMATION TECHNOLOGY"],
        "MECH": ["MECH", "MECHANICAL ENGINEERING"],
        "CIVIL": ["CIVIL", "CIVIL ENGINEERING"],
        "AI ML": [
            "AIML",
            "AI ML",
            "ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING",
        ],
        "DS": [
            "DS",
            "DATA SCIENCE",
            "COMPUTER SCIENCE AND ENGINEERING DATA SCIENCE",
        ],
    }

    accepted = aliases.get(requested, [requested])

    branch_code = normalize_text(branch.get("branch_code", ""))
    branch_name = normalize_text(branch.get("branch_name", ""))

    return any(
        normalize_text(value) == branch_code
        or normalize_text(value) in branch_name
        or branch_name in normalize_text(value)
        for value in accepted
    )


def college_type_matches(college, requested_type):
    """Filter autonomous colleges using their actual name designation."""

    if not requested_type:
        return True

    requested = normalize_text(requested_type)
    name = normalize_text(college.get("college_name", ""))

    if requested == "AUTONOMOUS":
        return "AUTONOMOUS" in name

    if requested in ("GOVERNMENT", "GOVT"):
        return normalize_text(
            college.get("ownership_type", "")
        ) in ("GOVT", "GOVERNMENT")

    if requested in ("PRIVATE", "PVT"):
        return normalize_text(
            college.get("ownership_type", "")
        ) in ("PVT", "PRIVATE")

    # Do not assume an unknown type.
    return requested in normalize_text(
        college.get("ownership_type", "")
    )


def filter_colleges(
    records,
    district=None,
    branch=None,
    college_type=None,
    budget=None,
    fee_records=None,
):
    """Apply user preferences using extracted official data."""

    filtered = []

    requested_district_code = district_code_from_name(
        district
    ) if district else None

    budget_value = parse_budget(budget)

    for college in records:

        # District filter.
        if requested_district_code:
            actual_code = clean_text(
                college.get("district_code", "")
            ).upper()

            if actual_code != requested_district_code:
                continue

        # College type filter.
        if not college_type_matches(college, college_type):
            continue

        # Branch filter: the college must offer the requested branch.
        available_branches = college.get("branches", [])

        matching_branches = [
            item for item in available_branches
            if branch_matches(item, branch)
        ]

        if branch and not matching_branches:
            continue

        # Keep all extracted branches on the card, not just the
        # branch used to qualify the college.
        college_copy = dict(college)
        college_copy["branches"] = available_branches

        fee_record = find_fee_for_college(
            college_copy,
            fee_records or {}
        )

        annual_fee = (
            fee_record.get("annual_tuition_fee")
            if fee_record else None
        )

        # Exclude a college only when its official fee is known
        # to exceed the user's budget. Unknown fees are retained.
        if (
            budget_value is not None
            and annual_fee is not None
            and annual_fee > budget_value
        ):
            continue

        college_copy["_fee_record"] = fee_record

        filtered.append(college_copy)

    return filtered


# ============================================================
# OFFICIAL STATE-LEVEL COLLEGE RANKING
# ============================================================

def get_state_ranking(college_name):
    """Return a Telangana position derived from NIRF Engineering 2025.

    NIRF publishes national ranks, not a separate state ranking. The
    Telangana position is calculated only among Telangana institutions
    with an individual NIRF rank. Colleges not exactly matched to an
    individually ranked institution are left unranked; no rank is guessed.
    """

    normalized_name = normalize_text(college_name)
    ranking = TELANGANA_NIRF_ENGINEERING_RANKS.get(normalized_name)

    if not ranking:
        return {
            "state_rank": None,
            "state_rank_label": "No individual NIRF rank (2025)",
            "ranking_source": NIRF_ENGINEERING_RANKING_URL,
            "ranking_year": NIRF_ENGINEERING_RANKING_YEAR,
        }

    state_rank = ranking["state_rank"]

    return {
        "state_rank": state_rank,
        "state_rank_label": f"Telangana Rank #{state_rank}",
        "ranking_source": NIRF_ENGINEERING_RANKING_URL,
        "ranking_year": NIRF_ENGINEERING_RANKING_YEAR,
    }


def state_rank_sort_key(college):
    """Sort individually NIRF-ranked colleges first, then unranked colleges."""

    ranking = get_state_ranking(college.get("college_name", ""))
    rank = ranking.get("state_rank")

    return (
        rank if rank is not None else float("inf"),
        normalize_text(college.get("college_name", "")),
    )


# ============================================================
# COLLEGE CARD CREATION
# ============================================================

def create_college_card(college):
    """Build the response object expected by the frontend."""

    branches = college.get("branches", [])

    branch_names = [
        item.get("branch_name", "")
        for item in branches
        if item.get("branch_name")
    ]

    branch_codes = [
        item.get("branch_code", "")
        for item in branches
        if item.get("branch_code")
    ]

    fee_record = college.get("_fee_record")

    if fee_record:
        fee = fee_record.get("annual_tuition_fee")
        fee_information = (
            f"₹{fee:,.0f} per year "
            "(official TAFRC fee order)"
            if fee is not None
            else NOT_AVAILABLE
        )
        fee_source = fee_record.get("source_url", NOT_AVAILABLE)
    else:
        fee = None
        fee_information = NOT_AVAILABLE
        fee_source = NOT_AVAILABLE

    district_name = district_name_from_code(
        college.get("district_code", "")
    )

    ranking_details = get_state_ranking(
        college.get("college_name", "")
    )

    return {
        "college_code": college.get("college_code", NOT_AVAILABLE),

        "college_name": college.get(
            "college_name",
            NOT_AVAILABLE
        ),

        "description": (
            "College and branch record found in the official "
            "Telangana TGEAPCET counselling data."
        ),

        "location": college.get("place", NOT_AVAILABLE),

        "district": district_name,

        "state": "Telangana",

        "college_type": college.get(
            "ownership_type",
            NOT_AVAILABLE
        ),

        "ownership_type": college.get(
            "ownership_type",
            NOT_AVAILABLE
        ),

        "courses_overview": "B.Tech / Engineering",

        "popular_courses": branch_names,

        "course_information": (
            "Engineering branch information is taken from "
            "the official TGEAPCET counselling record."
        ),

        "branch_information": (
            ", ".join(branch_names)
            if branch_names
            else NOT_AVAILABLE
        ),

        "branches": branches,

        "branch_codes": branch_codes,

        "admission_information": (
            "Admissions are through the applicable TGEAPCET / EAMCET "
            "counselling process. Check the official counselling portal "
            "for current-year eligibility, seat availability and schedules."
        ),

        "entrance_exam": "TGEAPCET / EAMCET",

        "fee_information": fee_information,

        "annual_tuition_fee": fee,

        "fee_source_url": fee_source,

        "budget_match": (
            "Within budget"
            if fee is not None
            else "Cannot verify: official fee not available"
        ),

        "official_website": NOT_AVAILABLE,

        "college_profile_url": TGEAPCET_LAST_RANKS_URL,

        "source_url": TGEAPCET_LAST_RANKS_URL,

        "website_url": TGEAPCET_LAST_RANKS_URL,

        "source_domain": "tgeapcet.nic.in",

        "source_type": "Official Telangana government counselling data",

        "information_verified": True,

        "verification_scope": (
            "College identity, location and branch information are taken "
            "from the official TGEAPCET 2025 second-phase PDF. State-level "
            "ranking is shown only for an exact match in the official "
            "NIRF Engineering 2025 ranking. Current course availability, "
            "current approvals and individual college websites have not "
            "been independently verified. Fee information is shown only "
            "when matched to the official TAFRC fee order."
        ),

        "information_source": (
            "TGEAPCET official 2025 second-phase last-ranks PDF"
        ),

        "state_rank": ranking_details["state_rank"],

        "state_rank_label": ranking_details["state_rank_label"],

        "ranking_source": ranking_details["ranking_source"],

        "ranking_year": ranking_details["ranking_year"],

        "affiliated_university": NOT_AVAILABLE,
    }


# ============================================================
# MAIN SEARCH FUNCTION
# ============================================================

def search_colleges(
    category: Optional[str] = None,
    course: Optional[str] = None,
    branch: Optional[str] = None,
    state: Optional[str] = None,
    district: Optional[str] = None,
    college_type: Optional[str] = None,
    budget: Optional[str] = None,
    entrance_exam: Optional[str] = None,
):
    """
    Search Telangana engineering colleges using official
    government counselling and fee records only.

    Private education portals, Careers360, generic articles,
    videos and unrelated PDF listings are not used as college cards.
    """

    search_parts = [
        category,
        course,
        branch,
        state,
        district,
        college_type,
        entrance_exam,
    ]

    search_query = " | ".join(
        str(item).strip()
        for item in search_parts
        if item
    )

    # This dataset contains Telangana engineering counselling data.
    if state and normalize_text(state) not in (
        "TELANGANA",
        "TS",
    ):
        return {
            "status": "success",
            "search_query": search_query,
            "search_provider": "Official Telangana government data",
            "total_results": 0,
            "colleges": [],
            "message": (
                "The current official dataset covers Telangana "
                "engineering counselling colleges only."
            ),
        }

    if course and normalize_text(course) not in (
        "B TECH",
        "BTECH",
        "B E",
        "BE",
        "ENGINEERING",
    ):
        return {
            "status": "success",
            "search_query": search_query,
            "search_provider": "Official Telangana government data",
            "total_results": 0,
            "colleges": [],
            "message": (
                "The available official dataset is for "
                "B.Tech engineering admissions."
            ),
        }

    if category and normalize_text(category) not in (
        "ENGINEERING",
        "B TECH",
        "BTECH",
    ):
        return {
            "status": "success",
            "search_query": search_query,
            "search_provider": "Official Telangana government data",
            "total_results": 0,
            "colleges": [],
            "message": (
                "The available official dataset is for "
                "engineering colleges."
            ),
        }

    try:
        official_records = load_official_college_records()

        # Fee extraction is optional. A failure here must not
        # prevent valid government college records from appearing.
        fee_records = load_official_fee_records()

        filtered_records = filter_colleges(
            records=official_records,
            district=district,
            branch=branch,
            college_type=college_type,
            budget=budget,
            fee_records=fee_records,
        )

        # Return every college matching the selected filters.
        filtered_records.sort(key=state_rank_sort_key)

        colleges = [
            create_college_card(item)
            for item in filtered_records
        ]

        return {
            "status": "success",
            "search_query": search_query,
            "search_provider": (
                "TGEAPCET official government data "
                "+ TAFRC official fee order"
            ),
            "total_results": len(colleges),
            "colleges": colleges,
            "ranking_source": NIRF_ENGINEERING_RANKING_URL,
            "ranking_year": NIRF_ENGINEERING_RANKING_YEAR,
            "message": (
                "All colleges matching the selected filters are returned. "
                "Results are ordered by derived Telangana position among "
                "individually ranked NIRF Engineering 2025 institutions; "
                "colleges without an individual NIRF rank appear afterward. "
                "Fees are included only when an official TAFRC fee record "
                "is matched."
            ),
        }

    except requests.RequestException as exc:
        raise RuntimeError(
            "Unable to download the official Telangana government "
            f"college data. Please check the internet connection. Details: {exc}"
        ) from exc

    except Exception as exc:
        raise RuntimeError(
            "Unable to process the official government college data. "
            f"Details: {exc}"
        ) from exc
