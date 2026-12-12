\# EnterpriseOS AI



\*\*An Autonomous Enterprise AI Agent Platform\*\*



\[!\[Live Demo](https://img.shields.io/badge/Live%20Demo-Visit%20Application-2563EB)](https://enterpriseos-ai.vercel.app)



EnterpriseOS AI is a multi-agent enterprise intelligence platform designed to investigate operational questions, analyze business data, validate findings, and generate structured reports.



\## Live Demo



\*\*\[Explore EnterpriseOS AI](https://enterpriseos-ai.vercel.app)\*\*



The public demo uses pre-generated sample investigations. Live AI execution is disabled in the public environment to prevent unauthorized API usage.



\## Key Capabilities



\- Multi-agent orchestration using LangGraph.

\- Intelligent task classification and planning.

\- Enterprise data research and analysis.

\- Controlled database tool selection and execution.

\- Independent validation of analytical findings.

\- Structured enterprise report generation.

\- Investigation history and report viewing.

\- FastAPI backend and React-based frontend.



\## Architecture



The platform follows a multi-agent architecture:



1\. \*\*Supervisor Agent\*\* – Classifies incoming enterprise requests.

2\. \*\*Planner Agent\*\* – Generates an investigation plan.

3\. \*\*Researcher Agent\*\* – Retrieves relevant evidence and data.

4\. \*\*Analyst Agent\*\* – Evaluates findings and calculates performance indicators.

5\. \*\*Validator Agent\*\* – Independently checks analytical results.

6\. \*\*Reporter Agent\*\* – Produces structured investigation reports.



Additional components support database tool selection, controlled execution, and general enterprise queries.



\## Technology Stack



| Layer | Technologies |

|---|---|

| Backend | Python, FastAPI |

| Agent Orchestration | LangGraph, LangChain |

| LLM Integration | OpenAI API |

| Database | PostgreSQL, Neon |

| Frontend | React, TypeScript, Vite |

| Data Validation | Pydantic |

| Testing | Pytest |

| Deployment | Vercel |



\## Project Structure



```text

enterpriseos-ai/

├── backend/

│   ├── app/

│   │   ├── agents/

│   │   ├── api/

│   │   ├── core/

│   │   ├── orchestration/

│   │   ├── schemas/

│   │   ├── services/

│   │   └── tools/

│   └── tests/

├── frontend/

│   └── src/

│       ├── assets/

│       ├── data/

│       ├── services/

│       └── App.tsx

├── docs/

└── infrastructure/

```



\## Local Development



\### Backend



```powershell

cd backend

python -m venv venv

.\\venv\\Scripts\\Activate.ps1

pip install -r requirements.txt

```



Configure your environment variables using `backend/.env.example`.



Start the API:



```powershell

python -m uvicorn app.main:app --reload

```



API documentation:



`http://127.0.0.1:8000/docs`



\### Frontend



Open another terminal:



```powershell

cd frontend

npm install

npm run dev

```



Frontend development URL:



`http://localhost:5173`



\## Testing



Run backend tests from the backend directory:



```powershell

python -m pytest -v

```



\## Public Demo



The deployed frontend runs in demo mode with sample investigation data. Backend AI execution and database access are not exposed through the public demo.



\## Security



\- API keys and database credentials are stored in environment variables.

\- Environment files are excluded from Git.

\- Database tools use an allowlisted set of operations.

\- Public demo execution is disabled to prevent unauthorized AI API usage.



\## Project Status



The frontend is publicly deployed. The backend and multi-agent execution workflow are available for local development.



\---



\*\*Project:\*\* EnterpriseOS AI  

\*\*Live Application:\*\* https://enterpriseos-ai.vercel.app  

\*\*Repository:\*\* https://github.com/Upasana167/enterpriseos-ai

