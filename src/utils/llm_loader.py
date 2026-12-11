import os
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI


def load_llm(config: dict):
    # create the LLM (OpenAI / Gemini) as per config.json
    provider = config["llm"].get("provider")
    if not provider:
        raise ValueError("LLM provider is not provided in the CONFIG file")

    provider = provider.lower()

    if provider == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OPENAI_API_KEY is missing from the .env file")
        return ChatOpenAI(
            model=config["llm"]["openai_model"],
            temperature=config["llm"]["temperature"],
            api_key=os.getenv("OPENAI_API_KEY"),
            max_retries=2
        )

    elif provider == "gemini":
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError("GEMINI_API_KEY is missing from the .env file")
        return ChatGoogleGenerativeAI(
            model=config["llm"]["gemini_model"],
            temperature=config["llm"]["temperature"],
            google_api_key=os.getenv("GEMINI_API_KEY"),
            max_retries=2
        )

    else:
        raise ValueError(f"Unknown provider '{provider}'. Use 'openai' or 'gemini'")
