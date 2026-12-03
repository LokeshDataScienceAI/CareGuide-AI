# 💙 CareGuide AI – Bilingual AI Healthcare Assistant

An AI-powered healthcare chatbot built using **Python, Flask, and Google Gemini AI** that provides healthcare-related information in English and Tamil, recommends suitable medical specialists, and offers general medical safety guidance.

## 🌐 Project Overview

CareGuide AI is a bilingual healthcare assistant designed to help users understand common health concerns and identify which type of doctor they may consult.

The application uses Google Gemini AI to generate healthcare-related responses and includes a Tamil validation pipeline to improve the quality of Tamil explanations.

**The goal is to make basic healthcare information more accessible through a simple, user-friendly AI interface.**

## ✨ Key Features

- 🤖 **AI-Powered Chatbot:** Generates healthcare-related explanations using Google Gemini AI.
- 🌍 **Bilingual Responses:** Provides explanations in English and Tamil.
- 👨‍⚕️ **Doctor Recommendations:** Suggests appropriate medical specialists based on the user's symptoms.
- 📝 **Tamil Validation:** Checks and improves generated Tamil explanations.
- 🚨 **Emergency Guidance:** Displays emergency guidance for recognized emergency-related keywords.
- 💬 **Chat History:** Maintains recent conversations using Flask sessions.
- 🔒 **API Key Security:** Stores sensitive API credentials using environment variables.
- 🎨 **Responsive User Interface:** Clean, modern interface built using HTML and CSS.
- ☁️ **Cloud Deployment:** Deployed using Render.

## 🏗️ Project Architecture

```text
CareGuide_AI/
│
├── app.py
├── gemini_chatbot.py
├── tamil_validator.py
├── prompt.py
