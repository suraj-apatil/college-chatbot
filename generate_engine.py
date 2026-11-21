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

    var UNKNOWN_COLLEGE_ANSWER =
        "No information available. For confirmed details, please contact the college at +91 7353945999 or " +
        "080 25613418, or visit https://seacet.edu.in.";

    var OUT_OF_SCOPE_ANSWER =
        "No information available. I am the official S.E.A. College assistant and can only assist with " +
        "SEACET courses, admissions, campus facilities, and contact details.";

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

    var FAQS = __FAQS_JSON__;

    function isDeepRequest(text) {
        return DEEP_QUERY_PATTERN.test(text || '');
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

    function getAnswer(question) {
        var isDeep = isDeepRequest(question);
        var words = normalizeWords(question);
        if (words.size === 0) {
            if (COLLEGE_REFERENCE_PATTERN.test(question)) {
                words = new Set(['overview']);
            } else {
                return OUT_OF_SCOPE_ANSWER;
            }
        }

        if (hasIntersection(words, COMPARISON_TERMS) && hasIntersection(words, COURSE_TERMS)) {
            var courses = getAnswer(isDeep ? 'courses in deep' : 'courses');
            var coursePrefix = 'The college website lists these programs: ';
            if (courses.startsWith(coursePrefix)) {
                courses = courses.slice(coursePrefix.length);
            }
            var prefix2 = 'The college website lists these programs: ';
            if (courses.indexOf('(Ask in deep') !== -1) {
                courses = courses.split('(Ask in deep')[0].trim();
            }
            return (
                "There isn't one best branch for everyone; the right choice depends " +
                "on your interests and goals. Here are the programs listed by the " +
                "college:\\n\\n" +
                courses
            );
        }

        var scoredAnswers = [];
        for (var i = 0; i < FAQS.length; i++) {
            var item = FAQS[i];
            var keywordList = normalizeWords(item.keywords);
            var score = countIntersection(keywordList, words);
            if (score > 0) {
                var chosen = isDeep ? item.answer : (item.short_answer || item.answer);
                scoredAnswers.push({ score: score, answer: chosen });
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
            for (var k = 0; k < scoredAnswers.length; k++) {
                if (scoredAnswers[k].score === bestScore && matchedAnswers.indexOf(scoredAnswers[k].answer) === -1) {
                    matchedAnswers.push(scoredAnswers[k].answer);
                }
            }
            return matchedAnswers.join('\\n\\n');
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
                answer: 'Here are images from the official SEACET website. Select a photo to open the original.',
                images: getCollegeImages(question)
            };
        }
        var answer = getAnswer(question);
        return {
            answer: answer,
            images: []
        };
    }

    return {
        STOP_WORDS: STOP_WORDS,
        FAQS: FAQS,
        COLLEGE_IMAGES: COLLEGE_IMAGES,
        normalizeWords: normalizeWords,
        isImageRequest: isImageRequest,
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
