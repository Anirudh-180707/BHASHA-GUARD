
import os
import re
import tempfile
import ipaddress
from difflib import SequenceMatcher
from urllib.parse import urlparse, unquote

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.services.ocr_service import extract_text_from_image


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

app = FastAPI(
    title="Bhasha Guard API",
    description="Multilingual digital safety and scam detection platform",
    version="3.3.0"
)

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        FRONTEND_URL
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================================================
# REQUEST MODELS
# ==================================================

class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    language: str = "English"


class URLRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


SUPPORTED_LANGUAGES = {"English", "Tamil", "Hindi"}


# ==================================================
# MULTILINGUAL MESSAGE SCANNER
# ==================================================

SCAM_PATTERNS = [

    {
        "name": "Urgency or pressure",
        "weight": 18,
        "patterns": [
            r"\bact now\b",
            r"\bimmediately\b",
            r"\bwithin \d+ (minutes?|hours?)\b",
            r"\baccount will be blocked\b",
            r"\baccount will be suspended\b",
            r"\bexpires today\b",
            r"\burgent\b",
            r"\bwithout delay\b",
            r"அவசரம்",
            r"உடனே",
            r"இன்றே",
            r"கணக்கு.*முடக்கப்படும்",
            r"அவசர எச்சரிக்கை",
            r"உடனடியாக",
            r"நிரந்தரமாக முடக்கப்படும்",
            r"तुरंत",
            r"जल्दी",
            r"आज ही",
            r"खाता बंद",
        ],
        "explanation": (
            "The message creates urgency or pressures "
            "the recipient to act quickly."
        )
    },

    {
        "name": "OTP or credential request",
        "weight": 25,
        "patterns": [
            r"\bshare (your )?(otp|password|pin|cvv)\b",
            r"\bsend (your )?(otp|password|pin|cvv)\b",
            r"\bprovide (your )?(otp|password|pin|cvv)\b",
            r"\benter your (otp|password|pin|cvv)\b",
            r"\bverify your credentials\b",
            r"\bshare your login\b",

            r"ஓடிபி.*அனுப்பு",
            r"ஓடிபி.*பகிர்",
            r"கடவுச்சொல்.*அனுப்பு",
            r"ரகசிய எண்.*அனுப்பு",

            r"\botp\b.*(அனுப்பு|அனுப்புங்கள்|பகிர்|பகிருங்கள்|பகிரவும்|சொல்லுங்கள்|தெரிவிக்கவும்)",
            r"\b(password|pin|cvv)\b.*(அனுப்பு|அனுப்புங்கள்|பகிர்|பகிருங்கள்)",

            r"ओटीपी.*भेजें",
            r"ओटीपी.*बताएं",
            r"पासवर्ड.*भेजें",
            r"पिन.*बताएं",

            r"\botp\b.*(भेजें|बताएं|साझा करें|बताइए)",
            r"\b(password|pin|cvv)\b.*(भेजें|बताएं|साझा करें)",
        ],
        "explanation": (
            "The message asks for sensitive authentication "
            "information. Never share OTPs, passwords, PINs or CVVs."
        )
    },

    {
        "name": "Financial or payment request",
        "weight": 18,
        "patterns": [
            r"\bpay now\b",
            r"\btransfer money\b",
            r"\bsend money\b",
            r"\bpayment pending\b",
            r"\bpay the fee\b",
            r"\bclaim your money\b",
            r"\bmake a payment\b",
            r"\bupi payment\b",
            r"பணம் அனுப்பு",
            r"பணம் செலுத்து",
            r"கட்டணம் செலுத்த",
            r"பணம் மாற்ற",
            r"पैसे भेजें",
            r"भुगतान करें",
            r"राशि जमा करें",
            r"पैसे ट्रांसफर",
        ],
        "explanation": (
            "The message requests a financial transaction "
            "or payment. Verify unexpected payment requests."
        )
    },

    {
        "name": "Prize or reward bait",
        "weight": 20,
        "patterns": [
            r"\byou have won\b",
            r"\bcongratulations\b",
            r"\bfree gift\b",
            r"\blottery winner\b",
            r"\bprize money\b",
            r"\bclaim your reward\b",
            r"\byou are the lucky winner\b",
            r"பரிசு வென்ற",
            r"வெற்றி பெற்றுள்ளீர்கள்",
            r"இலவச பரிசு",
            r"லாட்டரி",
            r"इनाम जीता",
            r"लॉटरी जीती",
            r"मुफ्त उपहार",
            r"आप विजेता हैं",
        ],
        "explanation": (
            "Unexpected prizes and rewards can be used "
            "to lure people into sharing information or paying fees."
        )
    },

    {
        "name": "Suspicious link",
        "weight": 15,
        "patterns": [
            r"https?://",
            r"\bwww\.",
            r"\bclick here\b",
            r"\bopen this link\b",
            r"\bverify here\b",
            r"\bclick the link\b",
            r"இந்த இணைப்பை அழுத்த",
            r"இணைப்பை அழுத்த",
            r"இங்கே கிளிக்",
            r"இணைப்பை திறக்க",
            r"इस लिंक पर क्लिक",
            r"यहां क्लिक करें",
            r"लिंक खोलें",
            r"लिंक.*(क्लिक|खोलें|खोलिए)",
        ],
        "explanation": (
            "The message contains a link or asks the recipient "
            "to visit a website. Verify the destination independently."
        )
    },

    {
        "name": "Impersonation or threats",
        "weight": 22,
        "patterns": [
            r"\bpolice notice\b",
            r"\bcourt notice\b",
            r"\barrest warrant\b",
            r"\bgovernment officer\b",
            r"\bcustoms department\b",
            r"\baccount suspended\b",
            r"\blegal action\b",
            r"\bpay a fine\b",
            r"\bpolice will arrest\b",
            r"காவல்துறை",
            r"கைது செய்யப்படும்",
            r"சட்ட நடவடிக்கை",
            r"கணக்கு முடக்கம்",
            r"पुलिस कार्रवाई",
            r"गिरफ्तार",
            r"कानूनी कार्रवाई",
            r"खाता निलंबित",
        ],
        "explanation": (
            "The message may be using authority, threats or "
            "account-related warnings to pressure the recipient."
        )
    },
]


MESSAGE_RECOMMENDATIONS = [
    "Never share OTPs, passwords, PINs or banking details.",
    "Do not click suspicious links or download unexpected attachments.",
    "Verify the sender using an independently obtained official contact.",
    "Do not transfer money based only on an unexpected message.",
    "Report suspicious messages through the relevant official channel."
]


# ==================================================
# MESSAGE ANALYSIS
# ==================================================

def analyse_message(message: str, language: str = "English"):

    normalized = message.lower().strip()

    findings = []
    score = 0

    for item in SCAM_PATTERNS:

        matched = any(
            re.search(pattern, normalized, re.IGNORECASE)
            for pattern in item["patterns"]
        )

        if matched:

            score += item["weight"]

            findings.append({
                "indicator": item["name"],
                "weight": item["weight"],
                "explanation": item["explanation"]
            })

    score = min(score, 100)

    if score >= 60:

        risk_level = "High"

        summary = (
            "Multiple strong warning signs were detected. "
            "Do not interact with the message until independently verified."
        )

    elif score >= 25:

        risk_level = "Medium"

        summary = (
            "Some suspicious patterns were detected. "
            "Verify the sender and request independently."
        )

    else:

        risk_level = "Low"

        summary = (
            "Few known warning patterns were detected. "
            "This does not guarantee that the message is safe."
        )

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "summary": summary,
        "findings": findings,
        "recommendations": MESSAGE_RECOMMENDATIONS,
        "analysis_type": "Multilingual rule-based message analysis",
        "language": language,
        "disclaimer": (
            "This automated assessment is not proof of fraud or safety. "
            "Verify important requests independently."
        )
    }


# ==================================================
# URL SCANNER CONFIGURATION
# ==================================================

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "is.gd",
    "cutt.ly", "rebrand.ly", "shorturl.at",
    "rb.gy", "tiny.cc", "ow.ly"
}


SUSPICIOUS_TLDS = {
    "xyz", "top", "click", "work", "zip",
    "mov", "gq", "tk", "ml", "cf", "ga"
}


SUSPICIOUS_KEYWORDS = {
    "login", "verify", "verification", "secure",
    "account", "update", "password", "banking",
    "wallet", "claim", "reward", "free", "gift",
    "prize", "refund", "otp", "kyc", "suspended"
}


KNOWN_BRANDS = {
    "google",
    "amazon",
    "microsoft",
    "apple",
    "paypal",
    "netflix",
    "facebook",
    "instagram",
    "whatsapp",
    "sbi",
    "hdfc",
    "icici",
    "axisbank",
    "paytm",
    "phonepe",
    "flipkart"
}


# ==================================================
# BRAND IMPERSONATION / FUZZY MATCHING
# ==================================================

def normalize_brand_text(value: str) -> str:

    value = value.lower()

    # Common visual character substitutions
    substitutions = str.maketrans({
        "0": "o",
        "1": "l",
        "3": "e",
        "4": "a",
        "5": "s",
        "7": "t",
    })

    value = value.translate(substitutions)

    # Common combinations that visually resemble other letters
    value = value.replace("rn", "m")
    value = value.replace("vv", "w")

    return value


def detect_brand_impersonation(hostname: str):
    labels = hostname.lower().split(".")

    # Allow genuine brand domains and their subdomains.
    for brand in KNOWN_BRANDS:
        official_domain = brand + ".com"

        if (
            hostname == official_domain
            or hostname.endswith("." + official_domain)
        ):
            return None

    # Compare complete hostname labels/tokens, not arbitrary substrings.
    # This avoids false positives such as "pineapple.com" matching "apple".
    for label in labels[:-1]:
        tokens = re.split(r"[-_]", label)

        for token in tokens:
            if len(token) < 3:
                continue

            normalized_token = normalize_brand_text(token)

            for brand in KNOWN_BRANDS:
                # An exact brand token in a non-official domain can indicate
                # an attempt to impersonate that brand.
                if normalized_token == brand:
                    return {
                        "indicator": "Possible brand impersonation",
                        "weight": 25,
                        "explanation": (
                            f"The domain contains the brand name '{brand}' "
                            "but is not an obvious official brand domain."
                        )
                    }

                # Detect lookalike spellings such as paypa1, arnazon and g00gle.
                similarity = SequenceMatcher(
                    None,
                    normalized_token,
                    brand
                ).ratio()

                if similarity >= 0.80:
                    return {
                        "indicator": (
                            "Possible typosquatting / brand impersonation"
                        ),
                        "weight": 25,
                        "explanation": (
                            f"The domain component '{token}' closely "
                            f"resembles the known brand '{brand}'. "
                            "It may be attempting to imitate that brand."
                        )
                    }

    return None


# ==================================================
# URL NORMALIZATION
# ==================================================

def normalize_url(raw_url: str) -> str:

    value = raw_url.strip()

    if not value:
        raise ValueError("Please enter a website address.")

    if any(char.isspace() for char in value):
        raise ValueError("The URL must not contain spaces.")

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", value):
        value = "https://" + value

    return value


# ==================================================
# URL ANALYSIS
# ==================================================

def analyse_url(raw_url: str):

    try:

        normalized_url = normalize_url(raw_url)
        parsed = urlparse(normalized_url)

        if parsed.scheme.lower() not in {"http", "https"}:

            raise ValueError(
                "Only HTTP and HTTPS addresses are supported."
            )

        if not parsed.hostname:

            raise ValueError(
                "The URL does not contain a valid hostname."
            )

        if parsed.username is not None or parsed.password is not None:

            raise ValueError(
                "URLs containing embedded usernames or passwords are not supported."
            )

        hostname = parsed.hostname.lower().rstrip(".")

        if not hostname or (
            "." not in hostname and hostname != "localhost"
        ):

            raise ValueError(
                "Please enter a complete domain name."
            )

        try:
            port = parsed.port

        except ValueError:

            raise ValueError(
                "The URL contains an invalid port number."
            )

    except ValueError:
        raise

    except Exception:

        raise ValueError(
            "Unable to parse this URL. Please check the address."
        )

    findings = []
    score = 0

    def add_finding(name, weight, explanation):

        nonlocal score

        findings.append({
            "indicator": name,
            "weight": weight,
            "explanation": explanation
        })

        score += weight

    # 1. HTTP CHECK
    if parsed.scheme.lower() == "http":

        add_finding(
            "Unencrypted HTTP connection",
            15,
            "This address uses HTTP rather than HTTPS. "
            "Information exchanged may not be encrypted."
        )

    # 2. IP ADDRESS CHECK
    try:

        ipaddress.ip_address(hostname)

        add_finding(
            "IP address used as hostname",
            20,
            "The website uses a raw IP address instead of a conventional domain."
        )

    except ValueError:
        pass

    # 3. URL SHORTENER CHECK
    if hostname in SHORTENER_DOMAINS:

        add_finding(
            "URL shortener detected",
            18,
            "The shortened link hides its final destination."
        )

    # 4. TOP-LEVEL DOMAIN CHECK
    domain_parts = hostname.split(".")
    tld = domain_parts[-1]

    if tld in SUSPICIOUS_TLDS:

        add_finding(
            "Unusual top-level domain",
            12,
            f"The domain uses the .{tld} extension. "
            "An unusual extension alone does not prove fraud."
        )

    # 5. SUBDOMAIN CHECK
    if len(domain_parts) >= 5:

        add_finding(
            "Unusually long subdomain structure",
            12,
            "The address contains several domain levels."
        )

    # 6. BRAND IMPERSONATION / TYPOSQUATTING
    brand_finding = detect_brand_impersonation(hostname)

    if brand_finding:

        add_finding(
            brand_finding["indicator"],
            brand_finding["weight"],
            brand_finding["explanation"]
        )

    # 7. SUSPICIOUS KEYWORDS
    decoded_url = unquote(normalized_url).lower()

    matched_keywords = [
        keyword
        for keyword in SUSPICIOUS_KEYWORDS
        if re.search(
            rf"(?<![a-z0-9]){re.escape(keyword)}(?![a-z0-9])",
            decoded_url
        )
    ]

    if matched_keywords:

        add_finding(
            "Sensitive or deceptive URL keywords",
            12,
            "The address contains potentially sensitive keywords: "
            + ", ".join(matched_keywords[:5]) + "."
        )

    # 8. PORT CHECK
    if port is not None and port not in {80, 443}:

        add_finding(
            "Unusual website port",
            12,
            f"The URL uses port {port} instead of the common web ports."
        )

    # 9. @ CHARACTER CHECK
    if "@" in parsed.path or "@" in parsed.query:

        add_finding(
            "Potentially confusing URL characters",
            15,
            "The URL contains an @ character outside the hostname."
        )

    # 10. HYPHEN CHECK
    if hostname.count("-") >= 3:

        add_finding(
            "Multiple hyphens in domain",
            10,
            "The hostname contains several hyphens."
        )

    # 11. PUNYCODE CHECK
    if "xn--" in hostname:

        add_finding(
            "Internationalized or encoded domain",
            15,
            "The domain contains punycode and may require additional verification."
        )

    # 12. URL LENGTH CHECK
    if len(normalized_url) > 150:

        add_finding(
            "Unusually long URL",
            8,
            "The address is unusually long."
        )

    score = min(score, 100)

    if score >= 60:

        risk_level = "High"

        summary = (
            "Several strong URL warning indicators were detected. "
            "Avoid interacting with this address until verified."
        )

    elif score >= 25:

        risk_level = "Medium"

        summary = (
            "Some URL characteristics deserve attention. "
            "Verify the domain before proceeding."
        )

    else:

        risk_level = "Low"

        summary = (
            "Few known URL warning indicators were detected. "
            "This does not establish that the website is safe."
        )

    recommendations = [
        "Do not enter passwords, OTPs, PINs or banking information on an unverified website.",
        "Check the exact domain name instead of relying on the website's appearance.",
        "Use official apps or saved trusted addresses for important services.",
        "Do not download unexpected files or approve unexpected payment requests."
    ]

    if hostname in SHORTENER_DOMAINS:

        recommendations.insert(
            0,
            "Do not trust a shortened link until its final destination has been verified."
        )

    if brand_finding:

        recommendations.insert(
            0,
            "Visit the brand's official website by typing its verified address yourself."
        )

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "summary": summary,
        "findings": findings,
        "recommendations": recommendations,
        "analysis_type": "Rule-based URL analysis with fuzzy brand matching",
        "domain": hostname,
        "protocol": parsed.scheme.upper(),
        "disclaimer": (
            "This analysis examines URL characteristics only. "
            "The website was not opened, contacted, or verified against "
            "a live threat-intelligence database. A low score does not guarantee safety."
        )
    }


# ==================================================
# API ROUTES
# ==================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to Bhasha Guard API",
        "status": "running",
        "version": "3.3.0"
    }


@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Bhasha Guard",
        "version": "3.3.0",
        "features": [
            "English message scanning",
            "Tamil message scanning",
            "Hindi message scanning",
            "URL scanning",
            "Fuzzy brand impersonation detection",
            "Typosquatting detection",
            "Screenshot OCR scanning"
        ]
    }


@app.post("/api/scan/message")
def scan_message(request: MessageRequest):

    if request.language not in SUPPORTED_LANGUAGES:

        raise HTTPException(
            status_code=422,
            detail="Supported languages are English, Tamil and Hindi."
        )

    return analyse_message(
        request.message,
        request.language
    )


@app.post("/api/scan/url")
def scan_url(request: URLRequest):

    try:

        return analyse_url(request.url)

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )


# ==================================================
# SCREENSHOT OCR SCANNER
# ==================================================

@app.post("/api/scan/screenshot")
async def scan_screenshot(file: UploadFile = File(...)):

    allowed_types = [
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/webp"
    ]

    if file.content_type not in allowed_types:

        raise HTTPException(
            status_code=400,
            detail="Please upload a PNG, JPG, JPEG, or WEBP image."
        )

    contents = await file.read()

    if not contents:

        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(contents) > 5 * 1024 * 1024:

        raise HTTPException(
            status_code=413,
            detail="Image must be smaller than 5 MB."
        )

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".png"
        ) as temp_file:

            temp_file.write(contents)
            temp_path = temp_file.name

        ocr_result = extract_text_from_image(temp_path)

        if not ocr_result["success"]:

            raise HTTPException(
                status_code=500,
                detail=ocr_result["message"]
            )

        extracted_text = ocr_result["extracted_text"]

        if not extracted_text:

            raise HTTPException(
                status_code=422,
                detail="No readable text found in this image."
            )

        analysis = analyse_message(extracted_text)

        return {
            "success": True,
            "analysis_type": "screenshot",
            "extracted_text": extracted_text,
            "analysis": analysis
        }

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
