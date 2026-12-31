#  TEMPTRACE AI
### The Missing-Sensor Cold Chain Investigator

**When the data disappears, intelligence investigates.**

TEMPTRACE AI is an intelligent cold-chain monitoring and investigation system designed to identify missing temperature records, detect potential temperature-related risks, and generate AI-assisted investigation reports.

It helps monitor temperature-sensitive products such as vaccines, medicines, and food during transportation.

---

##  1. Problem Statement

Temperature-sensitive products require continuous temperature monitoring during transportation and storage.

However, real-world transportation systems may experience:

- IoT sensor failures.
- Power interruptions.
- Internet connectivity problems.
- Missing temperature readings.
- Incomplete shipment records.
- Unexpected monitoring gaps.

When temperature data disappears, logistics teams may not know whether the shipment remained within safe conditions.

Traditional monitoring systems mainly depend on continuous sensor readings. They may not provide sufficient investigation support when records are missing.

### Our Solution

TEMPTRACE AI identifies missing temperature records, analyzes available readings, evaluates potential cold-chain risks, and generates an understandable investigation report.

Instead of treating missing data as proof of safety or product damage, the system highlights uncertainty and recommends further verification.

---

## 🎯 2. Project Objectives

1. Detect missing temperature-monitoring intervals.
2. Identify recorded temperatures outside configured limits.
3. Analyze shipment temperature data.
4. Classify potential monitoring risks.
5. Generate AI-assisted investigation reports.
6. Provide a simple dashboard for understanding shipment conditions.
7. Help human operators make better-informed decisions.

---

## ⚙️ 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web dashboard |
| Pandas | Temperature data processing |
| NumPy | Numerical operations |
| Plotly | Interactive temperature visualization |
| OpenAI-compatible Python SDK | Communication with the AI API |
| Nebius Token Factory | AI-powered report generation |
| CSV | Shipment temperature data storage |

---

## 📁 4. Project Structure

```text
TEMPTRACE-AI/
│
├── app.py
│
├── requirements.txt
│
├── README.md
│
├── .env.example
│
├── .gitignore
│
└── data/
    └── sample_shipment.csv
```

### File Explanation

**1. app.py**

This is the main application file.

It contains the Streamlit dashboard and the core project functionality:

- Uploading shipment CSV files.
- Loading sample shipment data.
- Processing temperature readings.
- Detecting missing monitoring intervals.
- Identifying temperatures outside configured limits.
- Performing rule-based risk assessment.
- Displaying temperature graphs.
- Generating AI-assisted investigation reports.
- Downloading investigation reports.

**2. requirements.txt**

Contains the Python libraries required to run the project.

**3. README.md**

Contains the project documentation, installation instructions, architecture, and working explanation.

**4. .env.example**

Provides an example configuration for the Nebius API.

It contains:

```env
NEBIUS_API_KEY=
NEBIUS_BASE_URL=https://api.tokenfactory.nebius.com/v1/
NEBIUS_MODEL=meta-llama/Meta-Llama-3.1-70B-Instruct
```

The actual API key must be added to a local `.env` file. Never upload the real API key to GitHub.

**5. .gitignore**

Prevents unnecessary files, virtual environments, and secret configuration files from being uploaded to GitHub.

**6. data/sample_shipment.csv**

Contains sample shipment temperature records used to demonstrate the application.

---

## 🧠 5. System Architecture

The application follows this workflow:

```text
        USER
          |
          v
  Upload Shipment CSV
          |
          v
   DATA PREPROCESSING
          |
          v
  TEMPERATURE ANALYSIS
          |
          v
  MISSING DATA DETECTION
          |
          v
   RISK ASSESSMENT
          |
          v
  AI REPORT GENERATION
          |
          v
   STREAMLIT DASHBOARD
          |
          v
  DOWNLOAD INVESTIGATION
          REPORT
```

### Architecture Explanation

**Step 1: Data Input**

The user uploads a CSV file containing shipment timestamps and temperature readings.

The application also provides sample shipment data for demonstration.

**Step 2: Data Preprocessing**

The uploaded data is processed using Pandas.

The application prepares the timestamp and temperature columns for analysis.

**Step 3: Temperature Analysis**

The application examines available temperature readings and compares them with the configured temperature limits.

**Step 4: Missing Data Detection**

The application calculates the typical interval between consecutive readings and identifies unusually large gaps.

**Step 5: Risk Assessment**

The application evaluates the observed temperature violations and missing monitoring intervals.

**Step 6: AI Report Generation**

The summarized investigation results are sent to the configured Nebius AI model to generate an understandable report.

**Step 7: Dashboard and Report**

The results are displayed using Streamlit and Plotly. The user can download the generated report.

---

## 🔍 6. How the Model Works

TEMPTRACE AI uses two main analysis components:

1. Rule-based temperature and missing-data analysis.
2. AI-assisted investigation report generation.

### A. Missing Temperature Data Detection

The application first calculates the time difference between consecutive temperature readings.

For example:

| Timestamp | Temperature |
|---|---:|
| 10:00 AM | 4°C |
| 10:15 AM | 4.2°C |
| 10:30 AM | 4.1°C |
| 12:00 PM | 5°C |
| 12:15 PM | 4.8°C |

Normally, readings arrive every 15 minutes.

However, there is a large gap between 10:30 AM and 12:00 PM.

The application identifies this as a missing monitoring interval.

**Detection Logic:**

1. Read the shipment timestamps.
2. Calculate the difference between consecutive timestamps.
3. Calculate the median reading interval.
4. Compare each time difference against the configured gap threshold.
5. Mark unusually large intervals as monitoring gaps.

Simplified logic:

```python
time_difference = current_time - previous_time

if time_difference > gap_threshold:
    missing_gap_detected = True
```

The median interval helps estimate the normal frequency of readings.

A detected gap does not prove that the shipment experienced unsafe temperatures. It means that monitoring information is unavailable for that period.

### B. Temperature Limit Analysis

The user configures the acceptable temperature range.

For example:

```text
Minimum Temperature: 2°C
Maximum Temperature: 8°C
```

The application checks each available reading.

```python
if temperature < minimum_limit:
    status = "Below Temperature Limit"

elif temperature > maximum_limit:
    status = "Above Temperature Limit"

else:
    status = "Within Temperature Limit"
```

This identifies recorded temperature violations.

### C. Risk Assessment

The application combines the available findings:

- Number of missing monitoring gaps.
- Duration of missing intervals.
- Number of observed temperature violations.
- Configured temperature limits.

It uses these findings to provide a rule-based risk assessment.

The result is an initial screening assessment, not a scientifically validated prediction of product quality.

### D. AI-Assisted Report Generation

After the analysis, the application prepares a summary containing the detected findings.

This summary is sent to the configured Nebius Token Factory model through an OpenAI-compatible API.

The AI model converts the technical findings into a readable investigation report.

The report can explain:

- Shipment monitoring status.
- Detected missing intervals.
- Recorded temperature violations.
- Potential concerns.
- Recommended verification steps.

**Important:** The current prototype does not use a trained machine-learning model to reconstruct actual missing temperatures. The AI component generates an investigation report from the analysis results. Missing temperature values remain unknown.

---

## 🛠️ 7. How to Build and Run the Project

### Prerequisites

Install the following:

- Python 3.10 or later.
- Visual Studio Code or another Python editor.
- Git (optional).
- A Nebius Token Factory API key for AI report generation.

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/TEMPTRACE-AI.git
```

Move into the project directory:

```bash
cd TEMPTRACE-AI
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the API

Create a `.env` file in the project root.

Copy the configuration from `.env.example` and add your API key and the model name available in your Nebius account.

```env
NEBIUS_API_KEY=your_actual_api_key
NEBIUS_BASE_URL=https://api.tokenfactory.nebius.com/v1/
NEBIUS_MODEL=your_available_model_name
```

Keep this file private. Do not upload it to GitHub.

### Step 5: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

If it does not open automatically, use the local address displayed in your terminal.

---

## 📊 8. How to Use TEMPTRACE AI

1. Open the TEMPTRACE AI application.
2. Upload a shipment CSV file or select the sample dataset.
3. Configure the minimum and maximum temperature limits.
4. Start the analysis.
5. Review the temperature readings.
6. Check the detected monitoring gaps.
7. Examine the temperature visualization.
8. Review the risk assessment.
9. Generate the AI-assisted investigation report.
10. Download the report for further review.

---

## 📈 9. Expected Output

The application provides:

- Shipment temperature analysis.
- Missing monitoring interval identification.
- Recorded temperature violation detection.
- Interactive temperature graph.
- Rule-based risk assessment.
- AI-assisted investigation report.
- Downloadable report.

### Example Scenario

A shipment normally sends temperature readings every 15 minutes.

Due to a possible sensor or connectivity issue, readings are unavailable for 90 minutes.

TEMPTRACE AI identifies the unusual monitoring gap, displays it in the temperature graph, and includes the missing interval in its investigation summary.

The system does not assume that the shipment was safe or damaged during the missing period.

It recommends further verification using available shipment records and human review.

---

## 🚀 10. Future Enhancements

The following features are planned for future versions:

- Integration with real-time IoT temperature sensors.
- Image and document evidence analysis.
- Shipment location and weather information integration.
- More advanced anomaly detection.
- Predictive temperature-risk modelling.
- Sensor failure identification.
- Automated notifications to logistics teams.
- Database integration for shipment history.
- Multimodal AI investigation using photographs, maintenance records, and other supporting evidence.

---

## 🌍 11. Real-World Applications

TEMPTRACE AI can support several industries:

**Healthcare and Pharmaceuticals**
- Vaccine transportation.
- Medicine storage.
- Pharmaceutical distribution.

**Food and Agriculture**
- Frozen food transportation.
- Dairy product distribution.
- Perishable food supply chains.

**Logistics**
- Cold storage monitoring.
- Temperature-controlled transportation.
- Shipment quality investigation.

---

## ⚠️ 12. Limitations and Safety

TEMPTRACE AI is currently a prototype for cold-chain monitoring and investigation.

- Missing readings do not establish actual temperature exposure.
- Recorded temperatures cannot reveal the exact conditions during an unmonitored interval.
- AI-generated reports should be reviewed by a qualified human.
- The prototype does not certify that a medicine, vaccine, or food product is safe for use.
- Real-world deployment requires validation, reliable sensor data, and integration with appropriate quality-control procedures.

---

## 13. Innovation

TEMPTRACE AI focuses on an overlooked problem in cold-chain monitoring: what happens when temperature data disappears?

Instead of simply displaying available readings, it investigates the monitoring gaps, evaluates the available evidence, and explains what is known and what remains uncertain.

**TEMPTRACE AI – When the data disappears, intelligence investigates.**

---

##  14. Project Information

**Project Name:** TEMPTRACE AI

**Category:** Artificial Intelligence / Healthcare Technology / Supply Chain

**Core Technologies:** Python, Streamlit, Pandas, Plotly, Nebius Token Factory

**Project Type:** AI-powered cold-chain monitoring and investigation prototype
