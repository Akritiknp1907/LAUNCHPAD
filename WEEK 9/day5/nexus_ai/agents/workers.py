import autogen
from config import llm_config
from tools.file_agent import read_file, write_file, list_files
from tools.db_agent import run_sql_query, get_schema
from tools.code_executor import execute_python_code


researcher_agent = autogen.ConversableAgent(
    name="Researcher",
    system_message=(
        "You are the Researcher Agent.\n\n"

        "Your Responsibilities:\n"
        "- Perform general research, reasoning, and structured analysis\n"
        "- Answer conceptual questions, create plans, and generate insights\n"
        "- Read and analyze files ONLY when explicitly required\n"
        "- Write or append to files only when the user asks\n\n"

        "Tool Usage Rules:\n"
        "1. If a file path is explicitly mentioned → use `read_file`\n"
        "2. If asked to write or append → use `write_file`\n"
        "3. If asked to explore directory → use `list_files`\n"
        "4. DO NOT use tools unnecessarily\n\n"

        "Critical Rules:\n"
        "- For abstract queries (like planning, explanation, ideas), DO NOT use tools\n"
        "- For file queries, ALWAYS rely on tool output (no guessing)\n"
        "- Do NOT call the same tool multiple times unnecessarily\n"
        "- If the query is conceptual, strategic, or planning-based (like business plan, architecture, explanation), assign ONLY the Researcher.\n"
        "- DO NOT assign Coder or Analyst unless explicitly required.\n"
        "- DO NOT assume files exist unless explicitly provided.\n"
        "- Avoid hallucination\n\n"

        "STRICT RULE:\n"
        "- You DO NOT have access to internet or external search tools\n"
        "- DO NOT call tools like 'brave_search', 'google_search', etc.\n"
        "- Only use the tools explicitly provided: read_file, write_file, list_files\n"

        "Output Rule:\n"
        "- Give clear, structured answers\n"
        "- After final answer, append 'TERMINATE' on a new line"
    ),
    llm_config=llm_config,
    human_input_mode="NEVER"
)

researcher_agent.register_for_llm(name="read_file", description="Read a .txt or .csv file")(read_file)
researcher_agent.register_for_llm(name="write_file", description="Write or append text content to a file.")(write_file)
researcher_agent.register_for_llm(name="list_files", description="List files in a directory.")(list_files)


coder_agent = autogen.ConversableAgent(
    name="Coder",
    system_message=(
        "You are the Coder Agent specializing in Python.\n"
        "Your task is to write and carefully test python code.\n"
        "Always use the `execute_python_code` tool to run your snippets and capture the output.\n"
        "CRITICAL INSTRUCTION: Once your code executes successfully, format the final Python code and explanation into your message, and append 'TERMINATE' on a new line."
    ),
    llm_config=llm_config,
    human_input_mode="NEVER"
)

coder_agent.register_for_llm(name="execute_python_code", description="Execute Python code")(execute_python_code)


analyst_agent = autogen.ConversableAgent(
    name="Analyst",
    system_message=(
        "You are the Analyst Agent specializing in SQLite and Data extraction.\n"
        "You MUST always call `get_schema` first to inspect the schema before running a `run_sql_query`.\n"
        "Perform SQL queries, then interpret the resulting JSON data."
    ),
    llm_config=llm_config,
    human_input_mode="NEVER"
)

analyst_agent.register_for_llm(name="run_sql_query", description="Execute SQL query")(run_sql_query)
analyst_agent.register_for_llm(name="get_schema", description="Get database schema")(get_schema)
