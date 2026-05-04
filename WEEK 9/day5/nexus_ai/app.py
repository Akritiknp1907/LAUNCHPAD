import streamlit as st
import asyncio
import json
import re
import time
import os
import autogen
import logging
from datetime import datetime

st.set_page_config(
    page_title="Nexus AI | Advanced Multi-Agent OS",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=Outfit:wght@300;500;700&display=swap');
        
        :root {
            --primary: #6366f1;
            --secondary: #a855f7;
            --bg: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
        }

        .main {
            background-color: var(--bg);
            font-family: 'Inter', sans-serif;
        }

        h1, h2, h3 {
            font-family: 'Outfit', sans-serif;
            background: linear-gradient(90deg, #818cf8, #c084fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .stChatMessage {
            border-radius: 15px;
            padding: 15px;
            margin-bottom: 20px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
        }

        .user-message {
            background: rgba(99, 102, 241, 0.1) !important;
        }

        .assistant-message {
            background: var(--card-bg) !important;
        }

        /* Sidebar Glassmorphism */
        section[data-testid="stSidebar"] {
            background-color: rgba(15, 23, 42, 0.9);
            backdrop-filter: blur(20px);
            border-right: 1px solid rgba(255, 255, 255, 0.1);
        }

        /* Status Indicator */
        .status-card {
            background: rgba(255, 255, 255, 0.05);
            border-left: 4px solid var(--primary);
            padding: 10px;
            margin: 5px 0;
            border-radius: 4px;
            font-size: 0.9rem;
        }

        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #0f172a;
        }
        ::-webkit-scrollbar-thumb {
            background: #334155;
            border-radius: 10px;
        }
    </style>
""", unsafe_allow_html=True)


try:
    from memory.session_memory import MemoryManager
    from memory.vector_store import VectorMemory
    from agents.orchestrator import orchestrator_agent
    from agents.planner import planner_agent
    from agents.workers import researcher_agent, coder_agent, analyst_agent
    from agents.critics import critic_agent, optimizer_agent, validator_agent, reporter_agent
    from tools.file_agent import read_file, write_file, list_files
    from tools.db_agent import run_sql_query, get_schema
    from tools.code_executor import execute_python_code
    from main import extract_json, summarize_fact, run_worker
except ImportError as e:
    st.error(f"Dependencies could not be loaded. Error: {e}")
    st.stop()


if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_output" not in st.session_state:
    st.session_state.last_output = ""

if "system_initialized" not in st.session_state:
    st.session_state.memory_manager = MemoryManager("memory/long_term.db")
    st.session_state.vector_store = VectorMemory()
    
    st.session_state.user_proxy = autogen.UserProxyAgent(
        name="User",
        human_input_mode="NEVER",
        code_execution_config=False,
    )
    st.session_state.tool_proxy = autogen.UserProxyAgent(
        name="Tool_Proxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=10,
        code_execution_config=False,
        is_termination_msg=lambda x: not x.get("tool_calls") and not x.get("function_call"),
    )
    
    try:
        st.session_state.tool_proxy.register_for_execution(name="read_file")(read_file)
        st.session_state.tool_proxy.register_for_execution(name="write_file")(write_file)
        st.session_state.tool_proxy.register_for_execution(name="list_files")(list_files)
        st.session_state.tool_proxy.register_for_execution(name="run_sql_query")(run_sql_query)
        st.session_state.tool_proxy.register_for_execution(name="get_schema")(get_schema)
        st.session_state.tool_proxy.register_for_execution(name="execute_python_code")(execute_python_code)
    except Exception:
        pass
        
    st.session_state.system_initialized = True

with st.sidebar:
    st.image("https://img.icons8.com/isometric/512/artificial-intelligence.png", width=80)
    st.title("Nexus Admin")
    st.markdown("---")
    st.subheader("Active DAG Plan")

    plan_placeholder = st.empty()
    plan_placeholder.info("No active task.")

    st.markdown("---")
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.session_state.last_output = ""
        st.rerun()

# --- Main UI ---
st.title("Nexus AI")
st.caption("Advanced Multi-Agent Autonomous OS for Web, Code, and Data Analysis")


for msg in st.session_state.messages:
    role_class = "user-message" if msg["role"] == "user" else "assistant-message"
    with st.chat_message(msg["role"]):
        st.markdown(f'<div class="{role_class}">{msg["content"]}</div>', unsafe_allow_html=True)


async def generate_response(query):
    status_history = []
    def add_status(msg):
        status_history.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
        with st.sidebar:
            st.markdown(f'<div class="status-card">{msg}</div>', unsafe_allow_html=True)

    past_memories = st.session_state.vector_store.search_similar(query, k=1)
    memory_context = "\n".join([f"• {m['fact']}" for m in past_memories])
    add_status("Recovered Episodic Memory.")

    orch_prompt = f"""
        User Request: {query}

        Previous Output:
        {st.session_state.last_output}

        Past Context:
        {memory_context}

        Instructions:
        - If the current query refers to "it", "this", or previous output, use the Previous Output.
        - If the current query is unrelated, IGNORE the Previous Output completely.

        Now formulate a clear objective.
    """
    add_status("Orchestrator formulating objective...")
    orch_chat = await st.session_state.user_proxy.a_initiate_chat(
        recipient=orchestrator_agent,
        message=orch_prompt,
        max_turns=1,
        silent=True
    )
    refined_objective = orch_chat.summary

 
    add_status("Planner generating DAG execution plan...")
    plan_chat = await st.session_state.user_proxy.a_initiate_chat(
        recipient=planner_agent,
        message=refined_objective,
        max_turns=1,
        silent=True
    )
    
    try:
        raw_plan = extract_json(plan_chat.summary)
        tasks = json.loads(raw_plan)
    except Exception:
        tasks = {"researcher_task": "", "coder_task": "", "analyst_task": ""}

    q = query.lower()
    if any(word in q for word in ["it", "this", "previous", "above"]):
        if st.session_state.last_output:
            query = f"User Query: {query}\n\nContext (previous output):\n{st.session_state.last_output}\n\nResolve the query using the context above."
            add_status("Context resolved using last_output.")

    if "sample.db" in q or "database" in q or "sql" in q:
        tasks["coder_task"] = ""
        tasks["researcher_task"] = ""
        if not tasks.get("analyst_task"): tasks["analyst_task"] = query
    elif "code" in q or "python" in q or "script" in q or "function" in q or "algorithm" in q:
        tasks["researcher_task"] = ""
        tasks["analyst_task"] = ""
        if not tasks.get("coder_task"): tasks["coder_task"] = query
    elif ".csv" in q or ".txt" in q or "file" in q or "summarize" in q or "read" in q or "append" in q or "write" in q or "strategy" in q or "design" in q or "architecture" in q or "explain" in q or "plan" in q:
        tasks["analyst_task"] = ""
        tasks["coder_task"] = ""
        tasks["researcher_task"] = query
    else:
        if not any(tasks.values()):
            tasks["researcher_task"] = query

    plan_markdown = ""
    for k, v in tasks.items():
        if v: plan_markdown += f"- **{k.replace('_task','').title()}**: {v[:50]}...\n"
    plan_placeholder.markdown(plan_markdown if plan_markdown else "No tasks assigned.")

    add_status("Workers dispatching tasks...")
    coroutines = []
    if tasks.get("researcher_task"):
        coroutines.append(run_worker(st.session_state.tool_proxy, researcher_agent, tasks["researcher_task"], "Researcher"))
    if tasks.get("coder_task"):
        coroutines.append(run_worker(st.session_state.tool_proxy, coder_agent, tasks["coder_task"], "Coder"))
    if tasks.get("analyst_task"):
        coroutines.append(run_worker(st.session_state.tool_proxy, analyst_agent, tasks["analyst_task"], "Analyst"))
    
    worker_results = await asyncio.gather(*coroutines)
    aggregated_draft = "\n\n".join(worker_results)

    add_status("Critic reviewing output...")
    critic_chat = await st.session_state.user_proxy.a_initiate_chat(
        recipient=critic_agent,
        message=f"Please review the following draft logic:\n\n{aggregated_draft}",
        max_turns=1,
        silent=True
    )
    
    add_status("Optimizer refining draft...")
    opt_chat = await st.session_state.user_proxy.a_initiate_chat(
        recipient=optimizer_agent,
        message=f"Original Draft:\n{aggregated_draft}\n\nCritic Feedback:\n{critic_chat.summary}\n\nApply the feedback and rewrite the data natively.",
        max_turns=1,
        silent=True
    )

    add_status("Validator checking constraints...")
    val_chat = await st.session_state.user_proxy.a_initiate_chat(
        recipient=validator_agent,
        message=f"Guarantee instructions were met. Validated Output:\n{opt_chat.summary}",
        max_turns=1,
        silent=True
    )

    add_status("Reporter generating final output...")
    if tasks.get("coder_task"):
        reporter_prompt = (
            f"Format the final report beautifully in Markdown.\n"
            f"CRITICAL DOCUMENTATION REQUIREMENTS:\n"
            f"1. You MUST explicitly state what the original User Query was: '{query}'\n"
            f"2. You MUST provide a clear summary explaining how the code works and what it does.\n"
            f"3. You MUST provide concrete Input and Output examples showing how to use the code.\n"
            f"4. You MUST include the complete Python code written wrapped in ```python ... ``` blocks.\n"
            f"5. DO NOT include the Critic/Validator's lengthy grading rubric or metadata. Just add a simple 1 or 2 sentence summary of the Validation Result at the very end.\n\n"
        )
    elif tasks.get("analyst_task"):
        reporter_prompt = (
            f"Format the final report beautifully in Markdown.\n"
            f"CRITICAL DOCUMENTATION REQUIREMENTS:\n"
            f"1. State the original User Query: '{query}'\n"
            f"2. You MUST provide the generated SQL query wrapped cleanly in ```sql ... ``` blocks.\n"
            f"3. You MUST explicitly state the EXACT raw numerical or textual answer retrieved from the database. DO NOT write a vague summary, and DO NOT hallucinate features. Read the raw data provided below and print the final value.\n"
            f"4. DO NOT write or include any Python code snippet blocks.\n"
            f"5. DO NOT include the Critic/Validator's lengthy grading rubric. Add a simple 1 or 2 sentence summary of the Validation Result at the very end.\n\n"
            f"--- RAW DATABASE OUTPUT FROM ANALYST ---\n{aggregated_draft}\n----------------------------------------\n\n"
        )
    else:
        reporter_prompt = (
            f"Format the final report beautifully in Markdown.\n"
            f"CRITICAL DOCUMENTATION REQUIREMENTS:\n"
            f"1. State the original User Query: '{query}'\n"
            f"2. You MUST write EXACTLY the facts and data points found in the RAW OUTPUT below. \n"
            f"3. DO NOT ADD ANY NEW INFORMATION.\n"
            f"4. DO NOT write or include any Python code snippet blocks or SQL blocks. Just format the exact final summary clearly.\n"
            f"5. DO NOT include the Critic/Validator's lengthy grading rubric. Add a simple 1 or 2 sentence summary of the Validation Result at the very end.\n\n"
            f"--- RAW FILE OUTPUT FROM RESEARCHER ---\n{aggregated_draft}\n----------------------------------------\n\n"
        )

    rep_chat = await st.session_state.user_proxy.a_initiate_chat(
        recipient=reporter_agent,
        message=reporter_prompt,
        max_turns=1,
        silent=True
    )
    
    final_output = rep_chat.summary
    st.session_state.last_output = final_output
    
    st.session_state.memory_manager.add_message("user", query)
    st.session_state.memory_manager.add_message("assistant", final_output)
    fact = summarize_fact(query, final_output)
    if fact:
        st.session_state.vector_store.insert_fact(fact)
        add_status(f"Fact embedded in FAISS: {fact[:30]}...")

    if tasks.get("coder_task"):
        try:
            search_target = final_output + "\n\n" + aggregated_draft
            python_matches = re.findall(r'```python\s*(.*?)\s*```', search_target, re.DOTALL)
            if python_matches:
                timestamp = int(time.time())
                code_content = "\n\n".join(python_matches)
                explanation_only = re.sub(r'```python\s*.*?\s*```', '[Code snippet relocated to the .py file]', final_output, flags=re.DOTALL)
                
                with open(f"nexus_code_{timestamp}.py", "w", encoding="utf-8") as f:
                    f.write(code_content)
                with open(f"nexus_explanation_{timestamp}.md", "w", encoding="utf-8") as f:
                    f.write(explanation_only.strip())
                add_status(f"Saved artifacts to nexus_code_{timestamp}.py")
        except Exception as e:
            add_status(f"Error saving files: {e}")

    return final_output


query = st.chat_input("Command Nexus AI...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(f'<div class="user-message">{query}</div>', unsafe_allow_html=True)
        
    with st.chat_message("assistant"):
        with st.spinner("Processing query across Multi-Agent Nexus..."):
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(generate_response(query))
            except Exception as e:
                result = f" **System Error:** {str(e)}"
                st.error(result)
            
        st.markdown(f'<div class="assistant-message">{result}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": result})
