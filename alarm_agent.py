"""
Alarm scheduling agent using LangChain and LangGraph.

Uses Google's Gemini API for natural language understanding and keeps
conversation memory with LangGraph's MemorySaver.
"""

import time
import json
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Dict, Any, List, TypedDict
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver

from langchain_google_genai import ChatGoogleGenerativeAI

IST = ZoneInfo("Asia/Kolkata")

# In-memory storage for alarms
alarms_storage: List[Dict[str, Any]] = []


@tool
def schedule_alarm(hour: int, minute: int = 0) -> str:
    """Schedule an alarm at a specific time.
    
    Args:
        hour: Hour in 24-hour format (0-23)
        minute: Minute (0-59), defaults to 0
    """
    alarm_id = f"alarm_{hour:02d}_{minute:02d}"
    alarm = {
        "id": alarm_id,
        "hour": hour,
        "minute": minute,
        "tz": "Asia/Kolkata",
        "scheduled_at": datetime.now(IST).isoformat(),
        "triggered": False
    }
    
    # Remove existing alarm with same time if any
    alarms_storage[:] = [a for a in alarms_storage if not (a["hour"] == hour and a["minute"] == minute)]
    alarms_storage.append(alarm)
    
    return f"✅ Alarm scheduled for {hour:02d}:{minute:02d} IST. I'll remind you at that time!"


@tool
def list_alarms() -> str:
    """List all scheduled alarms."""
    if not alarms_storage:
        return "No alarms scheduled."
    return json.dumps([{"hour": a["hour"], "minute": a["minute"]} for a in alarms_storage], indent=2)


@tool
def cancel_alarm(hour: int, minute: int = 0) -> str:
    """Cancel a scheduled alarm.
    
    Args:
        hour: Hour in 24-hour format (0-23)
        minute: Minute (0-59), defaults to 0
    """
    before_count = len(alarms_storage)
    alarms_storage[:] = [a for a in alarms_storage if not (a["hour"] == hour and a["minute"] == minute)]
    after_count = len(alarms_storage)
    
    if before_count > after_count:
        return f"✅ Alarm at {hour:02d}:{minute:02d} IST has been cancelled."
    else:
        return f"❌ No alarm found at {hour:02d}:{minute:02d} IST."


def check_and_trigger_alarms():
    """Check alarms every minute and trigger if due."""
    now = datetime.now(IST)
    triggered = []
    
    for alarm in alarms_storage:
        if alarm["triggered"]:
            continue
            
        if now.hour == alarm["hour"] and now.minute == alarm["minute"]:
            print(f"\n🔔 ALARM: It's {alarm['hour']:02d}:{alarm['minute']:02d} IST! Time to wake up!")
            alarm["triggered"] = True
            triggered.append(alarm["id"])
    
    return triggered


def create_agent_with_memory(model):
    """Create agent with memory checkpointing."""
    tools = [schedule_alarm, list_alarms, cancel_alarm]
    memory = MemorySaver()
    agent = create_agent(model, tools, checkpointer=memory)
    return agent, memory


def main():
    """Run the alarm agent."""
    import os
    import threading
    
    print("=" * 60)
    print("Alarm Scheduling Agent")
    print("=" * 60)
    print("\nExample: schedule an alarm at 6")
    print("Type 'quit' to exit\n")
    
    if not os.getenv("GOOGLE_API_KEY"):
        print("ERROR: GOOGLE_API_KEY not set!")
        print("Set it with: export GOOGLE_API_KEY='your-key'")
        print("Get key from: https://ai.google.dev/tutorials/setup")
        return
    
    model = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        temperature=0,
        max_retries=2,
    )
    
    agent, memory = create_agent_with_memory(model)
    config = {"configurable": {"thread_id": "alarm_thread_1"}}
    
    def alarm_checker():
        while True:
            check_and_trigger_alarms()
            time.sleep(60)
    
    threading.Thread(target=alarm_checker, daemon=True).start()
    
    print("Agent ready!\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ["quit", "exit", "q"]:
                print("\nGoodbye!")
                break
            
            if not user_input:
                continue
            
            response = agent.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config=config
            )
            
            if "messages" in response:
                last_message = response["messages"][-1]
                if hasattr(last_message, "content"):
                    print(f"Agent: {last_message.content}\n")
                else:
                    print(f"Agent: {last_message}\n")
            else:
                print(f"Agent: {response}\n")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()

