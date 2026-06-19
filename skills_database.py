"""
skills_database.py
Contains a curated list of common technical and soft skills used for matching
resumes against job descriptions. The skill_matcher uses this list to identify
which skills appear in both texts.
"""

# All skills stored in lowercase for case-insensitive matching.
# Organized by category for readability, but flattened into one set at the end.

PROGRAMMING_LANGUAGES = [
    "python", "java", "javascript", "typescript", "c++", "c#", "c",
    "ruby", "go", "golang", "rust", "swift", "kotlin", "scala",
    "php", "r", "matlab", "perl", "dart", "lua", "haskell",
    "objective-c", "assembly", "fortran", "cobol",
]

WEB_TECHNOLOGIES = [
    "html", "html5", "css", "css3", "sass", "less", "bootstrap",
    "tailwind", "react", "react.js", "reactjs", "angular", "angular.js",
    "vue", "vue.js", "vuejs", "svelte", "next.js", "nextjs", "nuxt.js",
    "nuxtjs", "jquery", "webpack", "vite", "babel",
]

BACKEND_FRAMEWORKS = [
    "django", "flask", "fastapi", "express", "express.js", "node.js",
    "nodejs", "spring", "spring boot", "springboot", "laravel", "rails",
    "ruby on rails", ".net", "asp.net", "aspnet", "nestjs", "koa",
]

MOBILE_TECHNOLOGIES = [
    "android", "ios", "react native", "flutter", "xamarin", "ionic",
    "swift ui", "swiftui", "jetpack compose",
]

DATABASES = [
    "mysql", "postgresql", "postgres", "mongodb", "sqlite", "oracle",
    "redis", "elasticsearch", "cassandra", "dynamodb", "firebase",
    "firestore", "supabase", "neo4j", "couchdb",
]

CLOUD_AND_DEVOPS = [
    "aws", "amazon web services", "azure", "gcp", "google cloud",
    "docker", "kubernetes", "k8s", "terraform", "ansible", "jenkins",
    "github actions", "gitlab ci", "circleci", "travis ci", "ci/cd",
    "heroku", "digitalocean", "vercel", "netlify",
]

DATA_SCIENCE_AND_ML = [
    "machine learning", "deep learning", "artificial intelligence", "ai",
    "data science", "data analysis", "data visualization", "nlp",
    "natural language processing", "computer vision", "tensorflow",
    "pytorch", "keras", "scikit-learn", "sklearn", "pandas", "numpy",
    "matplotlib", "seaborn", "plotly", "tableau", "power bi",
    "jupyter", "opencv", "hugging face", "transformers",
    "generative ai", "llm", "large language models", "rag",
]

TOOLS_AND_PLATFORMS = [
    "git", "github", "gitlab", "bitbucket", "jira", "confluence",
    "slack", "figma", "sketch", "adobe xd", "photoshop", "illustrator",
    "postman", "swagger", "vs code", "intellij", "eclipse", "vim",
    "linux", "unix", "bash", "powershell", "windows",
]

CYBERSECURITY = [
    "cybersecurity", "penetration testing", "ethical hacking",
    "network security", "cryptography", "siem", "firewall",
    "vulnerability assessment", "incident response",
]

ARCHITECTURE_AND_CONCEPTS = [
    "rest api", "restful", "graphql", "grpc", "microservices",
    "serverless", "event-driven", "mvc", "oop", "solid",
    "design patterns", "system design", "agile", "scrum", "kanban",
    "tdd", "test driven development", "unit testing", "integration testing",
    "api design", "database design",
]

SOFT_SKILLS = [
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management", "project management",
    "collaboration", "adaptability", "creativity", "attention to detail",
    "analytical skills", "mentoring", "presentation",
    "stakeholder management", "decision making",
]

# Combine all categories into one master set (lowercase, deduplicated)
ALL_SKILLS = set()
for category in [
    PROGRAMMING_LANGUAGES,
    WEB_TECHNOLOGIES,
    BACKEND_FRAMEWORKS,
    MOBILE_TECHNOLOGIES,
    DATABASES,
    CLOUD_AND_DEVOPS,
    DATA_SCIENCE_AND_ML,
    TOOLS_AND_PLATFORMS,
    CYBERSECURITY,
    ARCHITECTURE_AND_CONCEPTS,
    SOFT_SKILLS,
]:
    ALL_SKILLS.update(category)
