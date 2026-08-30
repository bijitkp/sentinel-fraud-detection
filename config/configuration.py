# config/configuration.py

import os

from pathlib import Path
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq


class Configuration:

    def __init__(self):

        project_root = Path(__file__).resolve().parent.parent

        env_file = project_root / ".env"

        load_dotenv(env_file)

        self.llm_provider = os.getenv(
            "LLM_PROVIDER",
            ""
        ).lower()

        self.openai_api_key = os.getenv(
            "OPENAI_API_KEY",
            ""
        )

        self.openai_model_name = os.getenv(
            "OPENAI_MODEL_NAME",
            ""
        )

        self.groq_api_key = os.getenv(
            "GROQ_API_KEY",
            ""
        )

        self.groq_model_name = os.getenv(
            "GROQ_MODEL_NAME",
            ""
        )

        db_path = os.getenv(
            "DB_PATH",
            "data/sentinel.db"
        )

        self.db_path = self._resolve_path(
            project_root,
            db_path
        )

    def _resolve_path(self, project_root, path):

        path = Path(path)

        if path.is_absolute():
            return str(path)

        return str(project_root / path)

    def get_llm(self):

        if self.llm_provider == "openai":
            if not self.openai_api_key:
                raise ValueError(
                    "OPENAI_API_KEY is not configured."
                )

            if not self.openai_model_name:
                raise ValueError(
                    "OPENAI_MODEL_NAME is not configured."
                )

            return ChatOpenAI(
                model=self.openai_model_name,
                api_key=self.openai_api_key
            )

        if self.llm_provider == "groq":

            if not self.groq_api_key:
                raise ValueError(
                    "GROQ_API_KEY is not configured."
                )

            if not self.groq_model_name:
                raise ValueError(
                    "GROQ_MODEL_NAME is not configured."
                )

            return ChatGroq(
                model=self.groq_model_name,
                api_key=self.groq_api_key
            )

        raise ValueError(
            "Unsupported LLM_PROVIDER: "
            f"{self.llm_provider}"
        )