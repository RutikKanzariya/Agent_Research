from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq

from tools import web_search,scrape_url
import os
from dotenv import load_dotenv

load_dotenv()

# llm = ChatGoogleGenerativeAI(
#     model = "gemini-2.5-pro",
#     google_api_key = os.getenv("GOOGLE_API_KEY"),
#     temperature=0
# )
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
    max_retries=2,
)

# First Agent

def build_search_agent():
    return create_agent(
        model = llm,
        tools= [web_search],
    )


# 2nd Agent (reader Agent)
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
    )

# Writer Chain (LCEL ->Langchain Expression Language)
writer_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert research writer. Produce polished, well-structured research reports in clean Markdown. "
            "Use clear headings, bullet points, and tables when helpful. Do not include preamble or meta commentary.",
        ),
        (
            "human",
            """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Output requirements (strict):
- Return ONLY valid Markdown (no code fences around the whole report).
- Start with: # <Report Title>
- Include these sections in this order:
  ## 1. Introduction
  ## 2. Key Findings
  ## 3. Practical Implications / Applications
  ## 4. Challenges and Limitations
  ## 5. Conclusion
  ## 6. Sources
- In Key Findings, include at least 3 well-explained points and use a Markdown table where it improves clarity.
- Use concise paragraphs and bullet points; avoid raw/unformatted text blocks.
- Be factual, professional, and easy to scan.
- In Sources, list all URLs found in the research as a numbered list.""",
        ),
    ]
)

writer_chain = writer_prompt | llm | StrOutputParser()

# Critic Chain
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

    Report:
        {report}

    Respond in this exact format:

    Score: X/10

    Strengths:
    - ...
    - ...

    Areas to Improve:
    - ...
    - ...

    One line verdict:
    ..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()
