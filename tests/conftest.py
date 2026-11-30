"""Keep local credentials and Kubernetes contexts out of test collection."""
import os

os.environ["KINTSUGI_MODE"] = "replay"
os.environ["PYTHON_DOTENV_DISABLED"] = "1"
os.environ["GROQ_API_KEY"] = ""
os.environ["LLM_PROVIDER"] = "groq"
