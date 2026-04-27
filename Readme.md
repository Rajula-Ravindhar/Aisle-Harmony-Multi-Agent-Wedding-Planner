# 🕊️ Aisle & Harmony: AI-Powered Wedding Orchestrator

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-00a67d.svg?logo=fastapi)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-Integration-green.svg)](https://python.langchain.com/)
[![LLM: LLaMA 3](https://img.shields.io/badge/LLM-LLaMA%203%20(Groq)-orange.svg)](https://groq.com/)

Aisle & Harmony is a production-ready, multi-agent AI system designed to intelligently orchestrate complex event planning. By leveraging a Supervisor-to-Worker agentic architecture, it dynamically routes travel, venue, and entertainment requirements to specialized AI agents, compiling the results into a seamless, unified itinerary.

## 🧠 System Architecture

This project moves beyond standard chatbots by implementing an **Orchestrated Multi-Agent System**. 

- **The Main Agent (Supervisor):** Powered by a heavy-weight LLM, this agent acts as the orchestrator. It processes the user's natural language request, handles complex geographical logic (like resolving small towns to major airports), and delegates tasks to sub-agents.
- **The Worker Agents (Tools):** Specialized agents execute distinct tasks:
  - ✈️ **Travel Agent:** Processes source/destination data and fetches real-time flight options.
  - 🏛️ **Venue Agent:** Utilizes web-scraping (Tavily API) to find highly-rated local venues.
  - 🎵 **Entertainment Agent:** Curates customized playlists based on specific genre requests.
- **Data Pipeline:** The raw agent output is passed through a strict Pydantic structured output formatter to guarantee 100% reliable JSON payloads for the frontend.

## 🚀 Key Features

* **Intelligent Geographic Routing:** Automatically detects if a user's starting location lacks an airport and reroutes travel plans to the nearest major IATA hub.
* **Graceful Degradation:** The agent network is fault-tolerant. If a specific tool (e.g., flight search) times out, the system gracefully continues planning the other components without crashing.
* **Decoupled Full-Stack Design:** A clean separation of concerns using a robust Python/FastAPI backend and a vanilla HTML/CSS/JS frontend, communicating via asynchronous REST endpoints.

## 🛠️ Technology Stack

* **Backend:** FastAPI, Python, Uvicorn
* **AI Orchestration:** LangChain / LangGraph 
* **LLM Provider:** Groq (LLaMA-3-70B for Supervisor, LLaMA-3-8B for tool execution)
* **Search / Data:** Tavily API (Real-time Web OSINT)
* **Frontend:** HTML5, CSS3, Vanilla JavaScript, Fetch API

## ⚙️ Installation & Setup

**Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/aisle-and-harmony.git](https://github.com/yourusername/aisle-and-harmony.git)
   cd aisle-and-harmony

* Run the Application:
    - uvicorn main:app --reload

* Access the UI: Open your browser and navigate to
http://127.0.0.1:8000

## 🗺️ Future Roadmap

- Aisle & Harmony is built on an extensible State Graph architecture, allowing for infinite vertical and horizontal scaling. Future implementations include:

* Expanded Agent Roster: Introducing new sub-agents for specialized micro-tasks, including:

    * Catering & Menu Agent (Dietary restriction parsing and local caterer discovery).

    * Budget Optimization Agent (Dynamic cost estimation based on guest count).

    * Timeline Agent (Generating minute-by-minute schedules for the event day).

* Hyper-Local & Regional Support: Deep integration for Tier-2 and Tier-3 cities, allowing the AI to factor in regional cultural traditions, local vendor discovery, and multi-language prompt support.

* Dynamic Tool Integration: Transitioning to dynamic tool-calling where the Supervisor agent can hot-swap APIs based on the destination (e.g., swapping a US flight API for an Indian railway API based on distance constraints).

## 👨‍💻 Author
- Rajula Ravindhar Data Science and AI Aspirant