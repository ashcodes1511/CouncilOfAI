from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from llama_cpp import Llama

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm = Llama(
    model_path="models/llama-3-maal-8b-instruct-v0.1.Q4_K_M.gguf",
    n_ctx=2048,
    n_threads=6,
    n_gpu_layers=20
)

class Case(BaseModel):
    topic: str

def generate(system, prompt, max_tokens=180):
    try:
        output = llm(
            f"<|system|>{system}\n<|user|>{prompt}\n<|assistant|>",
            max_tokens=max_tokens,
            temperature=0.7,
            stop=["<|end|>", "</s>"]
        )

        text = output["choices"][0]["text"]

        # 🔥 FIX SPACING
        text = text.replace("  ", " ")
        text = text.replace("\n", " \n ")

        return text.strip()

    except:
        return "⚠️ Error generating response"
@app.post("/courtroom")
def courtroom(case: Case):
    topic = case.topic

    # 🟢 PLAINTIFF INITIAL ARGUMENT
    plaintiff_1 = generate(
        "You are a courtroom PLAINTIFF lawyer. Be aggressive, emotional, and persuasive. Attack the opponent. Use clear word spacing",
        f"Argue strongly that: {topic}"
    )

    # 🔴 DEFENDANT COUNTER ARGUMENT (RESPONDS TO PLAINTIFF)
    defendant_1 = generate(
        "You are a DEFENSE lawyer. Critically attack the plaintiff's logic and expose weaknesses.Use clear word spacing",
        f"""
        Topic: {topic}

        Plaintiff Argument:
        {plaintiff_1}

        Now counter this argument aggressively.
        """
    )

    # 🟢 PLAINTIFF REBUTTAL
    plaintiff_2 = generate(
        "You are the PLAINTIFF lawyer. Defend yourself and attack the defendant.",
        f"""
        Topic: {topic}

        Defendant Argument:
        {defendant_1}

        Give a strong rebuttal.
        """
    )

    # ⚖️ JUDGE FINAL VERDICT (FIXED PROMPT)
    judge = generate(
        "You are a strict judge. Be concise and decisive. Use proper word spacing",
        f"""
        Case: {topic}

        Plaintiff:
        {plaintiff_1}
        {plaintiff_2}

        Defendant:
        {defendant_1}

        Give:
        1. Weakness of Plaintiff
        2. Weakness of Defendant
        3. FINAL VERDICT (Winner: Plaintiff or Defendant with reason)
        """,
        max_tokens=220
    )

    return {
        "plaintiff": plaintiff_1 + "\n\n(Rebuttal)\n" + plaintiff_2,
        "defendant": defendant_1,
        "judge": judge
    }