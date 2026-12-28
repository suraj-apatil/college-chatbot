/* S.E.A College Assistant Engine - Client-side & Serverless 24/7 Engine */
(function (root, factory) {
    if (typeof module === 'object' && module.exports) {
        module.exports = factory();
    } else {
        root.CollegeChatEngine = factory();
    }
}(typeof self !== 'undefined' ? self : this, function () {
    'use strict';

    var STOP_WORDS = new Set([
        'a', 'an', 'the', 'is', 'are', 'do', 'does', 'can', 'could', 'would',
        'you', 'me', 'my', 'your', 'our', 'i', 'we', 'it', 'this', 'that',
        'what', 'which', 'who', 'when', 'why', 'how', 'tell', 'please',
        'about', 'and', 'or', 'to', 'for', 'of', 'in', 'on', 'at', 'with',
        'there', 'have', 'has', 'be', 'any', 'some', 'information', 'details',
        'college', 'sea', 'seacet'
    ]);

    var COLLEGE_REFERENCE_PATTERN = /\b(?:college|seacet|s\.e\.a)\b/i;
    var COLLEGE_CONTEXT_PATTERN = /\b(?:admissions?|addresses?|branches?|campus|canteen|classrooms?|contacts?|courses?|departments?|facilit(?:y|ies)|fees?|facult(?:y|ies)|greenery|hostels?|labs?|locations?|pools?|placements?|programs?|sports?|swimming|university|universities|vtu)\b/i;
    var COMPARISON_TERMS = new Set(['best', 'better', 'compare', 'comparison', 'rank', 'ranking', 'top']);
    var COURSE_TERMS = new Set(['aiml', 'aids', 'branch', 'branche', 'course', 'cse', 'department', 'program']);
    var IMAGE_REQUEST_PATTERN = /\b(?:images?|photos?|pictures?|gallery)\b/i;
    var DEEP_QUERY_PATTERN = /\b(?:deep|deeply|detail|detailed|details|elaborate|explain|complete|full|everything|in-depth|more)\b/i;
    var MAP_REQUEST_PATTERN = /\b(?:maps?|directions?|navigate|location|address|where\s+(?:is|are)\s+(?:the\s+)?(?:college|seacet)|how\s+(?:to\s+reach|do\s+i\s+get\s+to)\s+(?:the\s+)?(?:college|seacet|campus))\b/i;
    var POSITIVE_COLLEGE_QUERY_PATTERN = /\b(?:how\s+(?:is|are)\s+(?:the\s+)?(?:college|seacet|s\.e\.a)(?:\s+(?:doing|good|great|overall|environment))?|is\s+(?:the\s+)?(?:college|seacet)\s+(?:good|great|bad)|(?:good|great)\s+(?:college|choice)|college\s+(?:life|experience|quality|environment|review)|(?:overall|general)\s+(?:college|impression)|tell\s+me\s+about\s+(?:the\s+)?college|describe\s+(?:the\s+)?college|what\s+is\s+(?:the\s+)?college\s+like)\b/i;
    var RAGGING_QUERY_PATTERN = /\b(?:anti[\s-]?ragging|ragging|ragged|bullying)\b/i;

    var UNKNOWN_COLLEGE_ANSWER =
        "I don't have that information. Contact the college at +91 7353945999 or 080 25613418.";

    var OUT_OF_SCOPE_ANSWER =
        "I can help with S.E.A. College courses, admissions, facilities, and contact details.";

    var COLLEGE_IMAGES = {
        building: {
            url: 'https://seacet.edu.in/images/clgbldg.jpg',
            caption: 'College building',
            alt: 'S.E.A College building and landscaped grounds'
        },
        hostel: {
            url: 'https://seacet.edu.in/images/hostel1.jpg',
            caption: 'Hostel',
            alt: 'S.E.A College hostel accommodation'
        },
        hostel_second: {
            url: 'https://seacet.edu.in/images/hostel2.jpg',
            caption: 'Hostel campus',
            alt: 'S.E.A College hostel building'
        },
        transport: {
            url: 'https://seacet.edu.in/images/bus1.jpg',
            caption: 'College transport',
            alt: 'S.E.A College transport bus'
        },
        auditorium: {
            url: 'https://seacet.edu.in/images/auditorium.jpg',
            caption: 'Auditorium',
            alt: 'S.E.A College auditorium'
        },
        campus: {
            url: 'https://seacet.edu.in/images/gallery/infra1.jpg',
            caption: 'Campus greenery',
            alt: 'Green landscaped grounds at the college'
        },
        library: {
            url: 'https://seacet.edu.in/images/gallery/lib1.jpg',
            caption: 'Library',
            alt: 'Students in the college library'
        },
        computer_lab: {
            url: 'https://seacet.edu.in/images/gallery/clab1.jpg',
            caption: 'Computer laboratory',
            alt: 'Students working in a computer laboratory'
        },
        science_lab: {
            url: 'https://seacet.edu.in/images/gallery/lab1.jpg',
            caption: 'Laboratory',
            alt: 'Students working with laboratory equipment'
        },
        event: {
            url: 'https://seacet.edu.in/images/gallery/event1.jpg',
            caption: 'College event',
            alt: 'A college event on campus'
        }
    };

    var COLLEGE_MAP = {
        url: 'https://www.google.com/maps/search/?api=1&query=S.E.A+College+of+Engineering+and+Technology%2C+Ayyappa+Nagar%2C+Devasandra+Main+Road%2C+K.R.+Puram%2C+Bengaluru+560049',
        address: 'Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049'
    };

    var FAQS = [
  {
    "keywords": "admission apply join",
    "answer": "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in.",
    "short_answer": "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in."
  },
  {
    "keywords": "fees fee structure payment",
    "answer": "The current fee amount is not published in the official SEACET fee information available. The AICTE mandatory-disclosure document refers to fees approved by the State Fee Committee but does not state a current rupee amount. Admissions are listed through CET, COMED-K, PGCET, GATE, KMAT and management quota; confirm the fee for your course and admission route with admissions at +91 7353945999 or 080 25613418.",
    "short_answer": "A current SEACET fee amount is not listed in the published information. Confirm your course and admission route with admissions at +91 7353945999 or 080 25613418."
  },
  {
    "keywords": "timings time hours",
    "answer": "No general college office or class timetable is published on the official SEACET website. Please confirm the current schedule by calling +91 7353945999 or 080 25613418.",
    "short_answer": "No general college office or class timetable is published on the official SEACET website. Current college timings were not listed in the college information checked. Please confirm the current schedule by calling +91 7353945999 or 080 25613418."
  },
  {
    "keywords": "contact phone email",
    "answer": "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in and seacetblr@gmail.com. Address: Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in. Contact page: https://seacet.edu.in/contact-us.html.",
    "short_answer": "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in. Address: Ayyappa Nagar, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in."
  },
  {
    "keywords": "college name identity",
    "answer": "The college name is S.E.A College of Engineering and Technology.",
    "short_answer": "The college name is S.E.A College of Engineering and Technology (SEACET)."
  },
  {
    "keywords": "university vtu affiliation",
    "answer": "S.E.A College of Engineering and Technology runs under Visvesvaraya Technological University (VTU).",
    "short_answer": "SEACET is affiliated with Visvesvaraya Technological University (VTU) and approved by AICTE."
  },
  {
    "keywords": "campus acres area size",
    "answer": "The S.E.A College of Engineering and Technology campus is around 45 acres.",
    "short_answer": "The S.E.A College of Engineering and Technology campus is around 45 acres in K.R. Puram, Bengaluru."
  },
  {
    "keywords": "classroom classrooms smartboard smart boards",
    "answer": "The classrooms have smart boards. The campus also has well-maintained laboratories.",
    "short_answer": "The classrooms have smart boards. The campus also has well-maintained laboratories."
  },
  {
    "keywords": "labs laboratory",
    "answer": "The college has well-maintained laboratories and classrooms equipped with smart boards.",
    "short_answer": "The college has well-maintained laboratories and classrooms equipped with smart boards."
  },
  {
    "keywords": "faculty teachers staff",
    "answer": "The S.E.A Group of Institutions' admissions page advertises 600+ experienced faculty across the group. This is a group-wide figure, not a current headcount for S.E.A College of Engineering and Technology alone; a SEACET-only total is not published in the official information checked. For college-specific staffing details, contact +91 7353945999.",
    "short_answer": "The S.E.A Group advertises 600+ faculty group-wide; a current SEACET-only faculty count is not published. Call +91 7353945999 for college-specific details."
  },
  {
    "keywords": "placement placements career jobs",
    "answer": "The college website describes its placement support and placement track record. For current placement statistics, recruiters or placement contacts, please ask the college directly: +91 7353945999 or 080 25613418.",
    "short_answer": "SEACET provides placement support and training. For current placement statistics or recruiters, contact +91 7353945999 or 080 25613418. (Ask in deep for company lists.)"
  },
  {
    "keywords": "sports cricket volleyball volyball kabaddi activities",
    "answer": "Sports activities at the college include cricket, volleyball and kabaddi, among others.",
    "short_answer": "Sports activities at the college include cricket, volleyball and kabaddi, among others."
  },
  {
    "keywords": "canteen cafeteria food",
    "answer": "The campus has a large canteen.",
    "short_answer": "The campus has a large canteen serving hygienic meals and refreshments."
  },
  {
    "keywords": "greenery garden seating sitting space environment",
    "answer": "The campus has plenty of greenery and good space for students to sit.",
    "short_answer": "The campus has plenty of greenery and good space for students to sit and study outdoors."
  },
  {
    "keywords": "college overview introduction",
    "answer": "S.E.A College of Engineering and Technology (SEACET) was established in 2007 under the South East Asian Education Trust. It runs under Visvesvaraya Technological University (VTU) and is located in Ayyappa Nagar, K.R. Puram, Bengaluru Urban. The campus is around 45 acres. Programs listed on the college website include CSE, ISE, ECE, Mechanical Engineering, Civil Engineering, AI&ML, AI&DS, CSE (IoT and Cyber Security including Blockchain Technology), M.Tech in VLSI and CSE, and MBA. Campus features shared by the college include smart-board classrooms, well-maintained labs, faculty support, placements, sports, a large canteen, seating space and greenery.",
    "short_answer": "S.E.A College of Engineering and Technology (SEACET), established in 2007 under VTU, has a 45-acre green campus in K.R. Puram, Bengaluru. It offers B.E. programs in CSE, ISE, ECE, Mechanical, Civil, AI&ML, AI&DS, IoT/Blockchain, plus M.Tech and MBA. (Ask in deep for complete overview.)"
  },
  {
    "keywords": "location address place where located bangalore bengaluru ayyappa kr puram",
    "answer": "S.E.A College of Engineering and Technology is at Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India.",
    "short_answer": "S.E.A College of Engineering and Technology is at Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India."
  },
  {
    "keywords": "courses departments branches course programs cse aiml aids ai ml ds ece mechanical iot ise civil mba mtech",
    "answer": "The college website lists these programs: Computer Science and Engineering (CSE), Information Science and Engineering (ISE), Electronics and Communication Engineering (ECE), Mechanical Engineering, Civil Engineering, Artificial Intelligence and Machine Learning (AI&ML), Artificial Intelligence and Data Science (AI&DS), CSE (IoT and Cyber Security including Blockchain Technology), M.Tech in VLSI and CSE, and MBA. It also lists research programs in CSE, Mechanical Engineering, ECE, MBA and Chemistry. See https://seacet.edu.in for current program details.",
    "short_answer": "The college website lists these programs: Computer Science and Engineering (CSE), Information Science and Engineering (ISE), Electronics and Communication Engineering (ECE), Mechanical Engineering, Civil Engineering, Artificial Intelligence and Machine Learning (AI&ML), AI&DS, CSE (IoT/Cyber Security/Blockchain), M.Tech and MBA. (Ask in deep for intake seats and research programs.)"
  },
  {
    "keywords": "contact contacts phone telephone number email address website",
    "answer": "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in and seacetblr@gmail.com. Address: Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049, India. Official website: https://seacet.edu.in. Contact page: https://seacet.edu.in/contact-us.html.",
    "short_answer": "Contact S.E.A College of Engineering and Technology at +91 7353945999 or 080 25613418. Emails: seaeduinfo@seaedu.ac.in. Address: Ayyappa Nagar, K.R. Puram, Bengaluru - 560049. Website: https://seacet.edu.in."
  },
  {
    "keywords": "admission admissions apply application enrollment",
    "answer": "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and current seat availability, contact +91 7353945999 or 080 25613418, or visit https://seacet.edu.in.",
    "short_answer": "The college website currently announces admissions for the 2026-27 batch. For eligibility, application steps and seat availability, contact +91 7353945999 or visit https://seacet.edu.in."
  },
  {
    "keywords": "fee fees tuition payment",
    "answer": "The current fee amount is not published in the official SEACET fee information available. The AICTE mandatory-disclosure document refers to fees approved by the State Fee Committee but does not state a current rupee amount. Admissions are listed through CET, COMED-K, PGCET, GATE, KMAT and management quota; confirm the fee for your course and admission route with admissions at +91 7353945999 or 080 25613418.",
    "short_answer": "A current SEACET fee amount is not listed in the published information. Confirm your course and admission route with admissions at +91 7353945999 or 080 25613418."
  },
  {
    "keywords": "timing timings time hours schedule",
    "answer": "Current college timings were not listed in the college information checked. Please confirm the schedule by calling +91 7353945999 or 080 25613418.",
    "short_answer": "Current college timings were not listed in the college information checked. Please confirm the schedule by calling +91 7353945999 or 080 25613418."
  },
  {
    "keywords": "history established founded trust",
    "answer": "The college website says S.E.A College of Engineering and Technology was established in 2007 under the South East Asian Education Trust, which was established in 2000.",
    "short_answer": "The college website says S.E.A College of Engineering and Technology was established in 2007 under the South East Asian Education Trust, which was established in 2000."
  },
  {
    "keywords": "vision mission values",
    "answer": "The college's stated vision is to provide quality professional education with values and ethics through research, innovation and academic excellence. Its mission includes academic excellence, a supportive teaching and learning environment, research and innovation, entrepreneurship, and stronger links between academia and industry.",
    "short_answer": "The college's stated vision is quality professional education with values, ethics, research, and innovation. (Ask in deep for mission points.)"
  },
  {
    "keywords": "hello hi hey greetings",
    "answer": "Hello! Welcome to S.E.A College of Engineering and Technology. Ask me about courses, admissions, campus facilities or contact details.",
    "short_answer": "Hello! Welcome to S.E.A College of Engineering and Technology. Ask me about courses, admissions, campus facilities or contact details."
  },
  {
    "keywords": "thanks thank",
    "answer": "You're welcome! Let me know if you have another question about the college.",
    "short_answer": "You're welcome! Let me know if you have another question about the college."
  },
  {
    "keywords": "facilities infrastructure amenities",
    "answer": "Campus facilities include classrooms with smart boards, well-maintained laboratories, faculty support, placement assistance, sports such as cricket, volleyball and kabaddi, a large canteen, seating areas and greenery.",
    "short_answer": "Campus facilities include classrooms with smart boards, well-maintained laboratories, sports grounds, a large canteen, seating areas, and greenery. (Ask in deep for details.)"
  },
  {
    "keywords": "agricultural engineering ae course branch",
    "answer": "S.E.A College of Engineering and Technology also lists a B.E. program in Agricultural Engineering. The listed approved intake is 30 students annually. Official department page: https://seacet.edu.in/agricultural-engineering.html.",
    "short_answer": "SEACET lists a B.E. program in Agricultural Engineering with an approved annual intake of 30 students. Details: https://seacet.edu.in/agricultural-engineering.html"
  },
  {
    "keywords": "approved intake seats annual students cse ise ece mechanical civil aiml aids iot mba mtech",
    "answer": "SEACET's listed approved intake is 567 students per year: CSE 120, ISE 60, ECE 60, Mechanical 30, Civil 30, AIML 60, CSE (IoT/Cyber Security/Blockchain) 60, AI and Data Science 60, Agricultural Engineering 30, MBA 60, M.Tech CSE 9, and M.Tech VLSI/Embedded Systems 18.",
    "short_answer": "SEACET's approved intake is 567 students per year across its listed B.E., M.Tech and MBA programs."
  },
  {
    "keywords": "principal head principal doctor yogesh narayana",
    "answer": "The governing-council page currently lists Dr Yogesh G.S as Principal and Member Secretary. Some older homepage, alumni and event pages still show Dr B. Venkata Narayana as Principal. Because the website contains conflicting records, please confirm the current principal through the college office: +91 7353945999.",
    "short_answer": "The governing-council page lists Dr Yogesh G.S as Principal and Member Secretary. Confirm with the college office at +91 7353945999. (Ask in deep for leadership history.)"
  },
  {
    "keywords": "hod heads departments faculty cse ise ece mechanical civil basic science mba",
    "answer": "The official homepage currently publishes these HODs: Mr Sukesh H.A (CSE), Dr Nijaguna G.S (ISE), Dr Pradeep Kumar N.S (ECE), Dr Suresha P (Mechanical), Mr Nishanth L (Civil), Mrs N. Gayathri Sendil (Basic Science), and Dr S.B. Anil Kumar (MBA). The governing-council page lists Dr Pradeep Kumar N.S as HOD ECE. Please contact the college to confirm current department leadership because some older website sections appear stale.",
    "short_answer": "Department HODs include Mr Sukesh H.A (CSE), Dr Nijaguna G.S (ISE), Dr Pradeep Kumar N.S (ECE), Dr Suresha P (Mechanical), and Mr Nishanth L (Civil). (Ask in deep for all department heads.)"
  },
  {
    "keywords": "placement director chidananda prasad",
    "answer": "Dr Chidananda Prasad is listed as Placement Director on the official governing-council page: https://seacet.edu.in/governing-council.html",
    "short_answer": "Dr Chidananda Prasad is listed as Placement Director on the official governing-council page: https://seacet.edu.in/governing-council.html"
  },
  {
    "keywords": "chairman secretary ceo joint treasurer governing trust leadership krishnappa",
    "answer": "Official governing-council leadership includes Mrs Manjula A. Krishnappa (Chairman), Sri D.T. Srinivasa (Secretary), Smt. Poornima K (CEO, SEAET), Smt. Anupama K (Joint Secretary and Treasurer), and Dr K. Viyyanna Rao (Director, SEAET).",
    "short_answer": "Trust leadership includes Mrs Manjula A. Krishnappa (Chairman), Sri D.T. Srinivasa (Secretary), Smt. Poornima K (CEO), and Smt. Anupama K (Joint Secretary). (Ask in deep for full board.)"
  },
  {
    "keywords": "hostel hostels boarding accommodation girls boys",
    "answer": "SEACET lists one girls' hostel and two boys' hostels. The hostel information describes approximately 530 male and 400 female boarders, shared rooms, a vegetarian mess, yoga and meditation facilities, a guest room and an internet browsing centre. For current rooms, fees and availability, contact +91 7353945999.",
    "short_answer": "SEACET lists one girls' hostel and two boys' hostels on campus with vegetarian mess, Wi-Fi, and security. Contact +91 7353945999 for availability. (Ask in deep for capacity and amenities details.)"
  },
  {
    "keywords": "library books journals digital opac journal",
    "answer": "The official library page describes a 5,000 sq. m. facility, 23,562 print books, 5,166 titles, OPAC/DDC classification, EasyLib automation, 25 digital-library workstations, DELNET membership and 627 bound journal volumes. It also claims access to more than 7,000 international e-journals and 10,000+ open-access e-books.",
    "short_answer": "The central library covers 5,000 sq. m. with over 23,500 print books, DELNET digital access, and digital workstations. (Ask in deep for full library statistics.)"
  },
  {
    "keywords": "transport bus buses vehicles routes transport manager subramani",
    "answer": "The college lists 35 buses and 5 mini vehicles, with routes across areas including Hosmat/Shanthinagar, JP Nagar, Jayanagar, Koramangala, Ulsoor, Marathahalli, Yeshwanthpur, Malleshwaram, Banaswadi and Ramamurthy Nagar. The transport manager listed is Mr Subramani M, +91 991 644 5588.",
    "short_answer": "SEACET operates 35 buses across Bengaluru. Transport Manager: Mr Subramani M, +91 991 644 5588. (Ask in deep for route details.)"
  },
  {
    "keywords": "auditorium seminar auditorium seats cultural",
    "answer": "Campus facilities include an air-conditioned auditorium with 250 seats, a multipurpose auditorium with 2,000 seats and a smaller auditorium with 750 seats.",
    "short_answer": "Campus facilities include an air-conditioned 250-seat seminar hall, a 750-seat auditorium, and a 2,000-seat multipurpose auditorium."
  },
  {
    "keywords": "admission portal online apply admissions seaedu",
    "answer": "Applications are handled through the SEA Admissions portal: https://www.admissions.seaedu.ac.in/. The official website currently announces admissions for the 2026-27 batch. Contact +91 7353945999 or 080 25613418 for eligibility, seats and the latest process.",
    "short_answer": "Online applications are submitted via the SEA Admissions portal: https://www.admissions.seaedu.ac.in/. Helpline: +91 7353945999."
  },
  {
    "keywords": "accreditation naac iqac iso aicte ai cte approval affiliation vtu",
    "answer": "SEACET states that it is approved by AICTE and the Government of Karnataka and affiliated to Visvesvaraya Technological University (VTU), Belagavi. The website displays NAAC, ISO and IQAC information, but it does not publish a clear current NAAC grade, CGPA or validity period. Please verify the latest certificates with the college.",
    "short_answer": "SEACET states that it is approved by AICTE and affiliated to Visvesvaraya Technological University (VTU). It maintains IQAC and ISO standards. (Ask in deep for certificate details.)"
  },
  {
    "keywords": "research innovation dean usha desai rd sih",
    "answer": "Dr Usha Desai is listed as Dean R&D and SIH SPOC. Research enquiries can be sent to research.cell@seaedu.ac.in or +91 9738923463.",
    "short_answer": "Dr Usha Desai is listed as Dean R&D and SIH SPOC. Enquiries: research.cell@seaedu.ac.in or +91 9738923463."
  },
  {
    "keywords": "placement internship companies salary package",
    "answer": "SEACET states that it provides placement and internship support. Department pages mention companies including L&T ECC, Brigade, TCS, Cognizant, Infosys, Accenture, Samsung, HCL and others. Numerical placement summaries found on public directories should be verified directly with the college before use.",
    "short_answer": "SEACET provides placement support with companies including TCS, Cognizant, Infosys, Accenture, Samsung, and L&T. Contact +91 7353945999 for verified packages. (Ask in deep for company lists.)"
  }
];

    function isDeepRequest(text) {
        return DEEP_QUERY_PATTERN.test(text || '');
    }

    function cleanAnswer(answer) {
        var replacements = [
            [/Programs listed on the college website include /i, 'Programs include '],
            [/The college website lists these programs: /i, 'Programs offered: '],
            [/The college website currently announces admissions for the /i, 'Admissions for the '],
            [/The official website currently announces admissions for the /i, 'Admissions for the '],
            [/The college website says /i, ''],
            [/The official (?:SEACET )?website does not publish a current fee schedule\. Current fee amounts were not available in the college information checked\./i, "Current fees aren't available."],
            [/Current fee amounts were not available in the college information checked\./i, "Current fees aren't available."],
            [/Current college timings were not listed in the college information checked\./i, "College timings aren't available."],
            [/No general college office or class timetable is published on the official SEACET website\./i, "College hours aren't listed."],
            [/The college website describes its placement support and placement track record\./i, 'SEACET offers placement support.'],
            [/The governing-council page currently lists Dr Yogesh G\.S as Principal and Member Secretary\. Some older homepage, alumni and event pages still show Dr B\. Venkata Narayana as Principal\. Because the website contains conflicting records, please confirm the current principal through the college office: \+91 7353945999\./i, 'Dr Yogesh G.S is the Principal. Confirm with the college office at +91 7353945999.'],
            [/The governing-council page currently lists Dr Yogesh G\.S as Principal/i, 'Dr Yogesh G.S is the Principal'],
            [/The governing-council page lists Dr Yogesh G\.S as Principal/i, 'Dr Yogesh G.S is the Principal'],
            [/Dr Chidananda Prasad is listed as Placement Director on the official governing-council page:.*/i, 'Dr Chidananda Prasad is the Placement Director.'],
            [/The official homepage currently publishes these HODs: /i, 'HODs include: '],
            [/The governing-council page lists Dr Pradeep Kumar N\.S as HOD ECE\./i, ''],
            [/Please contact the college to confirm current department leadership because some older website sections appear stale\./i, 'Confirm current department heads with the college.'],
            [/The official library page describes a /i, 'The library has a '],
            [/The website displays NAAC, ISO and IQAC information, but it does not publish a clear current NAAC grade, CGPA or validity period\./i, "SEACET has NAAC, ISO and IQAC information, but its current NAAC grade and validity period aren't specified."],
            [/The official SEACET website does not publish a current quota-wise fee schedule or scholarship table\./i, "Current fee and scholarship details aren't available."],
            [/SEACET states that it /i, 'SEACET '],
            [/Campus features shared by the college include /i, 'Campus features include '],
            [/Department pages mention companies including /i, 'Companies include '],
            [/Numerical placement summaries found on public directories should be verified directly with the college before use\./i, 'Ask the college for current placement statistics.'],
            [/The hostel information describes /i, 'Hostels include '],
            [/The college lists annual approved intakes as: /i, 'Annual approved intakes: '],
            [/The listed approved intake is /i, 'Approved intake: '],
            [/SEACET lists one girls' hostel and two boys' hostels/i, "SEACET has one girls' hostel and two boys' hostels"],
            [/SEACET lists a B\.E\. program in/i, 'SEACET offers a B.E. program in'],
            [/S\.E\.A College of Engineering and Technology also lists a B\.E\. program in/i, 'S.E.A College of Engineering and Technology offers a B.E. program in'],
            [/Dr Usha Desai is listed as Dean R&D and SIH SPOC\./i, 'Dr Usha Desai is Dean R&D and SIH SPOC.'],
            [/Please contact admissions at (\+91 7353945999 or 080 25613418) for the latest tuition, university and quota-wise fee details\./i, 'Call admissions at $1.'],
            [/Please contact the college for the latest fee structure at (\+91 7353945999 or 080 25613418)\./i, 'Call admissions at $1.'],
            [/\s+(?:See|Details):\s*https?:\/\/\S+/i, '']
        ];
        answer = answer.replace(/\s*\(ask in deep[^)]*\)/gi, '');
        for (var i = 0; i < replacements.length; i++) {
            answer = answer.replace(replacements[i][0], replacements[i][1]);
        }
        answer = answer.replace(/\s+(?:official )?website:\s*https?:\/\/\S+\.?/i, '');
        answer = answer.replace(/\s+(?:official )?(?:department )?page:\s*https?:\/\/\S+\.?/i, '');
        answer = answer.replace(/\s+contact page:\s*https?:\/\/\S+\.?/i, '');
        answer = answer.replace(/College hours aren't listed\.\s*College timings aren't available\./i, "College hours aren't listed.");
        return answer.replace(/\s+/g, ' ').trim();
    }

    function normalizeWords(text) {
        if (!text || typeof text !== 'string') return new Set();
        var matches = text.toLowerCase().match(/[a-z]+/g) || [];
        var words = new Set();
        for (var i = 0; i < matches.length; i++) {
            var word = matches[i];
            if (word.length > 1 && !STOP_WORDS.has(word)) {
                var stemmed = (word.endsWith('s') && word.length > 3 && word !== 'campus')
                    ? word.slice(0, -1)
                    : word;
                if (stemmed.length > 1 && !STOP_WORDS.has(stemmed)) {
                    words.add(stemmed);
                }
            }
        }
        return words;
    }

    function hasIntersection(setA, setB) {
        for (var item of setA) {
            if (setB.has(item)) return true;
        }
        return false;
    }

    function countIntersection(setA, setB) {
        var count = 0;
        for (var item of setA) {
            if (setB.has(item)) count++;
        }
        return count;
    }

    function isImageRequest(question) {
        return IMAGE_REQUEST_PATTERN.test(question);
    }

    function isMapRequest(question) {
        return MAP_REQUEST_PATTERN.test(question || '');
    }

    function getCollegeImages(question) {
        var words = normalizeWords(question);
        var selected;
        if (words.has('hostel') || words.has('hostels')) {
            selected = ['hostel', 'hostel_second'];
        } else if (words.has('transport') || words.has('bus')) {
            selected = ['transport'];
        } else if (words.has('auditorium')) {
            selected = ['auditorium'];
        } else if (words.has('library')) {
            selected = ['library'];
        } else if (words.has('computer') || words.has('cse')) {
            selected = ['computer_lab'];
        } else if (words.has('science') && (words.has('lab') || words.has('laboratory') || words.has('laboratorie'))) {
            selected = ['science_lab'];
        } else if (words.has('lab') || words.has('laboratory') || words.has('laboratorie')) {
            selected = ['computer_lab', 'science_lab'];
        } else if (words.has('event') || words.has('sport') || words.has('activity')) {
            selected = ['event'];
        } else if (words.has('campus') || words.has('building') || words.has('infrastructure')) {
            selected = ['building', 'campus'];
        } else {
            selected = ['building', 'campus', 'library', 'computer_lab'];
        }
        return selected.map(function(key) { return COLLEGE_IMAGES[key]; });
    }

    function getPositiveCollegeOverview() {
        return "SEACET offers a positive learning environment with VTU affiliation, " +
            "a spacious campus, varied engineering and management programs, " +
            "smart classrooms, laboratories, sports, a canteen and student support facilities. " +
            "The best fit depends on your course interests, budget and career goals, " +
            "so visit the campus or call admissions at +91 7353945999 for current details.";
    }

    function getRaggingResponse() {
        return "SEACET aims to foster a respectful, safe and peaceful environment for every student, " +
            "and concerns about ragging should be taken seriously. I don't have verified current " +
            "information to guarantee that ragging never occurs. If you are concerned about an " +
            "incident, contact the college office at +91 7353945999 or 080 25613418 and ask for " +
            "the anti-ragging committee. If someone is in immediate danger, contact local " +
            "emergency services.";
    }

    function getAnswer(question) {
        if (isMapRequest(question)) {
            return "S.E.A College of Engineering and Technology is at " +
                COLLEGE_MAP.address + ".";
        }

        var isDeep = isDeepRequest(question);
        var words = normalizeWords(question);
        if (words.size === 0) {
            if (COLLEGE_REFERENCE_PATTERN.test(question)) {
                words = new Set(['overview']);
            } else {
                return OUT_OF_SCOPE_ANSWER;
            }
        }

        if (RAGGING_QUERY_PATTERN.test(question)) {
            return getRaggingResponse();
        }

        if (POSITIVE_COLLEGE_QUERY_PATTERN.test(question)) {
            return getPositiveCollegeOverview();
        }

        if (hasIntersection(words, COMPARISON_TERMS) && hasIntersection(words, COURSE_TERMS)) {
            var courses = cleanAnswer(getAnswer(isDeep ? 'courses in deep' : 'courses'));
            return (
                "There is no single best branch; it depends on your interests. " +
                "Programs include:\n\n" +
                courses
            );
        }

        var scoredAnswers = [];
        for (var i = 0; i < FAQS.length; i++) {
            var item = FAQS[i];
            var keywordList = normalizeWords(item.keywords);
            var matchedWords = [];
            keywordList.forEach(function(word) {
                if (words.has(word)) matchedWords.push(word);
            });
            var score = matchedWords.length;
            if (score > 0) {
                var chosen = isDeep ? item.answer : (item.short_answer || item.answer);
                scoredAnswers.push({
                    score: score,
                    matchedWords: matchedWords,
                    answer: chosen
                });
            }
        }

        if (scoredAnswers.length > 0) {
            var bestScore = 0;
            for (var j = 0; j < scoredAnswers.length; j++) {
                if (scoredAnswers[j].score > bestScore) {
                    bestScore = scoredAnswers[j].score;
                }
            }
            var matchedAnswers = [];
            var coveredWords = new Set();
            for (var k = 0; k < scoredAnswers.length; k++) {
                var result = scoredAnswers[k];
                var overlapsPrevious = result.matchedWords.some(function(word) {
                    return coveredWords.has(word);
                });
                if (result.score === bestScore && !overlapsPrevious && matchedAnswers.indexOf(result.answer) === -1) {
                    matchedAnswers.push(result.answer);
                    result.matchedWords.forEach(function(word) {
                        coveredWords.add(word);
                    });
                }
            }
            return matchedAnswers.map(cleanAnswer).join('\n\n');
        }

        if (COLLEGE_CONTEXT_PATTERN.test(question) || COLLEGE_REFERENCE_PATTERN.test(question)) {
            return UNKNOWN_COLLEGE_ANSWER;
        }
        return OUT_OF_SCOPE_ANSWER;
    }

    function processChat(message) {
        var question = (typeof message === 'string' ? message : '').trim();
        if (!question) {
            return {
                answer: 'What would you like to know about the college?',
                images: []
            };
        }
        if (isImageRequest(question)) {
            return {
                answer: 'Here are the requested college photos.',
                images: getCollegeImages(question)
            };
        }
        var answer = getAnswer(question);
        var result = {
            answer: answer,
            images: []
        };
        if (isMapRequest(question)) {
            result.map = COLLEGE_MAP;
        }
        return result;
    }

    return {
        STOP_WORDS: STOP_WORDS,
        FAQS: FAQS,
        COLLEGE_IMAGES: COLLEGE_IMAGES,
        COLLEGE_MAP: COLLEGE_MAP,
        normalizeWords: normalizeWords,
        isImageRequest: isImageRequest,
        isMapRequest: isMapRequest,
        isDeepRequest: isDeepRequest,
        getCollegeImages: getCollegeImages,
        getAnswer: getAnswer,
        processChat: processChat
    };
}));
