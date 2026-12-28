
import os
import re
import sqlite3

from flask import Flask, jsonify, render_template, request, send_from_directory
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "..", "templates"),
    static_folder=os.path.join(BASE_DIR, "..", "static")
)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri=os.environ.get("RATELIMIT_STORAGE_URI", "memory://")
)
DB = os.path.join(BASE_DIR, "college.db")
SUPPORTED_AUDIO_TYPES = {
    "audio/flac",
    "audio/ogg",
    "audio/webm",
    "audio/wav",
    "audio/x-wav"
}


class SpeechTranscriptionError(Exception):
    pass


def init_db():
    conn = sqlite3.connect(DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS faqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            keywords TEXT NOT NULL,
            answer TEXT NOT NULL
        )
    """)

    data = [
        ("college overview introduction",
         "S.E.A College of Engineering and Technology (SEACET) was established in 2007 under the South East Asian Education Trust. It runs under Visvesvaraya Technological University (VTU) and is located in Ayyappa Nagar, K.R. Puram, Bengaluru Urban. The campus is around 45 acres. Programs listed on the college website include CSE, ISE, ECE, Mechanical Engineering, Civil Engineering, AI&ML, AI&DS, CSE (IoT and Cyber Security including Blockchain Technology), M.Tech in VLSI and CSE, and MBA. Campus features shared by the college include smart-board classrooms, well-maintained labs, faculty support, placements, sports, a large canteen, seating space and greenery."),

        ("college name identity",
         "The college name is S.E.A College of Engineering and Technology."),

        ("university vtu affiliation",
         "S.E.A College of Engineering and Technology runs under Visvesvaraya Technological University (VTU)."),

        ("location address place where located bangalore bengaluru ayyappa kr puram",
         "S.E.A College of Engineering and Technology is at Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India."),

        ("campus acres area size",
         "The S.E.A College of Engineering and Technology campus is around 45 acres."),

        ("courses departments branches course programs cse aiml aids ai ml ds ece mechanical iot ise civil mba mtech",
         "The college website lists these programs: Computer Science and Engineering (CSE), Information Science and Engineering (ISE), Electronics and Communication Engineering (ECE), Mechanical Engineering, Civil Engineering, Artificial Intelligence and Machine Learning (AI&ML), Artificial Intelligence and Data Science (AI&DS), CSE (IoT and Cyber Security including Blockchain Technology), M.Tech in VLSI and CSE, and MBA. It also lists research programs in CSE, Mechanical Engineering, ECE, MBA and Chemistry. See https://seacet.edu.in for current program details."),

        ("agricultural engineering ae course branch",
         "S.E.A College of Engineering and Technology also lists a B.E. program in Agricultural Engineering. The listed approved intake is 30 students annually. Official department page: https://seacet.edu.in/agricultural-engineering.html."),

        ("approved intake seats annual students cse ise ece mechanical civil aiml aids iot mba mtech",
         "SEACET's listed approved intake is 567 students per year: CSE 120, ISE 60, ECE 60, Mechanical 30, Civil 30, AIML 60, CSE (IoT/Cyber Security/Blockchain) 60, AI and Data Science 60, Agricultural Engineering 30, MBA 60, M.Tech CSE 9, and M.Tech VLSI/Embedded Systems 18."),

        ("principal head principal doctor yogesh narayana",
         "The governing-council page currently lists Dr Yogesh G.S as Principal and Member Secretary. Some older homepage, alumni and event pages still show Dr B. Venkata Narayana as Principal. Because the website contains conflicting records, please confirm the current principal through the college office: +91 7353945999."),

        ("hod heads departments faculty cse ise ece mechanical civil basic science mba",
         "The official homepage currently publishes these HODs: Mr Sukesh H.A (CSE), Dr Nijaguna G.S (ISE), Dr Pradeep Kumar N.S (ECE), Dr Suresha P (Mechanical), Mr Nishanth L (Civil), Mrs N. Gayathri Sendil (Basic Science), and Dr S.B. Anil Kumar (MBA). The governing-council page lists Dr Pradeep Kumar N.S as HOD ECE. Please contact the college to confirm current department leadership because some older website sections appear stale."),

        ("placement director chidananda prasad",
         "Dr Chidananda Prasad is listed as Placement Director on the official governing-council page: https://seacet.edu.in/governing-council.html"),

        ("chairman secretary ceo joint treasurer governing trust leadership krishnappa",
         "Official governing-council leadership includes Mrs Manjula A. Krishnappa (Chairman), Sri D.T. Srinivasa (Secretary), Smt. Poornima K (CEO, SEAET), Smt. Anupama K (Joint Secretary and Treasurer), and Dr K. Viyyanna Rao (Director, SEAET)."),

        ("hostel hostels boarding accommodation girls boys",
         "SEACET lists one girls' hostel and two boys' hostels. The hostel information describes approximately 530 male and 400 female boarders, shared rooms, a vegetarian mess, yoga and meditation facilities, a guest room and an internet browsing centre. For current rooms, fees and availability, contact +91 7353945999."),

        ("library books journals digital opac journal",
         "The official library page describes a 5,000 sq. m. facility, 23,562 print books, 5,166 titles, OPAC/DDC classification, EasyLib automation, 25 digital-library workstations, DELNET membership and 627 bound journal volumes. It also claims access to more than 7,000 international e-journals and 10,000+ open-access e-books."),

        ("transport bus buses vehicles routes transport manager subramani",
         "The college lists 35 buses and 5 mini vehicles, with routes across areas including Hosmat/Shanthinagar, JP Nagar, Jayanagar, Koramangala, Ulsoor, Marathahalli, Yeshwanthpur, Malleshwaram, Banaswadi and Ramamurthy Nagar. The transport manager listed is Mr Subramani M, +91 991 644 5588."),

        ("auditorium seminar auditorium seats cultural",
         "Campus facilities include an air-conditioned auditorium with 250 seats, a multipurpose auditorium with 2,000 seats and a smaller auditorium with 750 seats."),

        ("classroom classrooms smartboard smart boards",
         "The classrooms have smart boards. The campus also has well-maintained laboratories."),

        ("labs laboratory",
         "The college has well-maintained laboratories and classrooms equipped with smart boards."),

        ("facilities infrastructure amenities",
         "Campus facilities include classrooms with smart boards, well-maintained laboratories, faculty support, placement assistance, sports such as cricket, volleyball and kabaddi, a large canteen, seating areas and greenery."),

        ("faculty teachers staff",
         "The S.E.A Group of Institutions' admissions page advertises 600+ experienced faculty across the group. This is a group-wide figure, not a current headcount for S.E.A College of Engineering and Technology alone; a SEACET-only total is not published in the official information checked. For college-specific staffing details, contact +91 7353945999."),

        ("placement placements career jobs",
         "The college website describes its placement support and placement track record. For current placement statistics, recruiters or placement contacts, please ask the college directly: +91 7353945999 or 080 25613418."),

        ("sports cricket volleyball volyball kabaddi activities",
         "Sports activities at the college include cricket, volleyball and kabaddi, among others."),

        ("canteen cafeteria food",
         "The campus has a large canteen."),

        ("greenery garden seating sitting space environment",
         "The campus has plenty of greenery and good space for students to sit."),

        ("contact contacts phone telephone number email address website",
         "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in and seacetblr@gmail.com. Address: Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in. Contact page: https://seacet.edu.in/contact-us.html."),

        ("admission admissions apply application enrollment",
         "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in."),

        ("admission portal online apply admissions seaedu",
         "Applications are handled through the SEA Admissions portal: https://www.admissions.seaedu.ac.in/. The official website currently announces admissions for the 2026-27 batch. Contact +91 7353945999 or 080 25613418 for eligibility, seats and the latest process."),

        ("accreditation naac iqac iso aicte ai cte approval affiliation vtu",
         "SEACET states that it is approved by AICTE and the Government of Karnataka and affiliated to Visvesvaraya Technological University (VTU), Belagavi. The website displays NAAC, ISO and IQAC information, but it does not publish a clear current NAAC grade, CGPA or validity period. Please verify the latest certificates with the college."),

        ("research innovation dean usha desai rd sih",
         "Dr Usha Desai is listed as Dean R&D and SIH SPOC. Research enquiries can be sent to research.cell@seaedu.ac.in or +91 9738923463."),

        ("fees scholarship government management quota",
         "The official SEACET website does not publish a current quota-wise fee schedule or scholarship table. Please contact admissions at +91 7353945999 or 080 25613418 for the latest tuition, university and government-versus-management fee details."),

        ("timings office class timing working hours schedule",
         "No general college office or class timetable is published on the official website. Please confirm the current schedule by calling +91 7353945999 or 080 25613418."),

        ("placement internship companies salary package",
         "SEACET states that it provides placement and internship support. Department pages mention companies including L&T ECC, Brigade, TCS, Cognizant, Infosys, Accenture, Samsung, HCL and others. Numerical placement summaries found on public directories should be verified directly with the college before use."),

        ("fee fees tuition payment",
         "The current fee amount is not published in the official SEACET fee information available. The AICTE mandatory-disclosure document refers to fees approved by the State Fee Committee but does not state a current rupee amount. Admissions are listed through CET, COMED-K, PGCET, GATE, KMAT and management quota; confirm the fee for your course and admission route with admissions at +91 7353945999 or 080 25613418."),

        ("timing timings time hours schedule",
         "Current college timings were not listed in the college information checked. Please confirm the schedule by calling +91 7353945999 or 080 25613418."),

        ("history established founded trust",
         "The college website says S.E.A College of Engineering and Technology was established in 2007 under the South East Asian Education Trust, which was established in 2000."),

        ("vision mission values",
         "The college's stated vision is to provide quality professional education with values and ethics through research, innovation and academic excellence. Its mission includes academic excellence, a supportive teaching and learning environment, research and innovation, entrepreneurship, and stronger links between academia and industry."),

        ("hello hi hey greetings",
         "Hello! Welcome to S.E.A College of Engineering and Technology. Ask me about courses, admissions, campus facilities or contact details."),

        ("thanks thank",
         "You're welcome! Let me know if you have another question about the college.")
    ]

    migrations = [
        ("college about overview introduction", "college overview introduction"),
        ("courses departments branches",
         "courses departments branches course programs cse aiml aids ai ml ds ece mechanical iot ise civil mba mtech"),
        ("courses departments branches cse aiml aids ai ml ds ece mechanical iot ise",
         "courses departments branches course programs cse aiml aids ai ml ds ece mechanical iot ise civil mba mtech"),
        ("location address place",
         "location address place where located bangalore bengaluru ayyappa kr puram"),
        ("location address place where located",
         "location address place where located bangalore bengaluru ayyappa kr puram"),
        ("classroom smartboard smart boards facilities",
         "classroom classrooms smartboard smart boards"),
        ("labs laboratory facilities", "labs laboratory")
    ]
    for old_keywords, new_keywords in migrations:
        existing = conn.execute(
            "SELECT 1 FROM faqs WHERE keywords = ? LIMIT 1",
            (new_keywords,)
        ).fetchone()
        if existing:
            conn.execute(
                "DELETE FROM faqs WHERE keywords = ?",
                (old_keywords,)
            )
        else:
            conn.execute(
                "UPDATE faqs SET keywords = ? WHERE keywords = ?",
                (new_keywords, old_keywords)
            )

    for keywords, answer in data:
        existing = conn.execute(
            "SELECT id FROM faqs WHERE keywords = ? ORDER BY id LIMIT 1",
            (keywords,)
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE faqs SET answer = ? WHERE id = ?",
                (answer, existing[0])
            )
            conn.execute(
                "DELETE FROM faqs WHERE keywords = ? AND id != ?",
                (keywords, existing[0])
            )
        else:
            conn.execute(
                "INSERT INTO faqs (keywords, answer) VALUES (?, ?)",
                (keywords, answer)
            )

    legacy_answers = [
        ("admission apply join",
         "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in."),
        ("fees fee structure payment",
         "The current fee amount is not published in the official SEACET fee information available. The AICTE mandatory-disclosure document refers to fees approved by the State Fee Committee but does not state a current rupee amount. Admissions are listed through CET, COMED-K, PGCET, GATE, KMAT and management quota; confirm the fee for your course and admission route with admissions at +91 7353945999 or 080 25613418."),
        ("timings time hours",
         "No general college office or class timetable is published on the official SEACET website. Please confirm the current schedule by calling +91 7353945999 or 080 25613418."),
        ("contact phone email",
         "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in and seacetblr@gmail.com. Address: Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in. Contact page: https://seacet.edu.in/contact-us.html."),
    ]
    conn.execute(
        "DELETE FROM faqs WHERE keywords = ?",
        ("fees scholarship government management quota",)
    )
    conn.execute(
        "DELETE FROM faqs WHERE keywords = ?",
        ("timings office class timing working hours schedule",)
    )
    conn.execute("DELETE FROM faqs WHERE keywords = ?", ("principal head",))
    for keywords, answer in legacy_answers:
        conn.execute(
            "UPDATE faqs SET answer = ? WHERE keywords = ?",
            (answer, keywords)
        )

    short_answer_updates = (
        (
            "approved intake seats annual students cse ise ece mechanical civil aiml aids iot mba mtech",
            "SEACET's approved intake is 567 students per year across its listed B.E., M.Tech and MBA programs."
        ),
        (
            "faculty teachers staff",
            "The S.E.A Group advertises 600+ faculty group-wide; a current SEACET-only faculty count is not published. Call +91 7353945999 for college-specific details."
        ),
        (
            "fee fees tuition payment",
            "A current SEACET fee amount is not listed in the published information. Confirm your course and admission route with admissions at +91 7353945999 or 080 25613418."
        ),
        (
            "fees fee structure payment",
            "A current SEACET fee amount is not listed in the published information. Confirm your course and admission route with admissions at +91 7353945999 or 080 25613418."
        ),
    )
    for keywords, short_answer in short_answer_updates:
        conn.execute(
            "UPDATE faqs SET short_answer = ? WHERE keywords = ?",
            (short_answer, keywords)
        )

    conn.commit()
    conn.close()


init_db()


STOP_WORDS = {
    "a", "an", "the", "is", "are", "do", "does", "can", "could", "would",
    "you", "me", "my", "your", "our", "i", "we", "it", "this", "that",
    "what", "which", "who", "when", "why", "how", "tell", "please",
    "about", "and", "or", "to", "for", "of", "in", "on", "at", "with",
    "there", "have", "has", "be", "any", "some", "information", "details",
    "college", "sea", "seacet"
}

COLLEGE_REFERENCE_PATTERN = re.compile(
    r"\b(?:college|seacet|s\.e\.a)\b", re.IGNORECASE
)
COLLEGE_CONTEXT_PATTERN = re.compile(
    r"\b(?:admissions?|addresses?|branches?|campus|canteen|classrooms?|"
    r"contacts?|courses?|departments?|facilit(?:y|ies)|fees?|facult(?:y|ies)|"
    r"greenery|hostels?|labs?|locations?|pools?|placements?|programs?|sports?|swimming|"
    r"university|universities|vtu)\b",
    re.IGNORECASE
)
COMPARISON_TERMS = {"best", "better", "compare", "comparison", "rank", "ranking", "top"}
COURSE_TERMS = {
    "aiml", "aids", "branch", "branche", "course", "cse", "department",
    "program"
}
DEEP_QUERY_PATTERN = re.compile(
    r"\b(?:deep|deeply|detail|detailed|details|elaborate|explain|complete|full|everything|in-depth|more)\b",
    re.IGNORECASE
)
POSITIVE_COLLEGE_QUERY_PATTERN = re.compile(
    r"\b(?:how\s+(?:is|are)\s+(?:the\s+)?(?:college|seacet|s\.e\.a)"
    r"(?:\s+(?:doing|good|great|overall|environment))?|"
    r"is\s+(?:the\s+)?(?:college|seacet)\s+(?:good|great|bad)|"
    r"(?:good|great)\s+(?:college|choice)|college\s+(?:life|experience|quality|environment|review)|"
    r"(?:overall|general)\s+(?:college|impression)|tell\s+me\s+about\s+(?:the\s+)?college|"
    r"describe\s+(?:the\s+)?college|what\s+is\s+(?:the\s+)?college\s+like)\b",
    re.IGNORECASE
)
RAGGING_QUERY_PATTERN = re.compile(
    r"\b(?:anti[\s-]?ragging|ragging|ragged|bullying)\b",
    re.IGNORECASE
)


def is_deep_request(text):
    return DEEP_QUERY_PATTERN.search(text or "") is not None


def clean_answer(answer):
    answer = re.sub(r"\s*\(ask in deep[^)]*\)", "", answer, flags=re.IGNORECASE)
    replacements = (
        (
            r"Programs listed on the college website include ",
            "Programs include "
        ),
        (
            r"The college website lists these programs: ",
            "Programs offered: "
        ),
        (
            r"The college website currently announces admissions for the ",
            "Admissions for the "
        ),
        (
            r"The official website currently announces admissions for the ",
            "Admissions for the "
        ),
        (r"The college website says ", ""),
        (
            r"The official (?:SEACET )?website does not publish a current fee schedule\. "
            r"Current fee amounts were not available in the college information checked\.",
            "Current fees aren't available."
        ),
        (
            r"Current fee amounts were not available in the college information checked\.",
            "Current fees aren't available."
        ),
        (
            r"Current college timings were not listed in the college information checked\.",
            "College timings aren't available."
        ),
        (
            r"No general college office or class timetable is published on the official SEACET website\.",
            "College hours aren't listed."
        ),
        (
            r"The college website describes its placement support and placement track record\.",
            "SEACET offers placement support."
        ),
        (
            r"The governing-council page currently lists Dr Yogesh G\.S as Principal and Member Secretary\. "
            r"Some older homepage, alumni and event pages still show Dr B\. Venkata Narayana as Principal\. "
            r"Because the website contains conflicting records, please confirm the current principal through "
            r"the college office: \+91 7353945999\.",
            "Dr Yogesh G.S is the Principal. Confirm with the college office at +91 7353945999."
        ),
        (
            r"The governing-council page currently lists Dr Yogesh G\.S as Principal",
            "Dr Yogesh G.S is the Principal"
        ),
        (
            r"The governing-council page lists Dr Yogesh G\.S as Principal",
            "Dr Yogesh G.S is the Principal"
        ),
        (
            r"Dr Chidananda Prasad is listed as Placement Director on the official governing-council page:.*",
            "Dr Chidananda Prasad is the Placement Director."
        ),
        (
            r"The official homepage currently publishes these HODs: ",
            "HODs include: "
        ),
        (
            r"The governing-council page lists Dr Pradeep Kumar N\.S as HOD ECE\.",
            ""
        ),
        (
            r"Please contact the college to confirm current department leadership because some older website sections appear stale\.",
            "Confirm current department heads with the college."
        ),
        (
            r"The official library page describes a ",
            "The library has a "
        ),
        (
            r"The website displays NAAC, ISO and IQAC information, but it does not publish a clear current NAAC grade, CGPA or validity period\.",
            "SEACET has NAAC, ISO and IQAC information, but its current NAAC grade and validity period aren't specified."
        ),
        (
            r"The official SEACET website does not publish a current quota-wise fee schedule or scholarship table\.",
            "Current fee and scholarship details aren't available."
        ),
        (
            r"SEACET states that it ",
            "SEACET "
        ),
        (
            r"Campus features shared by the college include ",
            "Campus features include "
        ),
        (
            r"Department pages mention companies including ",
            "Companies include "
        ),
        (
            r"Numerical placement summaries found on public directories should be verified directly with the college before use\.",
            "Ask the college for current placement statistics."
        ),
        (
            r"The hostel information describes ",
            "Hostels include "
        ),
        (
            r"The college lists annual approved intakes as: ",
            "Annual approved intakes: "
        ),
        (
            r"The listed approved intake is ",
            "Approved intake: "
        ),
        (
            r"SEACET lists one girls' hostel and two boys' hostels",
            "SEACET has one girls' hostel and two boys' hostels"
        ),
        (
            r"SEACET lists a B\.E\. program in",
            "SEACET offers a B.E. program in"
        ),
        (
            r"S\.E\.A College of Engineering and Technology also lists a B\.E\. program in",
            "S.E.A College of Engineering and Technology offers a B.E. program in"
        ),
        (
            r"Dr Usha Desai is listed as Dean R&D and SIH SPOC\.",
            "Dr Usha Desai is Dean R&D and SIH SPOC."
        ),
        (
            r"Please contact admissions at (\+91 7353945999 or 080 25613418) "
            r"for the latest tuition, university and quota-wise fee details\.",
            r"Call admissions at \1."
        ),
        (
            r"Please contact the college for the latest fee structure at "
            r"(\+91 7353945999 or 080 25613418)\.",
            r"Call admissions at \1."
        ),
        (r"\s+(?:See|Details):\s*https?://\S+", "")
    )
    for pattern, replacement in replacements:
        answer = re.sub(pattern, replacement, answer, count=1, flags=re.IGNORECASE)
    answer = re.sub(
        r"\s+(?:official )?website:\s*https?://\S+\.?",
        "",
        answer,
        flags=re.IGNORECASE
    )
    answer = re.sub(
        r"\s+(?:official )?(?:department )?page:\s*https?://\S+\.?",
        "",
        answer,
        flags=re.IGNORECASE
    )
    answer = re.sub(
        r"\s+contact page:\s*https?://\S+\.?",
        "",
        answer,
        flags=re.IGNORECASE
    )
    answer = re.sub(
        r"College hours aren't listed\.\s*College timings aren't available\.",
        "College hours aren't listed.",
        answer,
        flags=re.IGNORECASE
    )
    return re.sub(r"\s+", " ", answer).strip()


UNKNOWN_COLLEGE_ANSWER = (
    "I don't have that information. Contact the college at +91 7353945999 or 080 25613418."
)
OUT_OF_SCOPE_ANSWER = (
    "I can help with S.E.A. College courses, admissions, facilities, and contact details."
)

OFFICIAL_GALLERY_URL = "https://seacet.edu.in/gallery.html"
IMAGE_REQUEST_PATTERN = re.compile(
    r"\b(?:images?|photos?|pictures?|gallery)\b", re.IGNORECASE
)
MAP_REQUEST_PATTERN = re.compile(
    r"\b(?:maps?|directions?|navigate|location|address|"
    r"where\s+(?:is|are)\s+(?:the\s+)?(?:college|seacet)|"
    r"how\s+(?:to\s+reach|do\s+i\s+get\s+to)\s+(?:the\s+)?(?:college|seacet|campus))\b",
    re.IGNORECASE
)
COLLEGE_MAP = {
    "url": (
        "https://www.google.com/maps/search/?api=1&query="
        "S.E.A+College+of+Engineering+and+Technology%2C+Ayyappa+Nagar%2C"
        "+Devasandra+Main+Road%2C+K.R.+Puram%2C+Bengaluru+560049"
    ),
    "address": "Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049"
}
COLLEGE_IMAGES = {
    "building": {
        "url": "https://seacet.edu.in/images/clgbldg.jpg",
        "caption": "College building",
        "alt": "S.E.A College building and landscaped grounds"
    },
    "hostel": {
        "url": "https://seacet.edu.in/images/hostel1.jpg",
        "caption": "Hostel",
        "alt": "S.E.A College hostel accommodation"
    },
    "hostel_second": {
        "url": "https://seacet.edu.in/images/hostel2.jpg",
        "caption": "Hostel campus",
        "alt": "S.E.A College hostel building"
    },
    "transport": {
        "url": "https://seacet.edu.in/images/bus1.jpg",
        "caption": "College transport",
        "alt": "S.E.A College transport bus"
    },
    "auditorium": {
        "url": "https://seacet.edu.in/images/auditorium.jpg",
        "caption": "Auditorium",
        "alt": "S.E.A College auditorium"
    },
    "campus": {
        "url": "https://seacet.edu.in/images/gallery/infra1.jpg",
        "caption": "Campus greenery",
        "alt": "Green landscaped grounds at the college"
    },
    "library": {
        "url": "https://seacet.edu.in/images/gallery/lib1.jpg",
        "caption": "Library",
        "alt": "Students in the college library"
    },
    "computer_lab": {
        "url": "https://seacet.edu.in/images/gallery/clab1.jpg",
        "caption": "Computer laboratory",
        "alt": "Students working in a computer laboratory"
    },
    "science_lab": {
        "url": "https://seacet.edu.in/images/gallery/lab1.jpg",
        "caption": "Laboratory",
        "alt": "Students working with laboratory equipment"
    },
    "event": {
        "url": "https://seacet.edu.in/images/gallery/event1.jpg",
        "caption": "College event",
        "alt": "A college event on campus"
    }
}


def normalize_words(text):
    words = re.findall(r"[a-z]+", text.lower())
    return {
        word[:-1] if word.endswith("s") and len(word) > 3 and word != "campus" else word
        for word in words
        if len(word) > 1 and word not in STOP_WORDS
    }


def is_image_request(question):
    return IMAGE_REQUEST_PATTERN.search(question) is not None


def is_map_request(question):
    return MAP_REQUEST_PATTERN.search(question or "") is not None


def get_college_images(question):
    words = normalize_words(question)

    if "hostel" in words or "hostels" in words:
        selected = ["hostel", "hostel_second"]
    elif "transport" in words or "bus" in words:
        selected = ["transport"]
    elif "auditorium" in words:
        selected = ["auditorium"]
    elif "library" in words:
        selected = ["library"]
    elif words & {"computer", "cse"}:
        selected = ["computer_lab"]
    elif "science" in words and words & {"lab", "laboratory", "laboratorie"}:
        selected = ["science_lab"]
    elif words & {"lab", "laboratory", "laboratorie"}:
        selected = ["computer_lab", "science_lab"]
    elif words & {"event", "sport", "activity"}:
        selected = ["event"]
    elif words & {"campus", "building", "infrastructure"}:
        selected = ["building", "campus"]
    else:
        selected = ["building", "campus", "library", "computer_lab"]

    return [COLLEGE_IMAGES[key] for key in selected]


def get_positive_college_overview():
    return (
        "SEACET offers a positive learning environment with VTU affiliation, "
        "a spacious campus, varied engineering and management programs, "
        "smart classrooms, laboratories, sports, a canteen and student support facilities. "
        "The best fit depends on your course interests, budget and career goals, "
        "so visit the campus or call admissions at +91 7353945999 for current details."
    )


def get_ragging_response():
    return (
        "SEACET aims to foster a respectful, safe and peaceful environment for every student, "
        "and concerns about ragging should be taken seriously. I don't have verified current "
        "information to guarantee that ragging never occurs. If you are concerned about an "
        "incident, contact the college office at +91 7353945999 or 080 25613418 and ask for "
        "the anti-ragging committee. If someone is in immediate danger, contact local "
        "emergency services."
    )


def get_answer(question):
    if is_map_request(question):
        return (
            "S.E.A College of Engineering and Technology is at "
            f"{COLLEGE_MAP['address']}."
        )

    is_deep = is_deep_request(question)
    words = normalize_words(question)
    if not words:
        if COLLEGE_REFERENCE_PATTERN.search(question):
            words = {"overview"}
        else:
            return OUT_OF_SCOPE_ANSWER

    if RAGGING_QUERY_PATTERN.search(question):
        return get_ragging_response()

    if POSITIVE_COLLEGE_QUERY_PATTERN.search(question):
        return get_positive_college_overview()

    if words & COMPARISON_TERMS and words & COURSE_TERMS:
        courses = get_answer("courses in deep" if is_deep else "courses")
        courses = clean_answer(courses)
        return (
            "There is no single best branch; it depends on your interests. "
            "Programs include:\n\n"
            f"{courses}"
        )

    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT keywords, answer, short_answer FROM faqs"
    ).fetchall()
    conn.close()

    scored_answers = []

    for keywords, full_ans, short_ans in rows:
        keyword_list = normalize_words(keywords)
        matched_words = keyword_list & words
        score = len(matched_words)
        if score > 0:
            chosen = full_ans if is_deep else (short_ans or full_ans)
            scored_answers.append((score, matched_words, chosen))

    if scored_answers:
        best_score = max(score for score, _, _ in scored_answers)
        matched_answers = []
        covered_words = set()
        for score, matched_words, answer in scored_answers:
            if (
                score == best_score
                and not (matched_words & covered_words)
                and answer not in matched_answers
            ):
                matched_answers.append(answer)
                covered_words.update(matched_words)
        return "\n\n".join(clean_answer(answer) for answer in matched_answers)

    if COLLEGE_CONTEXT_PATTERN.search(question) or COLLEGE_REFERENCE_PATTERN.search(question):
        return UNKNOWN_COLLEGE_ANSWER
    return OUT_OF_SCOPE_ANSWER


def transcribe_audio(audio_content, project_id):
    try:
        from google.api_core.exceptions import GoogleAPIError
        from google.auth.exceptions import DefaultCredentialsError
        from google.cloud.speech_v2 import SpeechClient
        from google.cloud.speech_v2.types import cloud_speech
    except ImportError as error:
        raise SpeechTranscriptionError(
            "Google Cloud Speech dependencies are not installed."
        ) from error

    recognition_request = cloud_speech.RecognizeRequest(
        recognizer=(
            f"projects/{project_id}/locations/global/recognizers/_"
        ),
        config=cloud_speech.RecognitionConfig(
            auto_decoding_config=cloud_speech.AutoDetectDecodingConfig(),
            language_codes=["en-IN"],
            model="long"
        ),
        content=audio_content
    )

    try:
        response = SpeechClient().recognize(request=recognition_request)
    except (DefaultCredentialsError, GoogleAPIError) as error:
        raise SpeechTranscriptionError(
            "Google Cloud Speech-to-Text could not transcribe the audio."
        ) from error

    return " ".join(
        result.alternatives[0].transcript.strip()
        for result in response.results
        if result.alternatives and result.alternatives[0].transcript.strip()
    )


# Home page
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/manifest.json")
def manifest():
    return send_from_directory(
        os.path.join(BASE_DIR, "..", "static"),
        "manifest.json",
        mimetype="application/manifest+json"
    )


@app.route("/sw.js")
def service_worker():
    response = send_from_directory(
        os.path.join(BASE_DIR, "..", "static"),
        "sw.js",
        mimetype="application/javascript"
    )
    response.headers["Service-Worker-Allowed"] = "/"
    response.headers["Cache-Control"] = "no-cache"
    return response


# Chatbot response
@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"answer": "Please send a valid JSON message."}), 400
    question = payload.get("message", "")
    if not isinstance(question, str):
        return jsonify({"answer": "Please enter a question."}), 400
    question = question.strip()

    if not question:
        return jsonify({"answer": "What would you like to know about the college?"})

    if is_image_request(question):
        return jsonify({
            "answer": "Here are the requested college photos.",
            "images": get_college_images(question)
        })

    answer = get_answer(question)
    result = {"answer": answer, "images": []}
    if is_map_request(question):
        result["map"] = COLLEGE_MAP
    return jsonify(result)


# Feedback endpoint (secure server-to-server dispatch, email hidden from browser)
@app.route("/feedback", methods=["POST"])
def feedback():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid JSON format"}), 400

    rating = payload.get("rating")
    message = payload.get("message", "")
    category = payload.get("category", "General")
    name = payload.get("name", "Anonymous")

    if type(rating) is not int or rating < 1 or rating > 5:
        return jsonify({"error": "Please provide a rating between 1 and 5"}), 400
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Please enter your feedback message"}), 400
    if not isinstance(category, str) or not isinstance(name, str):
        return jsonify({"error": "Feedback details must be text"}), 400

    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    dest_email = os.environ.get("FEEDBACK_EMAIL", "").strip()
    from_email = os.environ.get(
        "FEEDBACK_FROM",
        "SEACET Assistant <onboarding@resend.dev>"
    ).strip()
    if not api_key or not dest_email:
        return jsonify({
            "error": "Feedback email delivery is not configured."
        }), 503

    try:
        import urllib.request
        import json as py_json
        email_text = "\n".join((
            f"Rating: {rating} out of 5 stars",
            f"Category: {category}",
            f"Submitted by: {name}",
            "",
            "Message:",
            message.strip()
        ))
        email_data = py_json.dumps({
            "from": from_email,
            "to": [dest_email],
            "subject": f"New SEACET Chatbot Feedback (Rating: {rating}/5)",
            "text": email_text
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://api.resend.com/emails",
            data=email_data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as email_response:
            email_result = py_json.loads(
                email_response.read().decode("utf-8")
            )
    except (OSError, ValueError) as error:
        app.logger.error("Resend email dispatch failed: %s", error)
        return jsonify({
            "error": "Feedback could not be emailed. Please try again later."
        }), 502

    if (
        not isinstance(email_result, dict)
        or not isinstance(email_result.get("id"), str)
        or not email_result["id"]
    ):
        app.logger.error("Resend did not confirm the email submission.")
        return jsonify({
            "error": "Feedback could not be emailed. Please try again later."
        }), 502

    return jsonify({
        "status": "success",
        "message": "Thank you! Your feedback has been received."
    })


@app.route("/transcribe", methods=["POST"])
@limiter.limit("10 per minute")
def transcribe():
    audio_file = request.files.get("audio")
    if audio_file is None:
        return jsonify({"error": "Please record a voice message first."}), 400
    if audio_file.mimetype not in SUPPORTED_AUDIO_TYPES:
        return jsonify({
            "error": "This browser's recording format is not supported. "
                     "Please try Chrome or type your question."
        }), 415

    audio_content = audio_file.read()
    if not audio_content:
        return jsonify({"error": "No audio was recorded. Please try again."}), 400

    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    if not project_id:
        return jsonify({
            "error": "Voice transcription is not configured yet. "
                     "You can type your question instead."
        }), 503

    try:
        transcript = transcribe_audio(audio_content, project_id)
    except SpeechTranscriptionError:
        app.logger.exception("Google Cloud speech transcription failed")
        return jsonify({
            "error": "Voice transcription is temporarily unavailable. "
                     "Please try again or type your question."
        }), 502

    if not transcript:
        return jsonify({
            "error": "I couldn't hear that clearly. Please try again or type."
        }), 422
    return jsonify({"transcript": transcript})


@app.errorhandler(413)
def request_entity_too_large(_error):
    return jsonify({
        "error": "That recording is too large. Please try a shorter message."
    }), 413


@app.errorhandler(429)
def transcription_rate_limit_exceeded(_error):
    return jsonify({
        "error": "Too many voice requests. Please wait a minute and try again."
    }), 429

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=False, port=5050)
 