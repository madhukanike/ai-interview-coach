import re
import os

try:
    import pdfplumber
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False


# ─── SKILL KEYWORDS (expanded with aliases) ────────────────────────────────
# Each entry: (canonical_name, [list of patterns to match])
SKILL_DEFINITIONS = [
    # ── Programming Languages ──
    ('python',              ['python']),
    ('java',                ['java']),
    ('javascript',          ['javascript', 'js']),
    ('typescript',          ['typescript', 'ts']),
    ('c++',                 [r'c\+\+', 'cpp']),
    ('c#',                  ['c#', 'csharp']),
    ('r',                   [r'\br\b']),
    ('scala',               ['scala']),
    ('go',                  [r'\bgo\b', 'golang']),
    ('rust',                ['rust']),
    ('kotlin',              ['kotlin']),
    ('swift',               ['swift']),
    ('php',                 ['php']),
    ('ruby',                ['ruby']),
    ('matlab',              ['matlab']),
    ('bash',                ['bash', 'shell scripting', 'shell script']),

    # ── AI / LLM / GenAI ──
    ('llm',                 ['llm', 'llms', 'large language model', 'large language models']),
    ('generative ai',       ['generative ai', 'gen ai', 'genai']),
    ('prompt engineering',  ['prompt engineering', 'prompt engineer', 'prompting']),
    ('rag',                 ['rag', 'retrieval augmented generation', 'retrieval-augmented']),
    ('langchain',           ['langchain', 'lang chain']),
    ('llamaindex',          ['llamaindex', 'llama index', 'llama-index']),
    ('openai',              ['openai', 'open ai', 'chatgpt', 'gpt-4', 'gpt4', 'gpt-3']),
    ('hugging face',        ['hugging face', 'huggingface', 'hf transformers']),
    ('transformers',        ['transformers', 'transformer model', 'attention mechanism']),
    ('bert',                ['bert', 'roberta', 'distilbert']),
    ('fine tuning',         ['fine tuning', 'fine-tuning', 'finetuning', 'lora', 'rlhf']),
    ('vector database',     ['vector database', 'vector db', 'vectordb', 'pinecone', 'weaviate', 'chroma', 'faiss', 'qdrant']),
    ('embeddings',          ['embeddings', 'word embeddings', 'text embeddings', 'embedding model']),
    ('ai agents',           ['ai agent', 'ai agents', 'agentic', 'autonomous agent', 'multi-agent']),
    ('tool calling',        ['tool calling', 'function calling', 'tool use']),
    ('ai workflow',         ['ai workflow', 'workflow automation', 'ai pipeline']),
    ('model evaluation',    ['model evaluation', 'model eval', 'llm evaluation', 'evals']),

    # ── Machine Learning ──
    ('machine learning',    ['machine learning', 'ml']),
    ('deep learning',       ['deep learning', 'dl', 'neural network', 'neural networks']),
    ('nlp',                 ['nlp', 'natural language processing']),
    ('computer vision',     ['computer vision', 'cv', 'image recognition', 'object detection']),
    ('tensorflow',          ['tensorflow', 'tf']),
    ('pytorch',             ['pytorch', 'torch']),
    ('keras',               ['keras']),
    ('scikit-learn',        ['scikit-learn', 'sklearn', 'scikit learn']),
    ('xgboost',             ['xgboost', 'xgb']),
    ('lightgbm',            ['lightgbm', 'lgbm']),
    ('mlops',               ['mlops', 'ml ops', 'model deployment', 'model serving']),
    ('feature engineering', ['feature engineering', 'feature selection', 'feature extraction']),
    ('data science',        ['data science', 'data scientist']),
    ('data analysis',       ['data analysis', 'data analytics', 'data analyst']),

    # ── Data Tools ──
    ('pandas',              ['pandas']),
    ('numpy',               ['numpy']),
    ('matplotlib',          ['matplotlib']),
    ('seaborn',             ['seaborn']),
    ('opencv',              ['opencv', 'cv2']),
    ('power bi',            ['power bi', 'powerbi']),
    ('tableau',             ['tableau']),
    ('excel',               ['excel', 'ms excel', 'microsoft excel']),
    ('jupyter',             ['jupyter', 'jupyter notebook', 'ipynb']),

    # ── Web Frameworks ──
    ('flask',               ['flask']),
    ('django',              ['django']),
    ('fastapi',             ['fastapi', 'fast api']),
    ('react',               ['react', 'reactjs', 'react.js']),
    ('angular',             ['angular', 'angularjs']),
    ('vue',                 ['vue', 'vuejs', 'vue.js']),
    ('node.js',             ['node.js', 'nodejs', 'node js']),
    ('express',             ['express', 'expressjs']),
    ('next.js',             ['next.js', 'nextjs', 'next js']),
    ('html',                ['html', 'html5']),
    ('css',                 ['css', 'css3']),
    ('rest api',            ['rest api', 'restful', 'rest', 'restful api']),
    ('graphql',             ['graphql']),

    # ── Cloud & DevOps ──
    ('aws',                 ['aws', 'amazon web services', 's3', 'ec2', 'lambda', 'sagemaker']),
    ('azure',               ['azure', 'microsoft azure', 'azure ml']),
    ('gcp',                 ['gcp', 'google cloud', 'google cloud platform', 'bigquery', 'vertex ai']),
    ('docker',              ['docker', 'containerization', 'containers']),
    ('kubernetes',          ['kubernetes', 'k8s']),
    ('ci/cd',               ['ci/cd', 'cicd', 'github actions', 'jenkins', 'gitlab ci']),
    ('terraform',           ['terraform']),
    ('linux',               ['linux', 'ubuntu', 'unix']),

    # ── Databases ──
    ('sql',                 ['sql', 'mysql', 'postgresql', 'postgres', 'structured query']),
    ('mongodb',             ['mongodb', 'mongo']),
    ('redis',               ['redis']),
    ('sqlite',              ['sqlite']),
    ('firebase',            ['firebase']),
    ('nosql',               ['nosql', 'no-sql']),
    ('elasticsearch',       ['elasticsearch', 'elastic search']),

    # ── Tools ──
    ('git',                 ['git', 'version control']),
    ('github',              ['github']),
    ('postman',             ['postman']),
    ('jira',                ['jira']),
    ('figma',               ['figma']),

    # ── Concepts ──
    ('oop',                 ['oop', 'object oriented', 'object-oriented']),
    ('agile',               ['agile', 'scrum', 'sprint']),
    ('microservices',       ['microservices', 'micro services']),
    ('system design',       ['system design']),
    ('data structures',     ['data structures', 'dsa', 'algorithms']),
    ('api integration',     ['api integration', 'api development', 'api design']),
    ('unit testing',        ['unit testing', 'pytest', 'test driven', 'tdd']),
]


def extract_text_from_pdf(path: str) -> str:
    text = ""
    # Try pypdf first (more reliable)
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        for page in reader.pages:
            text += (page.extract_text() or "") + "\n"
    except Exception:
        pass

    # Fallback to pdfplumber
    if not text.strip() and PDF_SUPPORT:
        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        except Exception:
            pass

    if not text.strip():
        raise ValueError("Could not extract text from PDF. Try saving as DOCX or TXT.")
    return text


def extract_text_from_docx(path: str) -> str:
    if not DOCX_SUPPORT:
        raise ImportError("python-docx not installed.")
    doc = Document(path)
    return "\n".join([p.text for p in doc.paragraphs])


def extract_text_from_txt(path: str) -> str:
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()


def extract_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(path)
    elif ext in ('.docx', '.doc'):
        return extract_text_from_docx(path)
    else:
        return extract_text_from_txt(path)


def extract_skills(text: str) -> list:
    """
    Smart skill extraction:
    - Matches canonical skill name + all aliases
    - Case insensitive
    - Handles multi-word skills
    - Returns canonical names only (no duplicates)
    """
    text_lower = text.lower()
    # Normalize whitespace
    text_lower = re.sub(r'\s+', ' ', text_lower)

    found = []
    for canonical, patterns in SKILL_DEFINITIONS:
        matched = False
        for pattern in patterns:
            try:
                # Add word boundaries for short patterns to avoid false matches
                if len(pattern) <= 3 and not pattern.startswith('\\b'):
                    search_pattern = r'\b' + re.escape(pattern) + r'\b'
                else:
                    search_pattern = pattern
                if re.search(search_pattern, text_lower, re.IGNORECASE):
                    matched = True
                    break
            except re.error:
                if pattern.lower() in text_lower:
                    matched = True
                    break
        if matched:
            found.append(canonical)

    return list(set(found))


def extract_name(text: str) -> str:
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    if lines:
        first = lines[0]
        if len(first.split()) <= 5 and len(first) < 50:
            return first
    return "Candidate"


def extract_email(text: str) -> str:
    match = re.search(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', text)
    return match.group(0) if match else ""


def extract_jd_title(text: str) -> str:
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        if 2 <= len(line.split()) <= 8 and len(line) < 60:
            return line
    return "Position"


def parse_resume(path: str) -> dict:
    raw_text = extract_text(path)
    skills = extract_skills(raw_text)
    name = extract_name(raw_text)
    email = extract_email(raw_text)
    return {
        'raw_text': raw_text,
        'skills': skills,
        'name': name,
        'email': email,
    }


def parse_jd(jd_text: str) -> dict:
    skills = extract_skills(jd_text)
    title = extract_jd_title(jd_text)
    return {
        'raw_text': jd_text,
        'skills': skills,
        'title': title,
    }