import importlib.util
import os


APP_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "college chatbot",
    "app.py"
)
SPEC = importlib.util.spec_from_file_location("college_chatbot_app", APP_FILE)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
app = MODULE.app


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=False, port=5050)
