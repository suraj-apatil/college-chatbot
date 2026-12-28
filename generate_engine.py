import json
import sqlite3

conn = sqlite3.connect('college chatbot/college.db')
rows = conn.execute('SELECT keywords, answer, short_answer FROM faqs').fetchall()
faqs_data = [{'keywords': r[0], 'answer': r[1], 'short_answer': r[2] or r[1]} for r in rows]
faqs_json = json.dumps(faqs_data, indent=2, ensure_ascii=False)

template = """/* S.E.A College Assistant Engine - Client-side & Serverless 24/7 Engine */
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

    var COLLEGE_REFERENCE_PATTERN = /\\b(?:college|seacet|s\\.e\\.a)\\b/i;
    var COLLEGE_CONTEXT_PATTERN = /\\b(?:admissions?|addresses?|branches?|campus|canteen|classrooms?|contacts?|courses?|departments?|facilit(?:y|ies)|fees?|facult(?:y|ies)|greenery|hostels?|labs?|locations?|pools?|placements?|programs?|sports?|swimming|university|universities|vtu)\\b/i;
    var COMPARISON_TERMS = new Set(['best', 'better', 'compare', 'comparison', 'rank', 'ranking', 'top']);
    var COURSE_TERMS = new Set(['aiml', 'aids', 'branch', 'branche', 'course', 'cse', 'department', 'program']);
    var IMAGE_REQUEST_PATTERN = /\\b(?:images?|photos?|pictures?|gallery)\\b/i;
    var DEEP_QUERY_PATTERN = /\\b(?:deep|deeply|detail|detailed|details|elaborate|explain|complete|full|everything|in-depth|more)\\b/i;
    var MAP_REQUEST_PATTERN = /\\b(?:maps?|directions?|navigate|location|address|where\\s+(?:is|are)\\s+(?:the\\s+)?(?:college|seacet)|how\\s+(?:to\\s+reach|do\\s+i\\s+get\\s+to)\\s+(?:the\\s+)?(?:college|seacet|campus))\\b/i;
    var POSITIVE_COLLEGE_QUERY_PATTERN = /\\b(?:how\\s+(?:is|are)\\s+(?:the\\s+)?(?:college|seacet|s\\.e\\.a)(?:\\s+(?:doing|good|great|overall|environment))?|is\\s+(?:the\\s+)?(?:college|seacet)\\s+(?:good|great|bad)|(?:good|great)\\s+(?:college|choice)|college\\s+(?:life|experience|quality|environment|review)|(?:overall|general)\\s+(?:college|impression)|tell\\s+me\\s+about\\s+(?:the\\s+)?college|describe\\s+(?:the\\s+)?college|what\\s+is\\s+(?:the\\s+)?college\\s+like)\\b/i;
    var RAGGING_QUERY_PATTERN = /\\b(?:anti[\\s-]?ragging|ragging|ragged|bullying)\\b/i;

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

    var FAQS = __FAQS_JSON__;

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
            [/The official (?:SEACET )?website does not publish a current fee schedule\\. Current fee amounts were not available in the college information checked\\./i, "Current fees aren't available."],
            [/Current fee amounts were not available in the college information checked\\./i, "Current fees aren't available."],
            [/Current college timings were not listed in the college information checked\\./i, "College timings aren't available."],
            [/No general college office or class timetable is published on the official SEACET website\\./i, "College hours aren't listed."],
            [/The college website describes its placement support and placement track record\\./i, 'SEACET offers placement support.'],
            [/The governing-council page currently lists Dr Yogesh G\\.S as Principal and Member Secretary\\. Some older homepage, alumni and event pages still show Dr B\\. Venkata Narayana as Principal\\. Because the website contains conflicting records, please confirm the current principal through the college office: \\+91 7353945999\\./i, 'Dr Yogesh G.S is the Principal. Confirm with the college office at +91 7353945999.'],
            [/The governing-council page currently lists Dr Yogesh G\\.S as Principal/i, 'Dr Yogesh G.S is the Principal'],
            [/The governing-council page lists Dr Yogesh G\\.S as Principal/i, 'Dr Yogesh G.S is the Principal'],
            [/Dr Chidananda Prasad is listed as Placement Director on the official governing-council page:.*/i, 'Dr Chidananda Prasad is the Placement Director.'],
            [/The official homepage currently publishes these HODs: /i, 'HODs include: '],
            [/The governing-council page lists Dr Pradeep Kumar N\\.S as HOD ECE\\./i, ''],
            [/Please contact the college to confirm current department leadership because some older website sections appear stale\\./i, 'Confirm current department heads with the college.'],
            [/The official library page describes a /i, 'The library has a '],
            [/The website displays NAAC, ISO and IQAC information, but it does not publish a clear current NAAC grade, CGPA or validity period\\./i, "SEACET has NAAC, ISO and IQAC information, but its current NAAC grade and validity period aren't specified."],
            [/The official SEACET website does not publish a current quota-wise fee schedule or scholarship table\\./i, "Current fee and scholarship details aren't available."],
            [/SEACET states that it /i, 'SEACET '],
            [/Campus features shared by the college include /i, 'Campus features include '],
            [/Department pages mention companies including /i, 'Companies include '],
            [/Numerical placement summaries found on public directories should be verified directly with the college before use\\./i, 'Ask the college for current placement statistics.'],
            [/The hostel information describes /i, 'Hostels include '],
            [/The college lists annual approved intakes as: /i, 'Annual approved intakes: '],
            [/The listed approved intake is /i, 'Approved intake: '],
            [/SEACET lists one girls' hostel and two boys' hostels/i, "SEACET has one girls' hostel and two boys' hostels"],
            [/SEACET lists a B\\.E\\. program in/i, 'SEACET offers a B.E. program in'],
            [/S\\.E\\.A College of Engineering and Technology also lists a B\\.E\\. program in/i, 'S.E.A College of Engineering and Technology offers a B.E. program in'],
            [/Dr Usha Desai is listed as Dean R&D and SIH SPOC\\./i, 'Dr Usha Desai is Dean R&D and SIH SPOC.'],
            [/Please contact admissions at (\\+91 7353945999 or 080 25613418) for the latest tuition, university and quota-wise fee details\\./i, 'Call admissions at $1.'],
            [/Please contact the college for the latest fee structure at (\\+91 7353945999 or 080 25613418)\\./i, 'Call admissions at $1.'],
            [/\\s+(?:See|Details):\\s*https?:\\/\\/\\S+/i, '']
        ];
        answer = answer.replace(/\\s*\\(ask in deep[^)]*\\)/gi, '');
        for (var i = 0; i < replacements.length; i++) {
            answer = answer.replace(replacements[i][0], replacements[i][1]);
        }
        answer = answer.replace(/\\s+(?:official )?website:\\s*https?:\\/\\/\\S+\\.?/i, '');
        answer = answer.replace(/\\s+(?:official )?(?:department )?page:\\s*https?:\\/\\/\\S+\\.?/i, '');
        answer = answer.replace(/\\s+contact page:\\s*https?:\\/\\/\\S+\\.?/i, '');
        answer = answer.replace(/College hours aren't listed\\.\\s*College timings aren't available\\./i, "College hours aren't listed.");
        return answer.replace(/\\s+/g, ' ').trim();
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
                "Programs include:\\n\\n" +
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
            return matchedAnswers.map(cleanAnswer).join('\\n\\n');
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
"""

output_code = template.replace("__FAQS_JSON__", faqs_json)
with open('static/chat-engine.js', 'w', encoding='utf-8') as f:
    f.write(output_code)

import shutil
shutil.copy2('static/chat-engine.js', 'netlify/functions/chat-engine.js')
print('Successfully generated static/chat-engine.js and netlify/functions/chat-engine.js')
