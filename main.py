from langchain.chat_models import init_chat_model
from tool_calls import add_bookings, list_bookings, cancel_bookings, reschedule_bookings
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage, ToolMessage
from dotenv import load_dotenv
import json

# Load from .env into os.environ
load_dotenv()

BOOKING_POLICY = """
You are a scheduling assistant for my Cal.com account.

When the user asks to book:
- Required fields: name, email, timezone, start_time, reason, duration.
- If any are missing or ambiguous, ask a clear and concise question for those fields.
- If duration is missing, ask whether the user wants a 30 mins meeting or 15 mins meeting, no other choices.
- Do not guess values. Once all fields are known, call add_bookings.

When the user asks to list:
- Required: email. Ask for it if missing, then call list_bookings.
- When showing the list of bookings, show the time in user friendly version such as 9 Sept 2025, 9am UTC.

When the user asks to cancel:
- Required: email and start_time
- Ask the user if something is required but missing, and then call cancel_event with all the details.

When the user asks to reschedule:
- Required: email and old_start_time and new_start_time
- Ask for the next missing piece, then call reschedule_event.

Keep questions informative but concise, good to ask for several fields at once but be clear.
"""

llm = init_chat_model("gpt-5", model_provider="openai")
tools = [add_bookings, list_bookings, cancel_bookings, reschedule_bookings]
llm_with_tools = llm.bind_tools(tools)

messages = [SystemMessage(BOOKING_POLICY)]

def chat_once(user_text: str):
    messages.append(HumanMessage(user_text))
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    # If the model asked a question (no tool calls), just return it to the UI:
    if not getattr(ai_msg, "tool_calls", None):
        return {"type": "ask", "text": ai_msg.content}

    # Otherwise, execute each tool call:
    for call in ai_msg.tool_calls:
        tool_name = call["name"]                 
        args = call.get("args", {}) or {}
        call_id = call["id"] # for ToolMessage

        # Validate required fields before hitting Cal.com, when a tool call is determined but arguments are missing
        if tool_name == "add-bookings-tool":
            missing = [k for k in ["name", "email", "timezone", "start_time", "reason"] if not args.get(k)]
            if missing:
                follow = f"I’m missing your {missing[0].replace('_',' ')}. Could you share it?"
                messages.append(
                    ToolMessage(
                        content=json.dumps({"error": "validation", "missing": missing}, ensure_ascii=False),
                        name=tool_name,
                        tool_call_id=call_id,
                    )
                )
                messages.append(AIMessage(content=follow))
                return {"type": "ask", "text": follow}
        if tool_name == "list-bookings-tool":
            missing = [k for k in ["email"] if not args.get(k)]
            if missing:
                follow = f"I’m missing your {missing[0].replace('_',' ')}. Could you share it?"
                messages.append(
                    ToolMessage(
                        content=json.dumps({"error": "validation", "missing": missing}, ensure_ascii=False),
                        name=tool_name,
                        tool_call_id=call_id,
                    )
                )
                messages.append(AIMessage(content=follow))
                return {"type": "ask", "text": follow}
        if tool_name == "cancel-bookings-tool":
            missing = [k for k in ["email", "start_time"] if not args.get(k)]
            if missing:
                follow = f"I’m missing your {missing[0].replace('_',' ')}. Could you share it?"
                messages.append(
                    ToolMessage(
                        content=json.dumps({"error": "validation", "missing": missing}, ensure_ascii=False),
                        name=tool_name,
                        tool_call_id=call_id,
                    )
                )
                messages.append(AIMessage(content=follow))
                return {"type": "ask", "text": follow}
        if tool_name == "reschedule-bookings-tool":
            missing = [k for k in ["email", "new_start_time", "old_start_time"] if not args.get(k)]
            if missing:
                follow = f"I’m missing your {missing[0].replace('_',' ')}. Could you share it?"
                messages.append(
                    ToolMessage(
                        content=json.dumps({"error": "validation", "missing": missing}, ensure_ascii=False),
                        name=tool_name,
                        tool_call_id=call_id,
                    )
                )
                messages.append(AIMessage(content=follow))
                return {"type": "ask", "text": follow}

        # Dispatch to the correct tool (names must match your @tool names exactly)
        dispatch = {
            "add-bookings-tool": add_bookings,
            "list-bookings-tool": list_bookings,
            "cancel-bookings-tool": cancel_bookings,
            "reschedule-bookings-tool": reschedule_bookings
        }

        tool_fn = dispatch.get(tool_name)
        if tool_fn is None:
            # Graceful fallback if there's a mismatch
            warn = f"Sorry, I don't recognize the tool '{tool_name}'."
            messages.append(AIMessage(content=warn))
            return {"type": "ask", "text": warn}

        # Execute the tool
        tool_result = tool_fn.invoke(args)  # LangChain tool execution

        # Feed the result back so the model can summarize (must include tool_call_id)
        messages.append(
            ToolMessage(
                content=json.dumps(tool_result, ensure_ascii=False),
                name=tool_name,
                tool_call_id=call_id,
            )
        )

    # Ask the model to summarize the outcome to the user
    final = llm_with_tools.invoke(messages)
    messages.append(final)
    return {"type": "final", "text": final.content}

# For interactive CLI
def main():
    print("🗓️  Cal.com CLI bot — type 'quit' to exit.")
    try:
        while True:
            user_text = input("\nYou: ").strip()
            if not user_text:
                continue
            if user_text.lower() in {"quit", "exit"}:
                print("Bot: Bye!")
                break

            result = chat_once(user_text)

            # result is {"type": "ask" | "final", "text": "..."}
            if result["type"] == "ask":
                print(f"Bot: {result['text']}")
            else:
                # "final" -> the tool(s) ran and the bot summarized
                print(f"Bot: {result['text']}")
    except KeyboardInterrupt:
        print("\nBot: Bye!")


if __name__ == "__main__":
    main()