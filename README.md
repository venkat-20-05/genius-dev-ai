
# 🚀 Genius Dev AI

### Your Intelligent Companion for Understanding and Improving Code

Genius Dev AI is a developer productivity platform designed to help programmers understand source code through structured explanations and code analysis.

The project currently provides a multi-language code explanation engine with Python AST analysis and Tree-sitter-powered structural analysis.

## 🚧 Project Status

**Currently under active development.**

The multi-language code explanation module is implemented and tested. Additional developer-assistant capabilities are planned.

## ✨ Implemented Features

- Multi-language code explanation.
- Python AST-based code analysis.
- Tree-sitter structural code parsing.
- Function and class detection.
- Variable and parameter identification.
- Conditional statement and loop detection.
- Line-by-line code explanations.
- Limited Python output prediction using a restricted AST-based interpreter.
- React frontend integrated with a FastAPI backend.

## 💻 Supported Programming Languages

| Language | Analysis |
|---|---|
| Python | AST-based explanation and structural analysis |
| JavaScript | Rule-based explanation and structural analysis |
| Java | Rule-based explanation and structural analysis |
| C | Rule-based explanation and structural analysis |
| C++ | Rule-based explanation and structural analysis |

**Note:** The current explanation engines use static, rule-based analysis. They do not execute arbitrary user code or provide complete AI-generated semantic explanations.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| Vite | Frontend build tool |
| JavaScript | Frontend programming |
| Python | Backend programming |
| FastAPI | Backend REST API |
| Python AST | Python source code analysis |
| Tree-sitter | Multi-language structural parsing |
| Git & GitHub | Version control |

## 🏗️ Project Architecture

```text
Genius Dev AI
│
├── frontend/
│   ├── React.js
│   ├── Vite
│   └── Code Explainer UI
│
├── backend/
│   ├── FastAPI
│   ├── main.py
│   ├── language_analyzer.py
│   └── test_language_analyzer.py
│
└── README.md
```

## ⚙️ Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/venkat-20-05/genius-dev-ai.git
cd genius-dev-ai
```

### 2. Start the backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Backend runs at:

http://127.0.0.1:8000

### 3. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at:

http://localhost:5173

## 🔮 Planned Features

- Intelligent code review.
- GitHub repository analysis.
- AI-powered resume analysis.
- Technical interview preparation.
- Developer assistant chatbot.
- Enhanced debugging and error detection.

## 👨‍💻 Developer

**Reddy Naga Venkata Sai**

Computer Science and Engineering Undergraduate

GitHub: https://github.com/venkat-20-05

LinkedIn: https://linkedin.com/in/reddy-naga-venkata-sai-0a12a1354

Portfolio: https://venkat-portfolio-ivory.vercel.app/

## 📜 License

License to be determined.
