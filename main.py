from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

app.mount("/static", StaticFiles(directory="static"), name="static")


# Added Framework and Length to get much better results
class PostRequest(BaseModel):
    topic: str
    tone: str
    target_audience: str
    framework: str
    length: str


@app.get("/")
async def read_index():
    return FileResponse("static/index.html")


@app.post("/generate_post")
async def generate_post(request: PostRequest):
    try:
        # Advanced Prompt Engineering based on user selection
        framework_instructions = {
            "AIDA":
            "Use the AIDA framework: Attention (Hook), Interest (Fact/Story), Desire (Benefits), Action (Call to action).",
            "PAS":
            "Use the PAS framework: Problem (Identify their pain point), Agitation (Explain why it hurts), Solution (Provide the answer).",
            "Story":
            "Start with a personal anecdote or a 'Time I failed/learned' story, then pivot to the business lesson."
        }

        length_instructions = {
            "Short":
            "Keep it under 3 short paragraphs. Very concise and punchy.",
            "Medium":
            "Write a standard 4-5 paragraph post.",
            "Long":
            "Write an in-depth, long-form post with bullet points and deep insights."
        }

        prompt = (
            f"You are a Top-Tier LinkedIn Ghostwriter. Write a post about: '{request.topic}'.\n"
            f"Target Audience: {request.target_audience}\n"
            f"Tone: {request.tone}\n\n"
            f"RULES:\n"
            f"1. {framework_instructions.get(request.framework, 'Write normally.')}\n"
            f"2. {length_instructions.get(request.length, 'Keep it medium length.')}\n"
            f"3. Start with a scroll-stopping 1-line hook.\n"
            f"4. Format with lots of white space (1-2 sentences per paragraph max).\n"
            f"5. End with a question to drive comments, followed by 3-5 relevant hashtags."
        )

        chat_completion = client.chat.completions.create(
            messages=[{
                "role":
                "system",
                "content":
                "You are an expert LinkedIn copywriter who creates viral, high-converting posts."
            }, {
                "role": "user",
                "content": prompt
            }],
            # If you want to try Groq's Deepseek, change this to: "deepseek-r1-distill-llama-70b"
            model="llama-3.3-70b-versatile",
            temperature=0.75,
            max_tokens=800,
        )

        post_content = chat_completion.choices[0].message.content

        # Strip out deepseek thinking tags if you ever switch to Deepseek
        if "</think>" in post_content:
            post_content = post_content.split("</think>")[-1].strip()

        return {"success": True, "post": post_content}

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    # This starts the server on port 8080 so Replit can show it
    uvicorn.run(app, host="0.0.0.0", port=8080)
