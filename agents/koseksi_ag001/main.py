import ollama

from tools import load_notes, search_notes, add_note

import re

# LOCAL LLM Integration
MODEL = 'qwen3:1.7b'

# 2. Agent instructions
SYSTEM_PROMPT = """
You are Agent 001, a Personal Knowledge Assistant.

Your responsibilities:

1. Help users manage personal information.
2. Save information when users ask you to remember something.
3. Retrieve information when users ask about their saved notes.
4. Answer general questions normally.
5. Never claim information was saved unless the save tool succeeded.
6. Never invent information from saved notes.

Available tools:
- add_note
- search_notes

Use the appropriate tools whenever required.

Important accuracy rules:

1. Never invent information.
2. Treat saved notes as personal information, not verified external facts.
3. You do not have access to live internet or current databases.
4. For current or location-specific information that you cannot verify,
   clearly tell the user that verification is needed.
5. Never fabricate travel destinations, prices, schedules or weather.
"""

# 3. Define tools available to the LLM
tools = [

    {
        "type": "function",
        "function": {
            "name": "add_note",
            "description": "Save information into the user's knowledge base.",
            "parameters": {
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "Information to save"
                    }
                },
                "required": ["content"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "search_notes",
            "description": "Search previously saved information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Keyword to search"
                    }
                },
                "required": ["query"]
            }
        }
    }
]


# # 4. Python tool registry
available_tools = {
    "add_note": add_note,
    "search_notes": search_notes
}


# 5 Agent execution loop

def run_agent(user_input):
    search_query =  extract_search_query(user_input)

    if search_query:

        print("\nExecuting tool: search_notes")

        result = search_notes(search_query)
        print("Tool result", result)

        # Ask LLM to explain the retrieved results
        response = ollama.chat(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are a Personal Knowledge Assistant.

                    Answer using only the supplied search results.

                    Do not invent saved notes or information.

                    If no matching notes were found,
                    clearly tell the user.
                    """
                },
                {
                    "role": "user",
                    "content": f"""
                    User question: {user_input}

                    Search keyword: {search_query}

                    Retrieved notes: {result}
                    """
                }
            ],
            options={
                "num_ctx": 2048
            }
        )

        return response.message.content

    messages =[
        {
            "role" : "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role":"user",
            "content": user_input
        }
    ]

    # Allow multiple tool interactions
    # for step in range(5):
    # Step A: Send user request to LLM
    response =  ollama.chat(
        model = MODEL,
        messages = messages,
        tools = tools,
        options={
            "num_ctx": 2048
        }
    )
    tool_calls = response.message.tool_calls or []

    # Step B: If no tool is required, return the answer
    if not tool_calls:
        return response.message.content
    
    # store LLM response
    # Step C: Append assistant tool-call message
    messages.append(response.message)

    # execute requested tools
    # Step D: Execute requested tools
    for tool_call in tool_calls:

        tool_name = tool_call.function.name
        arguments = tool_call.function.arguments

        print(f"\n Executing tool: {tool_name}");

        function_to_execute =  available_tools.get(tool_name)

        if function_to_execute is None:
            result = f"Unknown tool: {tool_name}"

        else:
            try:
                result = function_to_execute(**arguments)
            except Exception as error:
                result =  f"Tool execution failed: {error}"

        print("Tool result:", result)

        # send tool results back to LLM
        # Step E: Send tool output back to LLM
        messages.append({
            "role" : "tool",
            "tool_name": tool_name,
            "content" : str(result)
        })

    
    # Step 6: Ask LLM to generate final response
    final_response = ollama.chat(
        model=MODEL,
        messages=messages,
        options={
            "num_ctx": 2048
        }
    )

    return final_response.message.content


def extract_search_query(user_input: str):

    patterns=[
        r"search\s+(?:my\s+)?notes?\s+(?:for|about)\s+(.+)",
        r"search\s+for\s+(.+)",
        r"find\s+(?:my\s+)?notes?\s+(?:for|about)\s+(.+)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            user_input,
            re.IGNORECASE
        )

        if match:
            query = match.group(1).strip().strip("\"'")

            query = re.sub(
                r"^(my|the|a|an)\s+",
                "",
                query,
                flags=re.IGNORECASE
            )

            return query

    return None


# 6. Application Entry point 
if __name__ == "__main__":

    print("\n========================================")
    print(" Agent 001 - Personal Knowledge Assistant")
    print("========================================")

    while True:
        user_input = input("\n > You: ")

        if user_input.strip().lower() == "exit" or user_input.strip().lower() == "e" :
            print("Agent is shutting down")
            break

        if not user_input.strip():
            continue

        try:
            answer = run_agent(user_input)
            print("\n > Agent: ", answer)

        except Exception as error:
            print("\nError", error)
