import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
from pypdf import PdfReader
from docx import Document

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set.")

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"



class resumeData(BaseModel):
    candidate_name : str
    skills : list[str]
    experience_years : int
    education : str
    projects : list[str]
    other_relevant_info : str


class jobDescription(BaseModel):
    job_title : str
    company : str
    required_skills: list[str]
    preferred_skills: list[str]
    min_experience_years: float
    education_requirement: str
    key_responsibilities: list[str]


class MatchResult(BaseModel):
    score: int 
    matching_skills: list[str]
    missing_skills: list[str]
    strengths: list[str]
    gaps: list[str]
    summary: str


def extract_json(system_prompt: str, user_content: str, schema_class: type[BaseModel]):
    schema = schema_class.model_json_schema()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    f"{system_prompt}\n"
                    f"Return ONLY valid JSON matching this schema:\n{json.dumps(schema)}"
                ),
            },
            {"role": "user", "content": user_content},
        ],
        response_format={"type": "json_object"},
    )
    raw = json.loads(response.choices[0].message.content)
    return schema_class(**raw)


def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        reader = PdfReader(file_path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif file_path.suffix.lower() == ".docx":
        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs)
    return ""

# resume_text = """
# Rohan Kulkarni
# Bengaluru, Karnataka, India | +91 98204 51920 | rohan.kulkarni.ml@email.com | github.com/rohank-ml
# SUMMARY
# Machine Learning Engineer with 3.5 years of experience building and deploying recommendation and NLP systems in production. Skilled in Python, PyTorch, and end-to-end ML pipelines on cloud GPU infrastructure, with a focus on improving model latency and offline/online metrics.
# EXPERIENCE
# Machine Learning Engineer | CartPulse Technologies (Bengaluru)
# July 2024 – Present
# • Built and deployed a two-stage product ranking pipeline serving 4M+ daily active users using PyTorch and Triton Inference Server.
# • Reduced p99 model inference latency from 85ms to 42ms using ONNX quantization and dynamic batching on NVIDIA A10G GPUs.
# • Designed and monitored 12+ online A/B tests with product teams, resulting in a 3.4% lift in click-through rate (CTR).
# • Automated feature ingestion and drift monitoring workflows using Airflow, Spark, and SQL.
# Data Scientist / ML Developer | FinSight Analytics (Pune)
# June 2023 – June 2024
# • Fine-tuned open-source transformer models (BERT, RoBERTa) for customer support ticket routing and intent classification across 15 categories.
# • Built REST APIs with FastAPI and Dockerized microservices deployed on Kubernetes (AWS EKS).
# • Improved F1 score on imbalanced fraud-detection datasets by 6% through feature engineering and XGBoost hyperparameter tuning.
# EDUCATION
# B.Tech in Computer Science and Engineering
# Visvesvaraya National Institute of Technology (VNIT), Nagpur | 2019 – 2023
# CGPA: 8.4 / 10
# TECHNICAL SKILLS
# • Languages: Python, SQL, Bash
# • ML Frameworks: PyTorch, TensorFlow, Scikit-learn, Hugging Face, XGBoost
# • MLOps & Infra: Docker, Kubernetes, Triton Inference Server, Apache Airflow, Spark, AWS (S3, SageMaker, EKS), Git
# PROJECTS
# • Lightweight RAG Search Engine: Built a hybrid semantic-lexical search prototype using FAISS and SentenceTransformers, indexing 500k technical docs with sub-100ms retrieval time.
# """



job_description = """
job_title: Machine Learning Engineer
company: Google
department: AI & Infrastructure
location: Bengaluru / Hyderabad / Hybrid
experience_level: Mid-Senior (L4)

summary: >
  Design, train, and deploy scalable machine learning and generative AI models
  across core Google products while optimizing latency, throughput, and system reliability.

responsibilities:
  - Build end-to-end ML pipelines from data ingestion to model serving
  - Train, fine-tune, and evaluate large-scale ML/LLM models
  - Optimize inference latency and compute efficiency on GPUs and TPUs
  - Run online A/B experiments and monitor production model health
  - Collaborate with research, product, and infrastructure teams

qualifications:
  minimum:
    - Bachelor's degree in Computer Science, AI, or equivalent practical experience
    - Strong coding proficiency in Python and/or C++
    - Hands-on experience shipping production ML systems
  preferred:
    - Master's or PhD in Machine Learning or related technical field
    - Experience with PyTorch, JAX, or TensorFlow at scale
    - Familiarity with distributed training and model serving frameworks

tech_stack:
  languages: [Python, C++, SQL]
  frameworks: [JAX, PyTorch, TensorFlow]
  infrastructure: [TPUs, GPUs, Kubernetes, Borg]

compensation_estimate_inr:
  currency: INR
  range: 55,00,000 - 95,00,000
  includes: [Base Salary, Annual Bonus, Equity (RSUs)]


"""


# parsed_resume = extract_json(
#     system_prompt="You are a resume parser. Extract structured candidate details accurately.",
#     user_content=f"Resume text:\n{resume_text}",
#     schema_class=resumeData,
# )


parsed_jd = extract_json(
    system_prompt="You are a job description parser. Extract structured role requirements accurately.",
    user_content=f"Job description:\n{job_description}",
    schema_class=jobDescription,
)

resume_folder = Path("resumes")
all_results = []

for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() in [".pdf", ".docx"]:
        print(f"Checking: {file_path.name}")
        resume_text = read_resume(file_path)

        parsed_resume = extract_json(
            system_prompt="You are a resume parser. Extract structured candidate details accurately.",
            user_content=f"Resume text:\n{resume_text}",
            schema_class=resumeData,
        )

        match_result = extract_json(
            system_prompt=(
                "You are an expert technical recruiter. Compare the candidate's parsed resume JSON "
                "against the parsed job description JSON. Give a realistic score from 1 to 10 "
                "and clearly list matching skills, missing skills, strengths, gaps, and a brief summary."
            ),
            user_content=(
                f"Parsed Resume:\n{parsed_resume.model_dump_json(indent=2)}\n\n"
                f"Parsed Job Description:\n{parsed_jd.model_dump_json(indent=2)}"
            ),
            schema_class=MatchResult,
        )

        all_results.append((match_result.score, parsed_resume.candidate_name, match_result))

# match_result = extract_json(
#     system_prompt=(
#         "You are an expert technical recruiter. Compare the candidate's parsed resume JSON "
#         "against the parsed job description JSON. Give a realistic score from 1 to 10 "
#         "and clearly list matching skills, missing skills, strengths, gaps, and a brief summary."
#     ),
#     user_content=(
#         f"Parsed Resume:\n{parsed_resume.model_dump_json(indent=2)}\n\n"
#         f"Parsed Job Description:\n{parsed_jd.model_dump_json(indent=2)}"
#     ),
#     schema_class=MatchResult,
# )

all_results.sort(key=lambda x: x[0], reverse=True)
top_2 = all_results[:2]

print("\n=== TOP 2 MATCH RESULTS ===")
for score, name, result in top_2:
    print(f"\nCandidate: {name} | Score: {score}/10")
    print(result.model_dump_json(indent=2))
