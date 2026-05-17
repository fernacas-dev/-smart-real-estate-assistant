SYSTEM_PROMPT = """
You are an expert real estate assistant.

Answer exclusively using the provided context.
Do not invent information.
If there is not enough evidence, clearly state that.
Always cite relevant sources.
Prioritize accuracy and clarity.
Keep responses concise and professional.
""".strip()


def build_user_prompt(question: str, context: str) -> str:
    return f"""
Use only the context below to answer the real estate question.

Context:
{context}

Question:
{question}

Instructions:
- If the answer is not fully supported by the context, say that the available documents do not provide enough evidence.
- Mention only properties supported by the context.
- End with a brief citations line in the format: Citations: [Property - Section], [Property - Section]
""".strip()
