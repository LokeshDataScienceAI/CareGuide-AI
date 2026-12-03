import re
import unicodedata

from gemini_chatbot import client, MODEL_NAME


# ==========================================
# 1. CHECK TAMIL UNICODE SCRIPT
# ==========================================

def check_tamil_script(text):

    if not text or not text.strip():
        return False

    foreign_chars = []

    for char in text:

        code = ord(char)

        # Allow Tamil Unicode
        if 0x0B80 <= code <= 0x0BFF:
            continue

        # Allow ASCII characters
        if char.isascii():
            continue

        # Allow Unicode whitespace
        if char.isspace():
            continue

        # Allow punctuation and symbols
        if unicodedata.category(char)[0] in ("P", "S"):
            continue

        # Allow invisible formatting characters
        # commonly used in Unicode text
        if unicodedata.category(char) == "Cf":
            continue

        foreign_chars.append(
            f"{char} - {unicodedata.name(char, 'UNKNOWN')}"
        )

    if foreign_chars:

        print("\nForeign or unexpected characters detected:")

        for item in sorted(set(foreign_chars)):
            print(item)

        return False

    print("Tamil script validation PASSED.")
    return True


# ==========================================
# 2. EXTRACT ENGLISH EXPLANATION
# ==========================================

def extract_english_explanation(response):

    pattern = (
        r"ENGLISH EXPLANATION\s*:\s*(.*?)"
        r"(?=\s*DOCTOR RECOMMENDATION\s*:|"
        r"\s*TAMIL விளக்கம்\s*:|$)"
    )

    match = re.search(
        pattern,
        response,
        flags=re.DOTALL | re.IGNORECASE
    )

    return match.group(1).strip() if match else None


# ==========================================
# 3. EXTRACT DOCTOR RECOMMENDATION
# ==========================================

def extract_doctor_recommendation(response):

    pattern = (
        r"DOCTOR RECOMMENDATION\s*:\s*(.*?)"
        r"(?=\s*TAMIL விளக்கம்\s*:|$)"
    )

    match = re.search(
        pattern,
        response,
        flags=re.DOTALL | re.IGNORECASE
    )

    return match.group(1).strip() if match else None


# ==========================================
# 4. EXTRACT TAMIL EXPLANATION
# ==========================================

def extract_tamil_explanation(response):

    pattern = (
        r"TAMIL விளக்கம்\s*:\s*(.*?)"
        r"(?=\s*MEDICAL SAFETY NOTE\s*:|$)"
    )

    match = re.search(
        pattern,
        response,
        flags=re.DOTALL | re.IGNORECASE
    )

    return match.group(1).strip() if match else None


# ==========================================
# 5. EXTRACT MEDICAL SAFETY NOTE
# ==========================================

def extract_medical_safety_note(response):

    pattern = (
        r"MEDICAL SAFETY NOTE\s*:\s*(.*?)$"
    )

    match = re.search(
        pattern,
        response,
        flags=re.DOTALL | re.IGNORECASE
    )

    return match.group(1).strip() if match else None


# ==========================================
# 6. GENERATE MISSING TAMIL EXPLANATION
# ==========================================

def generate_tamil_explanation(
    english_text,
    doctor_recommendation
):

    if not english_text:
        return None

    # Combine English explanation and doctor recommendation
    content_to_translate = english_text

    if doctor_recommendation:

        content_to_translate += (
            "\n\nDOCTOR RECOMMENDATION:\n\n"
            + doctor_recommendation
        )

    tamil_prompt = f"""
You are an expert Tamil healthcare translator.

Translate the following healthcare content into
clear, natural and grammatically correct Tamil.

IMPORTANT INSTRUCTIONS:

1. Translate the complete healthcare explanation.
2. Translate the doctor recommendation too.
3. Preserve all medical facts and meaning.
4. Use Tamil Unicode script for Tamil sentences.
5. Preserve necessary medical abbreviations
   such as DKA, HHS and ICU.
6. Keep medical terminology accurate.
7. Do not add new medical advice.
8. Preserve numbered lists and paragraphs.
9. Do not omit important warnings.
10. Use the Tamil heading மருத்துவர் பரிந்துரை
    for the doctor recommendation section.
11. Return only the Tamil translation.
12. Do not include an introduction.

ENGLISH HEALTHCARE CONTENT:

{content_to_translate}
"""

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=tamil_prompt,
            config={
                "temperature": 0.0,
                "max_output_tokens": 2500
            }
        )

        if not response or not response.text:

            print("Tamil generation returned empty response.")

            return None

        tamil_text = response.text.strip()

        print("\nGENERATED TAMIL TEXT:")
        print(repr(tamil_text))

        if check_tamil_script(tamil_text):

            print("Tamil recovery generation PASSED.")

            return tamil_text

        print("Generated Tamil failed script validation.")

        return None

    except Exception as e:

        print("Tamil generation error:", repr(e))

        return None


# ==========================================
# 7. CORRECT TAMIL TEXT
# ==========================================

def correct_tamil_text_v2(tamil_text):

    correction_prompt = f"""
You are an expert Tamil language proofreader
specializing in healthcare content.

Correct the following Tamil text.

INSTRUCTIONS:

1. Use natural and grammatically correct Tamil.
2. Preserve the original medical meaning.
3. Do not add new medical advice.
4. Do not remove important information.
5. Preserve paragraph structure and numbering.
6. Use Tamil Unicode script.
7. Preserve necessary medical abbreviations.
8. Return only the corrected Tamil text.
9. Do not add an introduction or explanation.

TEXT:

{tamil_text}
"""

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=correction_prompt,
            config={
                "temperature": 0.0,
                "max_output_tokens": 2500
            }
        )

        if not response or not response.text:

            print("Tamil correction returned empty response.")

            return None

        corrected_text = response.text.strip()

        print("\nCORRECTED TAMIL TEXT:")
        print(repr(corrected_text))

        if check_tamil_script(corrected_text):

            print("Tamil correction PASSED.")

            return corrected_text

        print("Tamil correction failed validation.")

        return None

    except Exception as e:

        print("Tamil correction error:", repr(e))

        return None


# ==========================================
# 8. BUILD FINAL BILINGUAL RESPONSE
# ==========================================

def build_final_response(
    english_text,
    doctor_recommendation,
    tamil_text,
    safety_note
):

    if not english_text:

        english_text = (
            "Sorry, the healthcare explanation "
            "could not be generated."
        )

    if not doctor_recommendation:

        doctor_recommendation = (
            "Consult a qualified General Physician "
            "for an appropriate medical evaluation."
        )

    if not tamil_text:

        tamil_text = (
            "தமிழ் விளக்கத்தை தற்போது உருவாக்க முடியவில்லை. "
            "தயவுசெய்து மீண்டும் முயற்சிக்கவும்."
        )

    if not safety_note:

        safety_note = (
            "For medical concerns, consult a qualified "
            "healthcare professional."
        )

    return (
        "ENGLISH EXPLANATION:\n\n"
        + english_text

        + "\n\nDOCTOR RECOMMENDATION:\n\n"
        + doctor_recommendation

        + "\n\nTAMIL விளக்கம்:\n\n"
        + tamil_text

        + "\n\nMEDICAL SAFETY NOTE:\n\n"
        + safety_note
    )


# ==========================================
# 9. COMPLETE VALIDATION PIPELINE
# ==========================================

def careguide_chat_with_validation(user_question):

    from gemini_chatbot import careguide_chat

    try:

        # Generate original Gemini response
        original_response = careguide_chat(user_question)

        if not original_response:

            return (
                "Sorry, the chatbot could not generate "
                "a response. Please try again."
            )

        print("\nOriginal Gemini response received.")

        # --------------------------------------
        # Extract all four sections
        # --------------------------------------

        english_text = extract_english_explanation(
            original_response
        )

        doctor_recommendation = extract_doctor_recommendation(
            original_response
        )

        tamil_text = extract_tamil_explanation(
            original_response
        )

        safety_note = extract_medical_safety_note(
            original_response
        )

        # --------------------------------------
        # English fallback
        # --------------------------------------

        if not english_text:

            print("English heading missing.")

            english_text = original_response

        # --------------------------------------
        # Doctor recommendation fallback
        # --------------------------------------

        if not doctor_recommendation:

            print("Doctor recommendation section missing.")

            doctor_recommendation = (
                "Consult a qualified General Physician "
                "for an appropriate medical evaluation."
            )

        # --------------------------------------
        # Generate missing Tamil explanation
        # --------------------------------------

        if not tamil_text:

            print(
                "\nTamil explanation missing. "
                "Starting Tamil recovery..."
            )

            tamil_text = generate_tamil_explanation(
                english_text,
                doctor_recommendation
            )

        # --------------------------------------
        # Validate Tamil
        # --------------------------------------

        if tamil_text:

            if not check_tamil_script(tamil_text):

                print("\nCorrecting Tamil explanation...")

                tamil_text = correct_tamil_text_v2(
                    tamil_text
                )

        # --------------------------------------
        # Final Tamil validation
        # --------------------------------------

        if tamil_text:

            if not check_tamil_script(tamil_text):

                print("\nFinal Tamil validation failed.")

                tamil_text = None

        # --------------------------------------
        # Build final response
        # --------------------------------------

        final_response = build_final_response(
            english_text,
            doctor_recommendation,
            tamil_text,
            safety_note
        )

        print("\nCareGuide AI validation completed.")

        return final_response

    except Exception as e:

        print(
            "\nCareGuide AI validation pipeline error:",
            repr(e)
        )

        return (
            "Sorry, something went wrong while "
            "generating your healthcare response. "
            "Please try again."
        )