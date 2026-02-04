# 🏥 MediAgent - Advanced Medical AI System

MediAgent is a comprehensive AI-powered medical assistant system built effectively for hackathons and rapid prototyping. It leverages **Google Gemini (via LangChain)** for intelligence, providing multi-modal capabilities including text, image analysis, and voice interaction.

![MediAgent](https://via.placeholder.com/800x400?text=MediAgent+System)

## 🌟 Key Features

*   **🤖 Intelligent Medical Agent**: effectively Powered by `gemini-2.5-flash`, capable of answering complex medical queries with empathy and accuracy.
*   **📚 RAG (Retrieval-Augmented Generation)**: Upload PDF medical reports/documents to chat with your data effectively.
*   **👁️ Visual Analysis**: Upload medical images (X-rays, skin conditions) for AI analysis and insights.
*   **🗣️ Voice-to-Voice**: Interactive voice chat with server-side TTS (Text-to-Speech) supporting multiple languages (English, Hindi, Tamil).
*   **📄 Report Generation**: Auto-generate downloadable Markdown or PRO PDF medical reports for patients.
*   **🧠 Patient Memory**: "Remembers" patient details like allergies and conditions during the session.

## 🛠️ Tech Stack

*   **Backend**: Flask (Python)
*   **AI/LLM**: Google Gemini (`gemini-2.5-flash`) via LangChain Google GenAI
*   **Orchestration**: LangGraph (for agentic workflows)
*   **Vector Query**: ChromaDB (for RAG)
*   **Search**: Tavily API (for real-time medical research)
*   **Frontend**: HTML5, TailwindCSS (inferred), JavaScript
*   **Database**: SQLite (for user & chat history)

## 🚀 Installation & Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/Adyypower/MediAgent-System-.git
    cd MediAgent-System-
    ```

2.  **Create a Virtual Environment**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure Environment Variables**
    Create a `.env` file in the root directory and add your API keys:
    ```env
    GOOGLE_API_KEY=your_google_gemini_key
    TAVILY_API_KEY=your_tavily_search_key
    ```

5.  **Initialize Database**
    The app automatically creates `users.db` on the first run.

6.  **Run the Application**
    ```bash
    python app.py
    ```
    Visit `http://localhost:5000` in your browser.

## 📂 Project Structure

*   `app.py`: Main Flask application entry point and routes.
*   `agent.py`: LangGraph agent definition, tools, and system prompts.
*   `rag.py`: RAG (PDF processing) logic using ChromaDB.
*   `templates/`: HTML templates for the frontend.
*   `uploads/`: Directory for storing uploaded files and generated reports (not committed).

## ⚠️ Disclaimer
This is an AI-based system intended for educational and developmental purposes. **It is not a substitute for professional medical advice, diagnosis, or treatment.** Always consult a qualified healthcare provider.
