# Implementation Plan - Final Round Enhancements

## Goal
To implement "Extraordinary" features for the final round of the hackathon, focusing on:
1.  **MediVoice Live**: A hands-free, conversational AI mode with a futuristic audio visualizer.
2.  **Smart Official Reports**: One-click professional PDF report generation.
3.  **Local Doctor Mode**: Multilingual support (Hindi/Tamil) to explain medical terms in local languages.
4.  **Confidence Meter**: A visual trust score for AI responses.

## User Review Required
> [!IMPORTANT]
> **Browser Compatibility**: The "Live Voice Mode" relies on the Web Speech API (Chrome/Edge/Safari). It may not work on Firefox by default.

## Proposed Changes

### Feature 1: MediVoice Live (Hands-Free Mode)

#### [MODIFY] [index.html](file:///c:/hackoProject/templates/index.html)
- Add a "Live Call" button to the header or floating action button.
- Create a **Modal/Overlay** for the active call interface.
    - **Visuals**: A central pulsing circle or waveform visualizer (CSS/Canvas).
    - **Transcript**: Real-time subtitles of what the user is saying and what the AI is replying.
    - **Controls**: "End Call" button.
- **JavaScript Logic**:
    - Manage `SpeechRecognition` in `continuous` mode.
    - When AI replies, automatically trigger `SpeechSynthesis`.
    - Handle "Turn-taking": Pause recognition while AI is speaking (to prevent AI hearing itself).

### Feature 2: Smart Official Reports (PDF)

#### [MODIFY] [agent.py](file:///c:/hackoProject/agent.py)
- Create `create_pdf_report_tool` using `fpdf`.
- Format the PDF with a professional header, patient details placeholder, and the content.

#### [MODIFY] [requirements.txt](file:///c:/hackoProject/requirements.txt)
- Add `fpdf`.

#### [MODIFY] [index.html](file:///c:/hackoProject/templates/index.html)
- Update "Summarize Report" to specifically request a PDF version.
- Add a dedicated "Download Official Report" button if the AI generates one.

### Feature 3: Multilingual "Local Doctor" Mode

#### [MODIFY] [index.html](file:///c:/hackoProject/templates/index.html)
- Add a **Language Toggle Switch** (English / Hindi / Tamil) in the UI (Header).
- Pass the selected language as a hidden field or context in the chat API call.

#### [MODIFY] [agent.py](file:///c:/hackoProject/agent.py)
- Update `SystemMessage` to respect the requested language.
- Instruct AI to explain complex terms simply when in "Local Mode".

### Feature 4: AI Confidence Meter

#### [MODIFY] [agent.py](file:///c:/hackoProject/agent.py)
- Update `SystemMessage` to append a confidence score (0-100) to the response in a structured format, e.g., `||CONFIDENCE:85||`.

#### [MODIFY] [index.html](file:///c:/hackoProject/templates/index.html)
- **JavaScript**: Parse the `||CONFIDENCE:XX||` tag from the response.
- **UI**: Display a color-coded bar or gauge (Green > 90, Yellow > 70, Red < 70) next to the AI response.
- Remove the tag from the visible text.

## Verification Plan

### Automated Tests
- None (UI heavy).

### Manual Verification
1.  **Voice Mode**:
    - Click "Live Call" -> Speak -> Verify Audio/Visual response.
2.  **PDF Report**:
    - Ask "Generate an official report for this chat".
    - Verify PDF downloads and opens with correct formatting.
3.  **Local Doctor Mode**:
    - Switch to "Hindi".
    - Ask "What is Diabetes?".
    - Verify response is in Hindi and simple to understand.
4.  **Confidence Meter**:
    - Ask a clear medical question (Expect High Confidence).
    - Ask a nonsensical/ambiguous question (Expect Low/Medium Confidence).
    - Verify the meter UI updates correctly.
