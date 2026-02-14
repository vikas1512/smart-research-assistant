import streamlit as st
import re
import json
import os
import logging
from groq import Groq
from tavily import TavilyClient
from dotenv import load_dotenv
from typing import List, Tuple, Dict, Any

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    filename='smart_research_v2.log',
                    filemode='a')
logger = logging.getLogger(__name__)

# Configurable parameters
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
MODEL_NAME = "llama-3.1-8b-instant"

# Initialize Groq client
try:
    groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
except Exception as e:
    groq_client = None
    logger.error(f"Failed to initialize Groq client: {e}")

# Initialize Tavily client
try:
    tavily_client = TavilyClient(api_key=TAVILY_API_KEY) if TAVILY_API_KEY else None
except Exception as e:
    tavily_client = None
    logger.error(f"Failed to initialize Tavily client: {e}")

SYSTEM_PROMPT = """
You are a research planning expert. Your task is to break down complex research topics into focused sub-questions.
Return ONLY valid JSON EXACTLY in this format and nothing else:
{
  "sub_questions": [
    "What is X?",
    "How does X work?", 
    "Why is X important?",
    "What are the key benefits/challenges of X?",
    "What is the current state/future of X?"
  ]
}
Generate 3-5 specific, research-focused questions that would help someone understand the topic comprehensively.
No extra commentary, markdown, or explanation.
"""
#Using LLM to generate actionable sub-questions.
@st.cache_data(show_spinner=False)
def cached_generate_sub_questions(topic: str) -> Tuple[List[str], str]:
    if not groq_client:
        return [], "Error: Groq API key not configured"
    #Makes the API call to the Groq LLM.
    try:
        completion = groq_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Research topic: {topic}"}
            ],
            max_tokens=500,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        raw_output = completion.choices[0].message.content
        match = re.search(r"\{.*?\}", raw_output, re.DOTALL)
        if not match:
            logger.error("No JSON found in model output")
            return [], raw_output
        json_text = match.group(0) #This is the purified JSON string ready for parsing.
        #Converts the JSON string into a Python data structure 
        try:
            data = json.loads(json_text)
            return data.get("sub_questions", []), raw_output
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return [], raw_output
    except Exception as e:
        logger.error(f"Error generating sub-questions: {e}")
        return [], ""
# To perform web searches for each sub-question and gather the answers and sources.
@st.cache_data(show_spinner=False, ttl=3600)  # Cache for 1 hour only
def cached_research_sub_questions(questions: List[str]) -> List[Dict[str, Any]]:
    results = []
    if not tavily_client:
        error = {"answer": "Tavily API key not configured.", "sources": []}
        return [error] * len(questions)
    #Loops through each question in the input list and makes a synchronous call to the Tavily API.
    for question in questions:
        try:
            logger.info(f"Making Tavily API call for question: {question}")
            response = tavily_client.search(query=question)
            # Debug line to see backend output
            print("Tavily API Response:", response)
            logger.debug(f"Tavily API raw response: {response}")
            logger.info(f"Tavily API call successful for question: {question}")
            
            # Handle Tavily response format (dict with 'results' array)
            if isinstance(response, dict):
                # Get the direct answer or combine content from results
                direct_answer = response.get("answer", "")
                search_results = response.get("results", [])
                
                if direct_answer:
                    # Use the direct answer if available
                    combined_answer = direct_answer
                elif search_results:
                    # Combine content from search results
                    combined_answer = "\n\n".join(
                        f"• {res.get('content', res.get('title', 'No content'))}"
                        for res in search_results[:3]  # Use top 3 results
                        if res.get('content') or res.get('title')
                    ).strip() or "No answer found."
                else:
                    combined_answer = "No answer found."
                
                # Extract sources
                sources = [
                    {"title": res.get("title", "No Title"), "url": res.get("url", "#")}
                    for res in search_results
                ]
                
                results.append({"answer": combined_answer, "sources": sources})
                logger.info(f"Processed {len(sources)} sources for question: {question}")
                
            else:
                # Fallback for unexpected response format
                logger.warning(f"Unexpected response format: {type(response)}")
                results.append({"answer": "Unexpected response format", "sources": []})
        #Catches any exceptions that occur during a single Tavily search.
        except Exception as e:
            error_result = {
                "answer": f"Error researching question: {e}",
                "sources": [],
                "query": question
            }
            results.append(error_result)
            logger.error(f"Error researching question '{question}': {e}")
    return results
#To instruct the LLM to combine all gathered information into a coherent conclusion about the main topic.
@st.cache_data(show_spinner=False)
def cached_synthesize_conclusion(sub_questions: List[str], research_results: List[Dict[str, Any]], topic: str) -> str:
    if not groq_client:
        return "Error: Groq API key not configured for synthesis"
    synthesis_prompt = f"""
You are a research assistant. Based on the following research questions and their corresponding search results,
write a comprehensive and well-structured conclusion about "{topic}".
Your conclusion should:
1. Synthesize and summarize information from all sources
2. Be informative and factual
3. Address the main aspects of the topic
4. Be concise but comprehensive (2-3 paragraphs)
Research Data:
"""
    # Provides the LLM with all the raw research data it needs to perform the synthesis.
    for i, (question, result) in enumerate(zip(sub_questions, research_results)):
        synthesis_prompt += f"""
Question {i+1}: {question}
Search Results: {result.get('answer', 'No answer found')}
---
"""
    synthesis_prompt += f"\nWrite a comprehensive summary and conclusion about {topic} based on this research:"
    ##Makes the API call to Groq to generate the summarization & conclusion.
    try:
        completion = groq_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a helpful research synthesizer who creates comprehensive conclusions from research data."},
                {"role": "user", "content": synthesis_prompt}
            ],
            max_tokens=800,
            temperature=0.4
        )
        return completion.choices[0].message.content
    except Exception as e:
        logger.error(f"Failed to generate conclusion: {e}")
        return "Failed to generate conclusion due to API error."
#To take the initially synthesized conclusion and improve its conciseness, structure, and engagement.
@st.cache_data(show_spinner=False)
def refine_conclusion(initial_conclusion: str, topic: str) -> str:
    if not groq_client:
        return initial_conclusion
    refine_prompt = f"""
You are an expert editor. Refine the following conclusion about "{topic}" to make it:
1. More concise and focused
2. Better structured
3. More engaging to read
4. Factually accurate
Keep all important information but improve clarity and flow.
Original conclusion:
{initial_conclusion}
"""
    #Makes the API call to Groq to get the refined conclusion.
    try:
        completion = groq_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "You are a professional editor who improves research conclusions."},
                {"role": "user", "content": refine_prompt}
            ],
            max_tokens=600,
            temperature=0.3
        )
        return completion.choices[0].message.content
    except Exception as e:
        logger.error(f"Failed to refine conclusion: {e}")
        return initial_conclusion

# Streamlit app interface
st.set_page_config(
    page_title="Smart Research Assistant v2.0",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Smart Research Assistant v2.0")
st.markdown("*Powered by Groq LLM (Llama 3.1-8B) + Tavily Search*")

with st.sidebar:
    st.header(" What's New in v2.0")
    st.markdown("""
    **Free & Open Source Stack:**
    - 🚀  **Groq API**: Lightning-fast, free LLM inference
    - 🔍**Tavily Search**: Reliable and fast
    - **Llama 3.1-8B**: Fast and reliable reasoning
    -  **Better Performance**: Improved speed and robustness
    """)

    st.header("📊 Usage Stats")
    if 'research_count' not in st.session_state:
        st.session_state.research_count = 0
    st.metric("Research Queries", st.session_state.research_count)
    
    st.header("🔧 Debug Tools")
    if st.button("Clear Cache"):
        st.cache_data.clear()
        st.success("Cache cleared! Next search will be fresh.")
        
    # Show API status
    st.header(" API Status")
    groq_status = " ✅Connected" if groq_client else " ❌Not configured"
    tavily_status = " ✅Connected" if tavily_client else " ❌Not configured"
    st.write(f"**Groq:** {groq_status}")
    st.write(f"**Tavily:** {tavily_status}")

col1, col2 = st.columns([2, 1])

with col1:
    topic = st.text_input(
        " Enter your research topic:",
        placeholder="E.g., Quantum computing applications, renewable energy, climate change impacts"
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    research_button = st.button(" 🚀Start Research", type="primary", use_container_width=True)

if research_button:
    if not topic or not topic.strip():
        st.warning("Please enter a research topic.")
    else:
        st.session_state.research_count += 1

        progress = st.progress(0)
        status = st.empty()

        # Step 1: Generate sub-questions
        status.text(" 🧠Generating research questions...")
        progress.progress(20)
        sub_questions, raw_output = cached_generate_sub_questions(topic)

        if not sub_questions:
            st.error("Failed to generate research questions.")
            st.expander("Debug: Raw Output").text(raw_output)
        else:
            st.subheader(" 🔍Research Questions")
            for i, question in enumerate(sub_questions, 1):
                st.write(f"**{i}.** {question}")

            # Step 2: Research each question
            status.text(" 🔍Researching questions using Tavily...")
            progress.progress(50)
            research_results = cached_research_sub_questions(sub_questions)

            # Step 3: Display research results
            status.text(" Analyzing research results...")
            progress.progress(70)
            st.subheader(" Research Findings")

            tabs = st.tabs([f"Q{i+1}" for i in range(len(sub_questions))])
            for i, (tab, question, result) in enumerate(zip(tabs, sub_questions, research_results)):
                with tab:
                    st.markdown(f"**Question:** {question}")
                    st.markdown("**Answer:**")
                    st.write(result.get("answer", "No answer found."))
                    st.markdown("**Sources:**")
                    sources = result.get("sources", [])
                    if sources:
                        for source in sources:
                            title = source.get("title", "No Title")
                            url = source.get("url", "#")
                            st.markdown(f"- [{title}]({url})")
                    else:
                        st.write("No sources available.")

            # Step 4: Synthesize conclusion
            status.text(" Synthesizing conclusion...")
            progress.progress(90)
            conclusion = cached_synthesize_conclusion(sub_questions, research_results, topic)

            st.subheader("Summarize & Synthesis Conclusion")
            st.write(conclusion)

            # Step 5: Refine conclusion
            status.text(" Refining conclusion...")
            progress.progress(95)
            refined_conclusion = refine_conclusion(conclusion, topic)

            st.subheader(" Refined Conclusion")
            st.write(refined_conclusion)

            progress.progress(100)
            status.text(" ✅ Research complete.")



