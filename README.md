# BHASHA GUARD
### AI-Powered Multilingual Scam Detection & Digital Safety Platform

**BHASHA GUARD** is a multilingual digital safety platform designed to help users identify potentially fraudulent messages, suspicious URLs, and scam-related content in screenshots.

Built for **Rack It Up 2026 — AI for Everyday India**, the platform aims to make digital safety more accessible by supporting English, Tamil, and Hindi.

## 🌐 Live Demo

- **Application:** https://bhasha-guard-app-six.vercel.app/
- **Backend API:** https://bhasha-guard-api.onrender.com/
- **GitHub Repository:** https://github.com/Anirudh-180707/BHASHA-GUARD

## 🎯 Problem Statement

Online scams increasingly target users through SMS, WhatsApp messages, suspicious websites, and fraudulent offers. Many users struggle to recognize warning signs, particularly when scam messages are written in regional languages.

BHASHA GUARD addresses this problem by providing a simple platform that analyzes suspicious content, identifies potential scam indicators, and explains the associated risks.

## ✨ Features

### 1. Multilingual Message Scanner
- Analyzes suspicious text messages.
- Supports English, Tamil, and Hindi.
- Identifies suspicious language patterns and scam indicators.
- Generates a risk score from 0 to 100.
- Displays detected findings and safety recommendations.

### 2. Suspicious URL Scanner
- Analyzes submitted URLs without opening or visiting them.
- Checks for suspicious URL characteristics.
- Identifies potential brand impersonation and suspicious domains.
- Highlights potentially unsafe URL patterns.
- Generates a risk assessment.

### 3. Screenshot Scanner
- Accepts image uploads in PNG, JPG, JPEG, and WEBP formats.
- Extracts text using Optical Character Recognition (OCR).
- Supports English, Tamil, and Hindi OCR.
- Analyzes extracted text for potential scam indicators.
- Displays extracted text, risk score, findings, and recommendations.

### 4. Risk Assessment
The application classifies detected risk into three levels:

| Risk Score | Classification |
|---|---|
| 0–24 | Low |
| 25–59 | Medium |
| 60–100 | High |

### 5. Scan History
- Displays previous scans during the current application session.
- Helps users review their recent analysis results.

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| UI and Icons | CSS, Lucide React |
| Backend | Python, FastAPI |
| OCR | Tesseract OCR, Pytesseract |
| Image Processing | Pillow |
| API Communication | REST API, HTTP |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |
| Version Control | Git, GitHub |

## 🏗️ System Architecture

```text
              USER
                |
                v
       React Frontend (Vercel)
                |
       ---------------------
       |         |         |
       v         v         v
     Message    URL    Screenshot
     Scanner  Scanner    Scanner
       |         |         |
       ---------------------
                |
                v
          FastAPI Backend
                |
       ---------------------
       |         |         |
       v         v         v
    Message     URL       OCR
    Analysis  Analysis  Processing
       |         |         |
       ---------------------
                |
                v
       Risk Assessment Engine
                |
                v
      Findings and Recommendations
                |
                v
         Results to Frontend
```

## 📂 Project Structure

```text
BHASHA-GUARD/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   └── services/
│   │       └── ocr_service.py
│   │
│   ├── tessdata/
│   │   ├── eng.traineddata
│   │   ├── tam.traineddata
│   │   └── hin.traineddata
│   │
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .dockerignore
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── ...
│   │
│   ├── public/
│   ├── index.html
│   ├── package.json
│   └── vercel.json
│
├── .gitignore
└── README.md
```

## ⚙️ Local Installation and Setup

### Prerequisites

Install the following:

- Python 3.12 or later
- Node.js and npm
- Git
- Tesseract OCR

For screenshot scanning, install Tesseract OCR and ensure the English, Tamil, and Hindi trained-data files are available.

### 1. Clone the Repository

```bash
git clone https://github.com/Anirudh-180707/BHASHA-GUARD.git
cd BHASHA-GUARD
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the backend server:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Backend runs at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend runs at:

`http://localhost:5173`

**Note:** The frontend uses the deployed backend URL by default when no local API URL is configured. To connect it to your local backend, create a `.env` file inside `frontend`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Restart the Vite development server after changing environment variables.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/api/health` | Checks backend health |
| POST | `/api/scan/message` | Analyzes a text message |
| POST | `/api/scan/url` | Analyzes a URL |
| POST | `/api/scan/screenshot` | Uploads and analyzes a screenshot |

### Message Scanner

**Endpoint:** `POST /api/scan/message`

Example request:

```json
{
  "message": "Your bank account will be blocked. Share your OTP immediately.",
  "language": "English"
}
```

### URL Scanner

**Endpoint:** `POST /api/scan/url`

Example request:

```json
{
  "url": "http://example.com"
}
```

### Screenshot Scanner

**Endpoint:** `POST /api/scan/screenshot`

Accepts an image as multipart form data.

Supported formats: PNG, JPG, JPEG, WEBP.

## 🔍 Scam Detection Approach

The current backend uses a rule-based analysis approach to identify suspicious indicators.

It checks for patterns associated with:

- Urgent threats and account suspension.
- OTP and credential requests.
- Suspicious financial transactions.
- Fake prizes and rewards.
- Suspicious links.
- Impersonation and threatening language.
- Suspicious URL structures and potential brand impersonation.

The detected indicators contribute to an overall risk score. The result includes the risk classification, findings, and recommended safety actions.

Screenshot analysis uses Tesseract OCR to extract text before passing it to the analysis engine.

## 🔐 Safety and Privacy Considerations

- Submitted URLs are analyzed as text and are not opened by the URL scanner.
- Uploaded screenshots are processed for text extraction and analysis.
- Users should avoid sharing passwords, OTPs, banking credentials, or other sensitive information.
- Risk scores are indicators, not guarantees of whether content is fraudulent.
- A low-risk result does not guarantee that a message or URL is safe.

## ⚠️ Current Limitations

- Detection currently relies on predefined patterns and heuristic rules rather than a trained machine learning model.
- OCR accuracy may vary depending on image quality, font, language, and text layout.
- Some scam messages may not be detected if they use unfamiliar wording or sophisticated techniques.
- Screenshot analysis may take longer on the free backend hosting instance.
- Scan history is maintained in the current frontend session and is not permanently stored.

## 🚀 Future Enhancements

- Integrate machine learning models for improved scam classification.
- Expand support for additional Indian languages.
- Improve OCR accuracy and processing speed.
- Integrate verified threat-intelligence sources.
- Add persistent scan history and user accounts.
- Introduce browser and messaging-platform integrations.
- Improve detection of sophisticated phishing and impersonation attempts.

## 🏆 Hackathon Project

**Event:** Rack It Up 2026  
**Theme:** AI for Everyday India  
**Project:** BHASHA GUARD  
**Category:** AI, Cybersecurity, Digital Safety, Multilingual Technology

## 👨‍💻 Contributors

Developed as a hackathon project for Rack It Up 2026.

---

**BHASHA GUARD — Making Digital Safety Accessible in Every Language.**
