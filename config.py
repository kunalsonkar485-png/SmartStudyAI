import os
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent
class Config:
    SECRET_KEY=os.getenv('SECRET_KEY','change-me')
    SQLALCHEMY_DATABASE_URI='sqlite:///'+str(BASE_DIR/'instance'/'smartstudy.db')
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    UPLOAD_FOLDER=str(BASE_DIR/'uploads')
    MAX_CONTENT_LENGTH=10*1024*1024
    AI_PROVIDER=os.getenv('AI_PROVIDER','demo')
    OPENAI_API_KEY=os.getenv('OPENAI_API_KEY','')
    OPENAI_MODEL=os.getenv('OPENAI_MODEL','gpt-5-mini')
    OLLAMA_URL=os.getenv('OLLAMA_URL','http://localhost:11434/api/generate')
    OLLAMA_MODEL=os.getenv('OLLAMA_MODEL','llama3.2')
