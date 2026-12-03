import os
import re
import bleach
import markdown

from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for
)

from flask_session import Session

from tamil_validator import careguide_chat_with_validation


app = Flask(__name__)


# ==============================
# SESSION CONFIGURATION
# ==============================

app.config["SECRET_KEY"] = "careguide-ai-development-key-change-later"
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True
app.config["SESSION_FILE_DIR"] = "./flask_session"

Session(app)


# ==============================
# HTML SECURITY CONFIGURATION
# ==============================

ALLOWED_TAGS = [
    "p", "br", "strong", "em",
    "ul", "ol", "li",
    "h1", "h2", "h3", "h4",
    "blockquote", "code", "pre",
    "hr"
]

ALLOWED_ATTRIBUTES = {}


# ==============================
# EMERGENCY DETECTION
# ==============================

EMERGENCY_KEYWORDS = [
    # Chest pain
    "chest pain",
    "severe chest pain",
    "heart attack",
    "நெஞ்சுவலி",
    "மார்பு வலி",
    "கடுமையான நெஞ்சுவலி",

    # Breathing difficulty
    "difficulty breathing",
    "can't breathe",
    "cannot breathe",
    "shortness of breath",
    "breathing problem",
    "மூச்சுத்திணறல்",
    "மூச்சு விட முடியவில்லை",
    "மூச்சு விடுவதில் சிரமம்",

    # Unconsciousness
    "unconscious",
    "not responding",
    "fainted and not waking",
    "நினைவிழந்த",
    "சுயநினைவின்றி",

    # Severe bleeding
    "severe bleeding",
    "uncontrolled bleeding",
    "heavy blood loss",
    "அதிக ரத்தப்போக்கு",
    "கடுமையான இரத்தப்போக்கு",

    # Stroke warning signs
    "signs of stroke",
    "face drooping",
    "sudden weakness on one side",
    "sudden difficulty speaking",
    "திடீர் பக்கவாத அறிகுறி",

    # Seizures
    "continuous seizure",
    "repeated seizures",
    "நீண்ட நேர வலிப்பு",

    # Poisoning / overdose
    "poisoning",
    "overdose",
    "swallowed poison",
    "விஷம் குடித்த",
    "விஷம் உட்கொண்ட",

    # Immediate self-harm risk
    "about to kill myself",
    "going to hurt myself",
    "immediate self harm risk"
]


def detect_emergency(question):

    if not question:
        return False

    normalized_question = question.lower().strip()

    for keyword in EMERGENCY_KEYWORDS:

        if keyword in normalized_question:
            return True

    return False


# ==============================
# EMERGENCY ALERT INFORMATION
# ==============================

def get_emergency_alert():

    return {
        "title": "MEDICAL EMERGENCY",
        "tamil_title": "மருத்துவ அவசரநிலை",

        "message": (
            "Your symptoms may indicate a serious medical emergency. "
            "Please seek immediate medical attention."
        ),

        "tamil_message": (
            "உங்கள் அறிகுறிகள் தீவிரமான மருத்துவ அவசரநிலையைக் "
            "குறிக்கக்கூடும். உடனடியாக மருத்துவ உதவியைப் பெறுங்கள்."
        ),

        "ambulance_number": "108",
        "national_number": "112",

        "ambulance_label": "Emergency Ambulance",
        "national_label": "National Emergency",

        "instruction": (
            "Do not drive yourself. Ask someone nearby to help you. "
            "Follow emergency operator instructions."
        ),

        "tamil_instruction": (
            "நீங்களே வாகனம் ஓட்ட வேண்டாம். அருகில் இருப்பவரிடம் "
            "உதவி கேளுங்கள். அவசர உதவி மையத்தின் வழிகாட்டுதல்களைப் "
            "பின்பற்றுங்கள்."
        )
    }


# ==============================
# MARKDOWN FORMATTER
# ==============================

def format_answer(answer):

    if not answer:
        return ""

    answer = re.sub(
        r"(?m)^[ \t]*\\+\*[ \t]*",
        "- ",
        answer
    )

    answer = answer.replace(r"\*\*", "**")
    answer = answer.replace(r"\*", "*")
    answer = answer.replace(r"\_", "_")
    answer = answer.replace(r"\#", "#")

    html_answer = markdown.markdown(
        answer,
        extensions=["extra", "sane_lists"]
    )

    safe_html = bleach.clean(
        html_answer,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        strip=True
    )

    return safe_html


# ==============================
# HOME ROUTE
# ==============================

@app.route("/", methods=["GET", "POST"])
def home():

    answer = ""
    formatted_answer = ""
    user_question = ""
    emergency_alert = None

    history = session.get("history", [])

    if request.method == "POST":

        user_question = request.form.get(
            "question", ""
        ).strip()

        if user_question:

            try:

                # Check emergency symptoms BEFORE Gemini
                is_emergency = detect_emergency(user_question)

                if is_emergency:

                    # Show fixed emergency response.
                    # Do not wait for Gemini in an emergency.
                    emergency_alert = get_emergency_alert()

                    answer = (
                        "## Immediate Medical Attention Required\n\n"
                        "Your symptoms may indicate a serious medical "
                        "emergency. Please call **108** for an ambulance "
                        "or **112** for national emergency assistance "
                        "in India. Do not drive yourself.\n\n"
                        "## உடனடி மருத்துவ உதவி தேவை\n\n"
                        "உங்கள் அறிகுறிகள் தீவிரமான மருத்துவ அவசரநிலையைக் "
                        "குறிக்கக்கூடும். ஆம்புலன்ஸ் உதவிக்கு **108** "
                        "அல்லது தேசிய அவசர உதவிக்கு **112** என்ற எண்ணை "
                        "அழைக்கவும். நீங்களே வாகனம் ஓட்ட வேண்டாம்."
                    )

                else:

                    # Normal bilingual healthcare response
                    answer = careguide_chat_with_validation(
                        user_question
                    )

                print("RAW ANSWER:", repr(answer))

                formatted_answer = format_answer(answer)

                history.append({
                    "question": user_question,
                    "answer": formatted_answer
                })

                # Keep recent chat history manageable
                session["history"] = history[-20:]

            except Exception:

                app.logger.exception(
                    "CareGuide AI request failed"
                )

                answer = (
                    "Sorry, something went wrong. "
                    "Please try again later.\n\n"
                    "மன்னிக்கவும், தொழில்நுட்பப் பிழை ஏற்பட்டுள்ளது. "
                    "மீண்டும் முயற்சிக்கவும்."
                )

                formatted_answer = format_answer(answer)

        else:

            answer = "Please enter your healthcare question."
            formatted_answer = format_answer(answer)

    return render_template(
        "index.html",
        answer=answer,
        formatted_answer=formatted_answer,
        user_question=user_question,
        history=history,
        emergency_alert=emergency_alert
    )


# ==============================
# CLEAR CHAT HISTORY
# ==============================

@app.route("/clear", methods=["POST"])
def clear_chat():

    session.pop("history", None)

    return redirect(url_for("home"))


# ==============================
# RUN APPLICATION
# ==============================

if __name__ == "__main__":

    app.run(debug=True)