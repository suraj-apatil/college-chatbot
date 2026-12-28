import os
import re
import sqlite3
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "college chatbot", "college.db")

data = [
    ("college overview introduction",
     "S.E.A College of Engineering and Technology (SEACET) was established in 2007 under the South East Asian Education Trust. It runs under Visvesvaraya Technological University (VTU) and is located in Ayyappa Nagar, K.R. Puram, Bengaluru Urban. The campus is around 45 acres. Programs listed on the college website include CSE, ISE, ECE, Mechanical Engineering, Civil Engineering, AI&ML, AI&DS, CSE (IoT and Cyber Security including Blockchain Technology), M.Tech in VLSI and CSE, and MBA. Campus features shared by the college include smart-board classrooms, well-maintained labs, faculty support, placements, sports, a large canteen, seating space and greenery.",
     "S.E.A College of Engineering and Technology (SEACET), established in 2007 under VTU, has a 45-acre green campus in K.R. Puram, Bengaluru. It offers B.E. programs in CSE, ISE, ECE, Mechanical, Civil, AI&ML, AI&DS, IoT/Blockchain, plus M.Tech and MBA. (Ask in deep for complete overview.)"),

    ("college name identity",
     "The college name is S.E.A College of Engineering and Technology.",
     "The college name is S.E.A College of Engineering and Technology (SEACET)."),

    ("university vtu affiliation",
     "S.E.A College of Engineering and Technology runs under Visvesvaraya Technological University (VTU).",
     "SEACET is affiliated with Visvesvaraya Technological University (VTU) and approved by AICTE."),

    ("location address place where located bangalore bengaluru ayyappa kr puram",
     "S.E.A College of Engineering and Technology is at Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India.",
     "S.E.A College of Engineering and Technology is at Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India."),

    ("campus acres area size",
     "The S.E.A College of Engineering and Technology campus is around 45 acres.",
     "The S.E.A College of Engineering and Technology campus is around 45 acres in K.R. Puram, Bengaluru."),

    ("courses departments branches course programs cse aiml aids ai ml ds ece mechanical iot ise civil mba mtech",
     "The college website lists these programs: Computer Science and Engineering (CSE), Information Science and Engineering (ISE), Electronics and Communication Engineering (ECE), Mechanical Engineering, Civil Engineering, Artificial Intelligence and Machine Learning (AI&ML), Artificial Intelligence and Data Science (AI&DS), CSE (IoT and Cyber Security including Blockchain Technology), M.Tech in VLSI and CSE, and MBA. It also lists research programs in CSE, Mechanical Engineering, ECE, MBA and Chemistry. See https://seacet.edu.in for current program details.",
     "The college website lists these programs: Computer Science and Engineering (CSE), Information Science and Engineering (ISE), Electronics and Communication Engineering (ECE), Mechanical Engineering, Civil Engineering, Artificial Intelligence and Machine Learning (AI&ML), AI&DS, CSE (IoT/Cyber Security/Blockchain), M.Tech and MBA. (Ask in deep for intake seats and research programs.)"),

    ("agricultural engineering ae course branch",
     "S.E.A College of Engineering and Technology also lists a B.E. program in Agricultural Engineering. The listed approved intake is 30 students annually. Official department page: https://seacet.edu.in/agricultural-engineering.html.",
     "SEACET lists a B.E. program in Agricultural Engineering with an approved annual intake of 30 students. Details: https://seacet.edu.in/agricultural-engineering.html"),

    ("approved intake seats annual students cse ise ece mechanical civil aiml aids iot mba mtech",
     "SEACET's listed approved intake is 567 students per year: CSE 120, ISE 60, ECE 60, Mechanical 30, Civil 30, AIML 60, CSE (IoT/Cyber Security/Blockchain) 60, AI and Data Science 60, Agricultural Engineering 30, MBA 60, M.Tech CSE 9, and M.Tech VLSI/Embedded Systems 18.",
     "SEACET's approved intake is 567 students per year across its listed B.E., M.Tech and MBA programs."),

    ("principal head principal doctor yogesh narayana",
     "The governing-council page currently lists Dr Yogesh G.S as Principal and Member Secretary. Some older homepage, alumni and event pages still show Dr B. Venkata Narayana as Principal. Because the website contains conflicting records, please confirm the current principal through the college office: +91 7353945999.",
     "The governing-council page lists Dr Yogesh G.S as Principal and Member Secretary. Confirm with the college office at +91 7353945999. (Ask in deep for leadership history.)"),

    ("hod heads departments faculty cse ise ece mechanical civil basic science mba",
     "The official homepage currently publishes these HODs: Mr Sukesh H.A (CSE), Dr Nijaguna G.S (ISE), Dr Pradeep Kumar N.S (ECE), Dr Suresha P (Mechanical), Mr Nishanth L (Civil), Mrs N. Gayathri Sendil (Basic Science), and Dr S.B. Anil Kumar (MBA). The governing-council page lists Dr Pradeep Kumar N.S as HOD ECE. Please contact the college to confirm current department leadership because some older website sections appear stale.",
     "Department HODs include Mr Sukesh H.A (CSE), Dr Nijaguna G.S (ISE), Dr Pradeep Kumar N.S (ECE), Dr Suresha P (Mechanical), and Mr Nishanth L (Civil). (Ask in deep for all department heads.)"),

    ("placement director chidananda prasad",
     "Dr Chidananda Prasad is listed as Placement Director on the official governing-council page: https://seacet.edu.in/governing-council.html",
     "Dr Chidananda Prasad is listed as Placement Director on the official governing-council page: https://seacet.edu.in/governing-council.html"),

    ("chairman secretary ceo joint treasurer governing trust leadership krishnappa",
     "Official governing-council leadership includes Mrs Manjula A. Krishnappa (Chairman), Sri D.T. Srinivasa (Secretary), Smt. Poornima K (CEO, SEAET), Smt. Anupama K (Joint Secretary and Treasurer), and Dr K. Viyyanna Rao (Director, SEAET).",
     "Trust leadership includes Mrs Manjula A. Krishnappa (Chairman), Sri D.T. Srinivasa (Secretary), Smt. Poornima K (CEO), and Smt. Anupama K (Joint Secretary). (Ask in deep for full board.)"),

    ("hostel hostels boarding accommodation girls boys",
     "SEACET lists one girls' hostel and two boys' hostels. The hostel information describes approximately 530 male and 400 female boarders, shared rooms, a vegetarian mess, yoga and meditation facilities, a guest room and an internet browsing centre. For current rooms, fees and availability, contact +91 7353945999.",
     "SEACET lists one girls' hostel and two boys' hostels on campus with vegetarian mess, Wi-Fi, and security. Contact +91 7353945999 for availability. (Ask in deep for capacity and amenities details.)"),

    ("library books journals digital opac journal",
     "The official library page describes a 5,000 sq. m. facility, 23,562 print books, 5,166 titles, OPAC/DDC classification, EasyLib automation, 25 digital-library workstations, DELNET membership and 627 bound journal volumes. It also claims access to more than 7,000 international e-journals and 10,000+ open-access e-books.",
     "The central library covers 5,000 sq. m. with over 23,500 print books, DELNET digital access, and digital workstations. (Ask in deep for full library statistics.)"),

    ("transport bus buses vehicles routes transport manager subramani",
     "The college lists 35 buses and 5 mini vehicles, with routes across areas including Hosmat/Shanthinagar, JP Nagar, Jayanagar, Koramangala, Ulsoor, Marathahalli, Yeshwanthpur, Malleshwaram, Banaswadi and Ramamurthy Nagar. The transport manager listed is Mr Subramani M, +91 991 644 5588.",
     "SEACET operates 35 buses across Bengaluru. Transport Manager: Mr Subramani M, +91 991 644 5588. (Ask in deep for route details.)"),

    ("auditorium seminar auditorium seats cultural",
     "Campus facilities include an air-conditioned auditorium with 250 seats, a multipurpose auditorium with 2,000 seats and a smaller auditorium with 750 seats.",
     "Campus facilities include an air-conditioned 250-seat seminar hall, a 750-seat auditorium, and a 2,000-seat multipurpose auditorium."),

    ("classroom classrooms smartboard smart boards",
     "The classrooms have smart boards. The campus also has well-maintained laboratories.",
     "The classrooms have smart boards. The campus also has well-maintained laboratories."),

    ("labs laboratory",
     "The college has well-maintained laboratories and classrooms equipped with smart boards.",
     "The college has well-maintained laboratories and classrooms equipped with smart boards."),

    ("facilities infrastructure amenities",
     "Campus facilities include classrooms with smart boards, well-maintained laboratories, faculty support, placement assistance, sports such as cricket, volleyball and kabaddi, a large canteen, seating areas and greenery.",
     "Campus facilities include classrooms with smart boards, well-maintained laboratories, sports grounds, a large canteen, seating areas, and greenery. (Ask in deep for details.)"),

    ("faculty teachers staff",
     "The S.E.A Group of Institutions' admissions page advertises 600+ experienced faculty across the group. This is a group-wide figure, not a current headcount for S.E.A College of Engineering and Technology alone; a SEACET-only total is not published in the official information checked. For college-specific staffing details, contact +91 7353945999.",
     "The S.E.A Group advertises 600+ faculty group-wide; a current SEACET-only faculty count is not published. Call +91 7353945999 for college-specific details."),

    ("placement placements career jobs",
     "The college website describes its placement support and placement track record. For current placement statistics, recruiters or placement contacts, please ask the college directly: +91 7353945999 or 080 25613418.",
     "SEACET provides placement support and training. For current placement statistics or recruiters, contact +91 7353945999 or 080 25613418. (Ask in deep for company lists.)"),

    ("sports cricket volleyball volyball kabaddi activities",
     "Sports activities at the college include cricket, volleyball and kabaddi, among others.",
     "Sports activities at the college include cricket, volleyball and kabaddi, among others."),

    ("canteen cafeteria food",
     "The campus has a large canteen.",
     "The campus has a large canteen serving hygienic meals and refreshments."),

    ("greenery garden seating sitting space environment",
     "The campus has plenty of greenery and good space for students to sit.",
     "The campus has plenty of greenery and good space for students to sit and study outdoors."),

    ("contact contacts phone telephone number email address website",
     "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in and seacetblr@gmail.com. Address: Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in. Contact page: https://seacet.edu.in/contact-us.html.",
     "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in. Address: Ayyappa Nagar, K.R. Puram, Bengaluru - 560049. Website: https://seacet.edu.in."),

    ("admission admissions apply application enrollment",
     "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in.",
     "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and seat availability, contact +91 7353945999 or visit https://seacet.edu.in."),

    ("admission portal online apply admissions seaedu",
     "Applications are handled through the SEA Admissions portal: https://www.admissions.seaedu.ac.in/. The official website currently announces admissions for the 2026-27 batch. Contact +91 7353945999 or 080 25613418 for eligibility, seats and the latest process.",
     "Online applications are submitted via the SEA Admissions portal: https://www.admissions.seaedu.ac.in/. Helpline: +91 7353945999."),

    ("accreditation naac iqac iso aicte ai cte approval affiliation vtu",
     "SEACET states that it is approved by AICTE and the Government of Karnataka and affiliated to Visvesvaraya Technological University (VTU), Belagavi. The website displays NAAC, ISO and IQAC information, but it does not publish a clear current NAAC grade, CGPA or validity period. Please verify the latest certificates with the college.",
     "SEACET states that it is approved by AICTE and affiliated to Visvesvaraya Technological University (VTU). It maintains IQAC and ISO standards. (Ask in deep for certificate details.)"),

    ("research innovation dean usha desai rd sih",
     "Dr Usha Desai is listed as Dean R&D and SIH SPOC. Research enquiries can be sent to research.cell@seaedu.ac.in or +91 9738923463.",
     "Dr Usha Desai is listed as Dean R&D and SIH SPOC. Enquiries: research.cell@seaedu.ac.in or +91 9738923463."),

    ("fee fees tuition payment",
     "The current fee amount is not published in the official SEACET fee information available. The AICTE mandatory-disclosure document refers to fees approved by the State Fee Committee but does not state a current rupee amount. Admissions are listed through CET, COMED-K, PGCET, GATE, KMAT and management quota; confirm the fee for your course and admission route with admissions at +91 7353945999 or 080 25613418.",
     "A current SEACET fee amount is not listed in the published information. Confirm your course and admission route with admissions at +91 7353945999 or 080 25613418."),

    ("timing timings time hours schedule",
     "Current college timings were not listed in the college information checked. Please confirm the schedule by calling +91 7353945999 or 080 25613418.",
     "Current college timings were not listed in the college information checked. Please confirm the schedule by calling +91 7353945999 or 080 25613418."),

    ("placement internship companies salary package",
     "SEACET states that it provides placement and internship support. Department pages mention companies including L&T ECC, Brigade, TCS, Cognizant, Infosys, Accenture, Samsung, HCL and others. Numerical placement summaries found on public directories should be verified directly with the college before use.",
     "SEACET provides placement support with companies including TCS, Cognizant, Infosys, Accenture, Samsung, and L&T. Contact +91 7353945999 for verified packages. (Ask in deep for company lists.)"),

    ("history established founded trust",
     "The college website says S.E.A College of Engineering and Technology was established in 2007 under the South East Asian Education Trust, which was established in 2000.",
     "The college website says S.E.A College of Engineering and Technology was established in 2007 under the South East Asian Education Trust, which was established in 2000."),

    ("vision mission values",
     "The college's stated vision is to provide quality professional education with values and ethics through research, innovation and academic excellence. Its mission includes academic excellence, a supportive teaching and learning environment, research and innovation, entrepreneurship, and stronger links between academia and industry.",
     "The college's stated vision is quality professional education with values, ethics, research, and innovation. (Ask in deep for mission points.)"),

    ("hello hi hey greetings",
     "Hello! Welcome to S.E.A College of Engineering and Technology. Ask me about courses, admissions, campus facilities or contact details.",
     "Hello! Welcome to S.E.A College of Engineering and Technology. Ask me about courses, admissions, campus facilities or contact details."),

    ("thanks thank",
     "You're welcome! Let me know if you have another question about the college.",
     "You're welcome! Let me know if you have another question about the college.")
]

legacy_answers = [
    ("admission apply join",
     "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in.",
     "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in."),
    ("fees fee structure payment",
     "The current fee amount is not published in the official SEACET fee information available. The AICTE mandatory-disclosure document refers to fees approved by the State Fee Committee but does not state a current rupee amount. Admissions are listed through CET, COMED-K, PGCET, GATE, KMAT and management quota; confirm the fee for your course and admission route with admissions at +91 7353945999 or 080 25613418.",
     "A current SEACET fee amount is not listed in the published information. Confirm your course and admission route with admissions at +91 7353945999 or 080 25613418."),
    ("timings time hours",
     "No general college office or class timetable is published on the official SEACET website. Please confirm the current schedule by calling +91 7353945999 or 080 25613418.",
     "No general college office or class timetable is published on the official SEACET website. Current college timings were not listed in the college information checked. Please confirm the current schedule by calling +91 7353945999 or 080 25613418."),
    ("contact phone email",
     "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in and seacetblr@gmail.com. Address: Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in. Contact page: https://seacet.edu.in/contact-us.html.",
     "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in. Address: Ayyappa Nagar, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in.")
]

# Update database
conn = sqlite3.connect(DB)
conn.execute("""
    CREATE TABLE IF NOT EXISTS faqs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keywords TEXT NOT NULL,
        answer TEXT NOT NULL,
        short_answer TEXT
    )
""")

# Check for short_answer column
cols = [r[1] for r in conn.execute("PRAGMA table_info(faqs)").fetchall()]
if "short_answer" not in cols:
    conn.execute("ALTER TABLE faqs ADD COLUMN short_answer TEXT")

for keywords, answer, short_answer in data:
    existing = conn.execute("SELECT id FROM faqs WHERE keywords = ? ORDER BY id LIMIT 1", (keywords,)).fetchone()
    if existing:
        conn.execute("UPDATE faqs SET answer = ?, short_answer = ? WHERE id = ?", (answer, short_answer, existing[0]))
        conn.execute("DELETE FROM faqs WHERE keywords = ? AND id != ?", (keywords, existing[0]))
    else:
        conn.execute("INSERT INTO faqs (keywords, answer, short_answer) VALUES (?, ?, ?)", (keywords, answer, short_answer))

for keywords, answer, short_answer in legacy_answers:
    existing = conn.execute("SELECT id FROM faqs WHERE keywords = ? ORDER BY id LIMIT 1", (keywords,)).fetchone()
    if existing:
        conn.execute("UPDATE faqs SET answer = ?, short_answer = ? WHERE id = ?", (answer, short_answer, existing[0]))
    else:
        conn.execute("INSERT INTO faqs (keywords, answer, short_answer) VALUES (?, ?, ?)", (keywords, answer, short_answer))

conn.commit()

# Dump all to faqs_json
rows = conn.execute("SELECT keywords, answer, short_answer FROM faqs").fetchall()
all_faqs = [{"keywords": r[0], "answer": r[1], "short_answer": r[2] or r[1]} for r in rows]
with open("static/faqs.json", "w", encoding="utf-8") as f:
    json.dump(all_faqs, f, indent=2, ensure_ascii=False)

print(f"Successfully updated database and static/faqs.json ({len(all_faqs)} entries)")
conn.close()
