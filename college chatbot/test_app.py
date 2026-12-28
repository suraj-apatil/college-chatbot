import json
import os
from io import BytesIO
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

from app import app, get_answer, transcribe_audio


class CollegeAssistantTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_course_question_returns_program_information(self):
        answer = get_answer("What courses are offered?")

        self.assertIn("Computer Science and Engineering", answer)
        self.assertNotIn("Current fee amounts", answer)
        self.assertNotIn("website", answer.lower())
        self.assertNotIn("ask in deep", answer.lower())

    def test_answers_and_photo_replies_do_not_name_their_source(self):
        source_phrases = (
            "website",
            "homepage",
            "governing-council page",
            "library page",
            "department pages",
            "according to",
            "public directories",
            "shared by the college",
            "information checked",
        )
        questions = (
            "What courses are offered in deep?",
            "What is the college history?",
            "Who is the principal in deep?",
            "Tell me about the library in deep",
            "What accreditation does SEACET have in detail?",
            "Who is the placement director?",
            "Tell me about placement companies in deep",
            "Give a campus overview in deep",
        )
        for question in questions:
            answer = get_answer(question).lower()
            for phrase in source_phrases:
                self.assertNotIn(phrase, answer, question)

        faq_path = os.path.join(os.path.dirname(__file__), "..", "static", "faqs.json")
        with open(faq_path, encoding="utf-8") as faq_file:
            for faq in json.load(faq_file):
                answer = get_answer(faq["keywords"]).lower()
                for phrase in source_phrases:
                    self.assertNotIn(phrase, answer, faq["keywords"])

        response = self.client.post("/chat", json={"message": "Show campus photos"})
        self.assertEqual(response.status_code, 200)
        answer = response.get_json()["answer"].lower()
        self.assertNotIn("official", answer)
        self.assertNotIn("website", answer)
        response.close()

    def test_question_about_fees_and_timings_returns_both_answers(self):
        answer = get_answer("What are the fees and timings?")

        self.assertIn("current SEACET fee amount is not listed", answer)
        self.assertIn("course and admission route", answer)
        self.assertIn("College hours aren't listed", answer)

    def test_fee_faculty_and_approved_intake_facts_are_answered_with_scope(self):
        fee_answer = get_answer("What is the current fee structure for CSE in detail?")
        self.assertIn("does not state a current rupee amount", fee_answer)
        self.assertIn("+91 7353945999", fee_answer)

        faculty_answer = get_answer("How many total faculty members does SEACET have?")
        self.assertIn("600+", faculty_answer)
        self.assertIn("group-wide", faculty_answer)

        intake_answer = get_answer("What is the total approved intake?")
        self.assertIn("567 students per year", intake_answer)

    def test_comparison_question_does_not_claim_a_best_department(self):
        answer = get_answer("Which is the best department?")

        self.assertIn("There is no single best branch", answer)
        self.assertIn("Artificial Intelligence and Machine Learning", answer)
        self.assertEqual(answer.count("Programs include:"), 1)
        self.assertNotIn("The college website lists these programs:", answer)

    def test_unknown_college_question_is_helpful_and_includes_contact(self):
        answer = get_answer("Does the college have a swimming pool?")

        self.assertIn("I don't have that information", answer)
        self.assertIn("+91 7353945999", answer)

    def test_hostel_question_returns_official_facility_details(self):
        answer = get_answer("Does the college have a hostel?")

        self.assertIn("one girls' hostel", answer)
        self.assertIn("two boys' hostels", answer)

    def test_leadership_question_lists_principal_and_hods(self):
        answer = get_answer("Who is the principal and which HODs are listed?")

        self.assertIn("Dr Yogesh G.S", answer)
        self.assertIn("Dr Nijaguna G.S", answer)

    def test_unrelated_question_is_gently_scoped_to_the_college(self):
        answer = get_answer("What is the capital of France?")

        self.assertIn("I can help with S.E.A. College", answer)

    def test_general_question_about_the_college_gets_positive_overview(self):
        questions = (
            "How is the college?",
            "Is the college good?",
            "Tell me about the college",
            "What is college life like?",
        )
        for question in questions:
            answer = get_answer(question)
            self.assertIn("SEACET", answer)
            self.assertIn("positive learning environment", answer)
            self.assertIn("+91 7353945999", answer)

    def test_ragging_questions_get_supportive_but_verified_response(self):
        for question in (
            "Is there ragging in the college?",
            "What is the anti-ragging policy?",
            "Someone is bullying me",
        ):
            answer = get_answer(question)
            self.assertIn("respectful, safe and peaceful", answer)
            self.assertIn("don't have verified current information", answer)
            self.assertIn("anti-ragging committee", answer)
            self.assertIn("+91 7353945999", answer)
            self.assertNotIn("ragging never happens", answer.lower())

    def test_official_page_displays_assistant_and_official_website(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Official College Assistant", response.data)
        self.assertIn(
            b"Welcome to S.E.A College of Engineering and Technology ",
            response.data
        )
        self.assertIn(b"https://seacet.edu.in", response.data)
        self.assertNotIn(b"DEMO", response.data)

    def test_chat_api_returns_friendly_reply_for_unknown_question(self):
        response = self.client.post(
            "/chat",
            json={"message": "Does the college have a swimming pool?"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "I don't have that information",
            response.get_json()["answer"]
        )

    def test_map_question_returns_google_maps_location_card_data(self):
        response = self.client.post(
            "/chat",
            json={"message": "Where is the college located?"}
        )

        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertIn("Ayyappa Nagar", data["answer"])
        self.assertEqual(
            data["map"]["address"],
            "Ayyappa Nagar, Devasandra Main Road, K.R. Puram, Bengaluru - 560049"
        )
        self.assertTrue(data["map"]["url"].startswith("https://www.google.com/maps/"))

    def test_transcribe_rejects_missing_audio(self):
        response = self.client.post("/transcribe")

        self.assertEqual(response.status_code, 400)
        self.assertIn("record a voice message", response.get_json()["error"])

    def test_transcribe_rejects_unsupported_audio_format(self):
        response = self.client.post(
            "/transcribe",
            data={"audio": (BytesIO(b"audio"), "voice.mp3", "audio/mpeg")}
        )

        self.assertEqual(response.status_code, 415)

    def test_transcribe_uses_configured_google_project(self):
        with patch.dict(os.environ, {"GOOGLE_CLOUD_PROJECT": "test-project"}):
            with patch(
                "app.transcribe_audio",
                return_value="What courses are offered?"
            ) as transcribe_audio:
                response = self.client.post(
                    "/transcribe",
                    data={
                        "audio": (
                            BytesIO(b"audio"),
                            "voice.webm",
                            "audio/webm"
                        )
                    }
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["transcript"],
            "What courses are offered?"
        )
        transcribe_audio.assert_called_once_with(b"audio", "test-project")

    def test_transcribe_audio_builds_google_request_and_combines_results(self):
        response = SimpleNamespace(results=[
            SimpleNamespace(alternatives=[
                SimpleNamespace(transcript="What courses")
            ]),
            SimpleNamespace(alternatives=[
                SimpleNamespace(transcript="are offered?")
            ])
        ])
        with patch("google.cloud.speech_v2.SpeechClient") as speech_client:
            speech_client.return_value.recognize.return_value = response

            transcript = transcribe_audio(b"recording", "test-project")

        request = speech_client.return_value.recognize.call_args.kwargs["request"]
        self.assertEqual(transcript, "What courses are offered?")
        self.assertEqual(
            request.recognizer,
            "projects/test-project/locations/global/recognizers/_"
        )
        self.assertEqual(request.config.language_codes, ["en-IN"])
        self.assertEqual(request.content, b"recording")

    def test_transcribe_reports_missing_google_configuration(self):
        with patch.dict(os.environ, {"GOOGLE_CLOUD_PROJECT": ""}):
            response = self.client.post(
                "/transcribe",
                data={
                    "audio": (
                        BytesIO(b"audio"),
                        "voice.webm",
                        "audio/webm"
                    )
                }
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("not configured", response.get_json()["error"])

    def test_transcribe_returns_json_for_audio_over_upload_limit(self):
        response = self.client.post(
            "/transcribe",
            data={
                "audio": (
                    BytesIO(b"x" * (5 * 1024 * 1024 + 1)),
                    "voice.webm",
                    "audio/webm"
                )
            }
        )

        self.assertEqual(response.status_code, 413)
        self.assertIn("too large", response.get_json()["error"])

    def test_manifest_returns_pwa_json(self):
        response = self.client.get("/manifest.json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/manifest+json", response.content_type)
        data = response.get_json()
        response.close()
        self.assertEqual(data["name"], "S.E.A College Official Assistant")
        self.assertEqual(data["display"], "standalone")
        self.assertEqual(data["theme_color"], "#123b72")

    def test_service_worker_returns_javascript(self):
        response = self.client.get("/sw.js")
        self.assertEqual(response.status_code, 200)
        self.assertIn("javascript", response.content_type)
        self.assertIn(b"seacet-assistant-v7", response.data)
        self.assertIn(b"/static/college-building.jpg", response.data)
        self.assertEqual(response.headers.get("Service-Worker-Allowed"), "/")
        response.close()

    def test_official_page_includes_pwa_meta_and_mobile_drawer(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'link rel="manifest" href="/manifest.json"', response.data)
        self.assertIn(b'<link rel="preload" as="style"', response.data)
        self.assertIn(b'<script defer src="/static/chat-engine.js"></script>', response.data)
        self.assertIn(b".launch-screen {", response.data)
        self.assertIn(b'id="mobile-drawer"', response.data)
        self.assertIn(b'id="mobile-new-chat"', response.data)
        self.assertIn(b'id="feedback-modal"', response.data)
        self.assertEqual(response.data.count(b'class="feedback-menu-btn"'), 2)
        self.assertNotIn(b'feedback-floating-btn', response.data)
        self.assertIn(b'chat-engine.js', response.data)

    def test_deep_question_returns_full_in_depth_answer(self):
        short_answer = get_answer("What courses are offered?")
        deep_answer = get_answer("What courses are offered in deep?")

        self.assertIn("Computer Science and Engineering", short_answer)
        self.assertIn("research programs in CSE", deep_answer)
        self.assertTrue(len(deep_answer) > len(short_answer))

    def test_feedback_endpoint_accepts_valid_rating_and_message(self):
        email_response = MagicMock()
        email_response.__enter__.return_value.read.return_value = b'{"id":"email_test_123"}'
        with patch.dict(os.environ, {
            "FEEDBACK_EMAIL": "feedback@example.com",
            "RESEND_API_KEY": "re_test_key"
        }):
            with patch(
                "urllib.request.urlopen",
                return_value=email_response
            ) as email_dispatch:
                response = self.client.post(
                    "/feedback",
                    json={
                        "rating": 5,
                        "message": "Excellent chatbot assistant!",
                        "category": "General",
                        "name": "Test Student"
                    }
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "success")
        email_dispatch.assert_called_once()
        email_request = email_dispatch.call_args.args[0]
        self.assertEqual(email_request.full_url, "https://api.resend.com/emails")
        self.assertEqual(
            email_request.get_header("Authorization"),
            "Bearer re_test_key"
        )
        self.assertEqual(
            json.loads(email_request.data)["to"],
            ["feedback@example.com"]
        )

    def test_feedback_endpoint_reports_email_provider_failure(self):
        email_response = MagicMock()
        email_response.__enter__.return_value.read.return_value = b'{"message":"rejected"}'
        with patch.dict(os.environ, {
            "FEEDBACK_EMAIL": "feedback@example.com",
            "RESEND_API_KEY": "re_test_key"
        }):
            with patch("urllib.request.urlopen", return_value=email_response):
                response = self.client.post(
                    "/feedback",
                    json={"rating": 5, "message": "Feedback"}
                )

        self.assertEqual(response.status_code, 502)
        self.assertIn("could not be emailed", response.get_json()["error"])

    def test_feedback_endpoint_requires_resend_api_key(self):
        with patch.dict(os.environ, {
            "FEEDBACK_EMAIL": "feedback@example.com",
            "RESEND_API_KEY": ""
        }):
            response = self.client.post(
                "/feedback",
                json={"rating": 5, "message": "Feedback"}
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("not configured", response.get_json()["error"])

    def test_feedback_endpoint_requires_email_configuration(self):
        with patch.dict(os.environ, {
            "FEEDBACK_EMAIL": "",
            "RESEND_API_KEY": "re_test_key"
        }):
            response = self.client.post(
                "/feedback",
                json={"rating": 5, "message": "Feedback"}
            )

        self.assertEqual(response.status_code, 503)
        self.assertIn("not configured", response.get_json()["error"])

    def test_feedback_endpoint_rejects_invalid_rating(self):
        response = self.client.post(
            "/feedback",
            json={"rating": 10, "message": "Invalid rating"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("rating between 1 and 5", response.get_json()["error"])

    def test_feedback_endpoint_rejects_empty_message(self):
        response = self.client.post(
            "/feedback",
            json={"rating": 4, "message": "   "}
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("enter your feedback", response.get_json()["error"])


if __name__ == "__main__":
    unittest.main()
