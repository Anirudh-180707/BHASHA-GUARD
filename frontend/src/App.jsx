
import { useState } from "react";
import {
  ShieldCheck,
  LayoutDashboard,
  ScanText,
  Link as LinkIcon,
  Image as ImageIcon,
  History,
  Settings,
  Bell,
  Search,
  ShieldAlert,
  ArrowUpRight,
  Globe,
  LockKeyhole,
  Zap,
  Menu,
  X,
  ChevronDown,
  Upload,
  Activity,
  AlertTriangle,
  CheckCircle2,
} from "lucide-react";

import "./index.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [activeTab, setActiveTab] = useState("message");
  const [message, setMessage] = useState("");
  const [url, setUrl] = useState("");
  const [language, setLanguage] = useState("English");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [scanResult, setScanResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [scanHistory, setScanHistory] = useState([]);
  const [error, setError] = useState("");

  const navigation = [
    { label: "Overview", icon: LayoutDashboard, tab: "overview" },
    { label: "Message Scanner", icon: ScanText, tab: "message" },
    { label: "URL Scanner", icon: LinkIcon, tab: "url" },
    { label: "Screenshot Scanner", icon: ImageIcon, tab: "screenshot" },
    { label: "Scan History", icon: History, tab: "history" },
  ];

  const changeTab = (tab) => {
    setActiveTab(tab);
    setScanResult(null);
    setError("");
    setMobileMenu(false);
  };

  // ------------------------------------------------
  // MESSAGE AND URL SCANNING
  // ------------------------------------------------

  const handleScan = async () => {
    setError("");
    setScanResult(null);

    if (activeTab === "message" && !message.trim()) {
      setError("Please enter a message to analyse.");
      return;
    }

    if (activeTab === "url" && !url.trim()) {
      setError("Please enter a website address to analyse.");
      return;
    }

    const isUrl = activeTab === "url";

    const endpoint = isUrl
      ? `${API_URL}/api/scan/url`
      : `${API_URL}/api/scan/message`;

    const requestBody = isUrl
      ? { url: url.trim() }
      : { message: message.trim(), language };

    setLoading(true);

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(requestBody),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || `The server returned error ${response.status}.`
        );
      }

      setScanResult(result);

      setScanHistory((previous) => [
        {
          id: Date.now(),
          type: isUrl ? "URL Scan" : "Message Scan",
          input: isUrl ? url.trim() : message.trim(),
          score: result.risk_score,
          level: result.risk_level,
          date: new Date().toLocaleString(),
        },
        ...previous,
      ]);
    } catch (err) {
      console.error("Scanning failed:", err);

      setError(
        err.message ||
          "Unable to connect to Bhasha Guard API. Check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  // ------------------------------------------------
  // SCREENSHOT OCR AND SCAM SCANNING
  // ------------------------------------------------

  const handleScreenshotScan = async () => {
    setError("");
    setScanResult(null);

    if (!selectedFile) {
      setError("Please select a screenshot before scanning.");
      return;
    }

    const allowedTypes = [
      "image/png",
      "image/jpeg",
      "image/webp",
    ];

    if (!allowedTypes.includes(selectedFile.type)) {
      setError("Please upload a PNG, JPG, JPEG, or WEBP image.");
      return;
    }

    if (selectedFile.size > 5 * 1024 * 1024) {
      setError("Image size must be smaller than 5 MB.");
      return;
    }

    setLoading(true);

    try {
      const formData = new FormData();

      formData.append("file", selectedFile);

      const response = await fetch(
        `${API_URL}/api/scan/screenshot`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || `The server returned error ${response.status}.`
        );
      }

      if (!result.analysis) {
        throw new Error("The server returned an invalid analysis response.");
      }

      const analysis = {
        ...result.analysis,
        extracted_text: result.extracted_text,
        analysis_type:
          "Screenshot OCR + " + result.analysis.analysis_type,
      };

      setScanResult(analysis);

      setScanHistory((previous) => [
        {
          id: Date.now(),
          type: "Screenshot Scan",
          input: result.extracted_text,
          score: analysis.risk_score,
          level: analysis.risk_level,
          date: new Date().toLocaleString(),
        },
        ...previous,
      ]);
    } catch (err) {
      console.error("Screenshot scanning failed:", err);

      setError(
        err.message ||
          "Unable to analyse the uploaded screenshot."
      );
    } finally {
      setLoading(false);
    }
  };

  // ------------------------------------------------
  // OVERVIEW
  // ------------------------------------------------

  const renderOverview = () => (
    <>
      <section className="welcome-section">
        <div>
          <div className="eyebrow">
            <span />
            AI-POWERED DIGITAL PROTECTION
          </div>

          <h1>
            Stay one step ahead
            <br />
            of <span>digital threats.</span>
          </h1>

          <p className="welcome-description">
            Understand suspicious messages, detect potentially harmful
            websites, and protect yourself with intelligent digital safety.
          </p>
        </div>

        <div className="hero-shield">
          <div className="hero-orbit orbit-one" />
          <div className="hero-orbit orbit-two" />

          <div className="hero-shield-icon">
            <ShieldCheck size={67} />
          </div>

          <div className="orbit-dot dot-one" />
          <div className="orbit-dot dot-two" />
        </div>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-top">
            <span className="stat-icon cyan">
              <ScanText size={19} />
            </span>
            <span className="stat-label">SCANNING ENGINE</span>
          </div>

          <h3>Multi-layer</h3>
          <p>Message and URL analysis</p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span className="stat-icon purple">
              <Globe size={19} />
            </span>
            <span className="stat-label">LANGUAGE SUPPORT</span>
          </div>

          <h3>3 Languages</h3>
          <p>English · தமிழ் · हिन्दी</p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span className="stat-icon green">
              <ShieldCheck size={19} />
            </span>
            <span className="stat-label">PROTECTION MODE</span>
          </div>

          <h3>Explainable AI</h3>
          <p>Understand why something is risky</p>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span className="stat-icon orange">
              <Activity size={19} />
            </span>
            <span className="stat-label">PLATFORM STATUS</span>
          </div>

          <h3>Online</h3>
          <p>Ready for your first scan</p>
        </div>
      </section>
    </>
  );

  // ------------------------------------------------
  // SECURITY ANALYSIS RESULTS
  // ------------------------------------------------

  const renderAnalysisResult = () => {
    if (!scanResult) return null;

    const riskClass = scanResult.risk_level?.toLowerCase() || "medium";
    const findings = scanResult.findings || [];
    const recommendations = scanResult.recommendations || [];

    return (
      <div className={`analysis-result risk-${riskClass}`}>

        {scanResult.extracted_text && (
          <div
            className="finding-item"
            style={{ marginBottom: 20 }}
          >
            <div className="finding-marker">
              <ImageIcon size={17} />
            </div>

            <div className="finding-content">
              <strong>Text extracted from screenshot</strong>

              <p style={{ whiteSpace: "pre-wrap" }}>
                {scanResult.extracted_text}
              </p>
            </div>
          </div>
        )}

        <div className="result-header">
          <div>
            <span className="result-eyebrow">
              BHASHA GUARD SECURITY ANALYSIS
            </span>

            <h3>Security assessment</h3>

            <p>{scanResult.summary}</p>
          </div>

          <div className="risk-score">
            <strong>
              {scanResult.risk_score}
              <small>/100</small>
            </strong>

            <span>{scanResult.risk_level} Risk</span>
          </div>
        </div>

        <div
          className="risk-meter"
          role="progressbar"
          aria-valuenow={scanResult.risk_score}
          aria-valuemin="0"
          aria-valuemax="100"
          aria-label="Risk score"
        >
          <div
            className="risk-meter-fill"
            style={{
              width: `${Math.max(
                0,
                Math.min(100, scanResult.risk_score)
              )}%`,
            }}
          />
        </div>

        {scanResult.domain && (
          <div
            className="finding-item"
            style={{ marginBottom: 20 }}
          >
            <div className="finding-marker">
              <Globe size={17} />
            </div>

            <div className="finding-content">
              <strong>Domain examined</strong>
              <p>{scanResult.domain}</p>
              <p>Protocol: {scanResult.protocol}</p>
            </div>
          </div>
        )}

        <div className="result-subheading">
          <span>Detected warning indicators</span>
          <span>{findings.length} found</span>
        </div>

        {findings.length > 0 ? (
          <div className="findings-list">
            {findings.map((finding, index) => (
              <div
                className="finding-item"
                key={`${finding.indicator}-${index}`}
              >
                <div className="finding-marker">
                  <ShieldAlert size={17} />
                </div>

                <div className="finding-content">
                  <strong>{finding.indicator}</strong>
                  <p>{finding.explanation}</p>
                </div>

                <span className="finding-weight">
                  +{finding.weight}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="no-findings">
            No known warning indicators were detected. This does not
            guarantee that the submitted content is safe.
          </p>
        )}

        <div className="recommendations">
          <h4>
            <ShieldCheck size={17} />
            Recommended safety actions
          </h4>

          <ul>
            {recommendations.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>

        <div className="result-disclaimer">
          <strong>Important:</strong> {scanResult.disclaimer}
        </div>

        <div className="analysis-type">
          Analysis engine: {scanResult.analysis_type}
        </div>
      </div>
    );
  };

  // ------------------------------------------------
  // SCANNER INTERFACE
  // ------------------------------------------------

  const renderScanner = () => (
    <section className="scanner-section">
      <div className="section-heading">
        <div>
          <div className="section-kicker">
            INTELLIGENCE CENTER
          </div>

          <h2>What would you like to check?</h2>

          <p>Choose a scanning method to get started.</p>
        </div>

        <div className="secure-label">
          <LockKeyhole size={14} />
          Private analysis
        </div>
      </div>

      <div className="scanner-card">
        <div className="scanner-tabs">
          <button
            className={activeTab === "message" ? "selected" : ""}
            onClick={() => changeTab("message")}
          >
            <ScanText size={18} />
            Message
          </button>

          <button
            className={activeTab === "url" ? "selected" : ""}
            onClick={() => changeTab("url")}
          >
            <LinkIcon size={18} />
            Website URL
          </button>

          <button
            className={activeTab === "screenshot" ? "selected" : ""}
            onClick={() => changeTab("screenshot")}
          >
            <ImageIcon size={18} />
            Screenshot
          </button>
        </div>

        <div className="scanner-body">

          {/* MESSAGE SCANNER */}

          {activeTab === "message" && (
            <>
              <label htmlFor="message-input">
                PASTE YOUR SUSPICIOUS MESSAGE
              </label>

              <textarea
                id="message-input"
                value={message}
                onChange={(event) => setMessage(event.target.value)}
                placeholder="Paste an SMS, WhatsApp message, email, or any suspicious text here..."
                maxLength={10000}
              />

              <div className="input-footer">
                <span>
                  {message.length} / 10000 characters
                </span>

                <span>
                  <LockKeyhole size={13} />
                  Your input is sent to the Bhasha Guard API for analysis
                </span>
              </div>
            </>
          )}

          {/* URL SCANNER */}

          {activeTab === "url" && (
            <>
              <label htmlFor="url-input">
                ENTER THE WEBSITE ADDRESS
              </label>

              <div className="url-input-wrap">
                <LinkIcon size={19} />

                <input
                  id="url-input"
                  value={url}
                  onChange={(event) => setUrl(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter") handleScan();
                  }}
                  placeholder="https://example.com"
                  type="text"
                  maxLength={2048}
                  autoComplete="off"
                />
              </div>

              <div className="input-footer">
                <span>
                  {url.length} / 2048 characters
                </span>

                <span>
                  <LockKeyhole size={13} />
                  URL is analysed without visiting the website
                </span>
              </div>

              <p className="input-hint">
                Checks include HTTPS, domain structure, URL shorteners,
                suspicious keywords, IP-based hosts, and possible
                impersonation patterns. No website is opened.
              </p>
            </>
          )}

          {/* SCREENSHOT SCANNER */}

          {activeTab === "screenshot" && (
            <>
              <label>UPLOAD A MESSAGE SCREENSHOT</label>

              <label className="upload-area">
                <input
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  hidden
                  onChange={(event) => {
                    setSelectedFile(
                      event.target.files?.[0] || null
                    );
                    setScanResult(null);
                    setError("");
                  }}
                />

                <div className="upload-icon">
                  <Upload size={25} />
                </div>

                <strong>
                  {selectedFile
                    ? selectedFile.name
                    : "Drop your screenshot here"}
                </strong>

                <span>
                  {selectedFile
                    ? `${(selectedFile.size / (1024 * 1024)).toFixed(2)} MB · File selected`
                    : "or click to browse · PNG, JPG, WEBP"}
                </span>
              </label>

              {selectedFile && (
                <button
                  type="button"
                  className="input-hint"
                  onClick={() => {
                    setSelectedFile(null);
                    setScanResult(null);
                    setError("");
                  }}
                  style={{
                    border: "none",
                    background: "transparent",
                    cursor: "pointer",
                    padding: "8px 0",
                  }}
                >
                  Remove selected image
                </button>
              )}

              <p className="input-hint">
                OCR extracts text in English, Tamil, and Hindi.
                The extracted message is analysed for potential scam indicators.
                Maximum image size: 5 MB.
              </p>
            </>
          )}

          {/* SCAN CONTROLS */}

          <div className="scan-controls">

            {activeTab === "message" ? (
              <div className="language-control">
                <Globe size={16} />

                <select
                  value={language}
                  onChange={(event) => setLanguage(event.target.value)}
                  aria-label="Analysis language"
                >
                  <option>English</option>
                  <option>Tamil</option>
                  <option>Hindi</option>
                </select>

                <ChevronDown size={14} />
              </div>
            ) : activeTab === "url" ? (
              <div className="language-control">
                <LockKeyhole size={15} />
                <span style={{ fontSize: 11 }}>
                  Safe URL inspection
                </span>
              </div>
            ) : (
              <div className="language-control">
                <Globe size={16} />
                <span style={{ fontSize: 11 }}>
                  English · தமிழ் · हिन्दी OCR
                </span>
              </div>
            )}

            <button
              className="scan-button"
              onClick={
                activeTab === "screenshot"
                  ? handleScreenshotScan
                  : handleScan
              }
              disabled={loading}
            >
              {loading ? (
                <>
                  Analysing
                  <span className="spinner" />
                </>
              ) : (
                <>
                  <Zap size={17} />

                  {activeTab === "url"
                    ? "Scan website URL"
                    : activeTab === "screenshot"
                    ? "Analyse screenshot"
                    : "Analyse message"}

                  <ArrowUpRight size={17} />
                </>
              )}
            </button>
          </div>

          {/* ERROR MESSAGE */}

          {error && (
            <div
              className="result-disclaimer"
              role="alert"
              style={{ marginTop: 18 }}
            >
              <AlertTriangle
                size={15}
                style={{
                  display: "inline",
                  verticalAlign: "middle",
                  marginRight: 7,
                }}
              />

              {error}
            </div>
          )}

          {/* ANALYSIS RESULTS */}

          {renderAnalysisResult()}
        </div>
      </div>
    </section>
  );

  // ------------------------------------------------
  // SCAN HISTORY
  // ------------------------------------------------

  const renderHistory = () => (
    <section className="scanner-section">
      <div className="section-heading">
        <div>
          <div className="section-kicker">
            YOUR ACTIVITY
          </div>

          <h2>Scan History</h2>

          <p>Review the scans performed during this session.</p>
        </div>
      </div>

      {scanHistory.length === 0 ? (
        <div className="empty-history">
          <History size={30} />

          <h3>No saved scans yet</h3>

          <p>Your message, URL, and screenshot scans will appear here.</p>
        </div>
      ) : (
        <div className="scanner-card">
          {scanHistory.map((item) => (
            <div className="finding-item" key={item.id}>
              <div className="finding-marker">
                {item.level === "High" ? (
                  <ShieldAlert size={19} />
                ) : (
                  <CheckCircle2 size={19} />
                )}
              </div>

              <div className="finding-content">
                <strong>
                  {item.type} · {item.level} Risk
                </strong>

                <p>{item.input}</p>

                <p>{item.date}</p>
              </div>

              <span className="finding-weight">
                {item.score}/100
              </span>
            </div>
          ))}
        </div>
      )}
    </section>
  );

  // ------------------------------------------------
  // INFORMATION CARDS
  // ------------------------------------------------

  const renderBottomCards = () => (
    <section className="bottom-grid">
      <div className="info-card">
        <div className="info-icon">
          <ShieldAlert size={21} />
        </div>

        <div>
          <h3>Stay alert. Stay protected.</h3>

          <p>
            Never share OTPs, passwords, or banking details with
            unverified sources.
          </p>
        </div>

        <ArrowUpRight size={18} className="info-arrow" />
      </div>

      <div className="info-card">
        <div className="info-icon purple">
          <Search size={21} />
        </div>

        <div>
          <h3>Know what to look for</h3>

          <p>
            Urgency, suspicious links, and requests for sensitive
            information can be warning signs.
          </p>
        </div>

        <ArrowUpRight size={18} className="info-arrow" />
      </div>
    </section>
  );

  // ------------------------------------------------
  // MAIN APPLICATION
  // ------------------------------------------------

  return (
    <div className="app-shell">

      {/* SIDEBAR */}

      <aside
        className={`sidebar ${mobileMenu ? "sidebar-open" : ""}`}
      >
        <div className="brand">
          <div className="brand-icon">
            <ShieldCheck size={25} />
          </div>

          <div>
            <h2>
              BHASHA<span>GUARD</span>
            </h2>

            <p>DIGITAL SAFETY INTELLIGENCE</p>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileMenu(false)}
            aria-label="Close navigation"
          >
            <X size={20} />
          </button>
        </div>

        <div className="workspace-label">
          WORKSPACE
        </div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.tab}
                className={`nav-item ${
                  activeTab === item.tab ? "active" : ""
                }`}
                onClick={() => changeTab(item.tab)}
              >
                <Icon size={19} />

                <span>{item.label}</span>

                {item.tab === "message" && (
                  <span className="nav-dot" />
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="protection-card">
            <div className="protection-icon">
              <LockKeyhole size={18} />
            </div>

            <div>
              <strong>Your safety matters</strong>
              <p>Think before you click.</p>
            </div>
          </div>

          <button className="nav-item">
            <Settings size={19} />
            <span>Settings</span>
          </button>

          <div className="profile">
            <div className="avatar">BG</div>

            <div className="profile-info">
              <strong>Personal Workspace</strong>
              <span>Free account</span>
            </div>

            <ChevronDown size={16} />
          </div>
        </div>
      </aside>

      {mobileMenu && (
        <div
          className="sidebar-overlay"
          onClick={() => setMobileMenu(false)}
        />
      )}

      {/* MAIN CONTENT */}

      <main className="main-content">
        <header className="topbar">
          <button
            className="mobile-menu"
            onClick={() => setMobileMenu(true)}
            aria-label="Open navigation"
          >
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            <span>Workspace</span>

            <span className="breadcrumb-separator">
              /
            </span>

            <strong>
              {
                navigation.find(
                  (item) => item.tab === activeTab
                )?.label
              }
            </strong>
          </div>

          <div className="topbar-actions">
            <div className="system-status">
              <span className="status-dot" />
              Systems operational
            </div>

            <button
              className="icon-button"
              aria-label="Notifications"
            >
              <Bell size={19} />
            </button>

            <div className="top-avatar">BG</div>
          </div>
        </header>

        <div className="page-content">
          {activeTab !== "history" && renderOverview()}

          {activeTab === "history" ? (
            renderHistory()
          ) : (
            renderScanner()
          )}

          {renderBottomCards()}

          <footer className="footer">
            <span>
              <ShieldCheck size={15} />
              BHASHA GUARD
            </span>

            <span>
              Think before you click. Understand before you trust.
            </span>

            <span>
              Built for a safer digital India.
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
