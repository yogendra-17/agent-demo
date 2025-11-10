# Alarm Scheduling Agent

A simple alarm scheduling system built with LangChain and LangGraph. You can talk to it in plain English to schedule alarms, and it'll remind you when the time comes.

## What it does

The agent understands natural language commands to schedule alarms. It keeps track of all your alarms in memory and checks every minute to see if any are due. When an alarm time hits, it'll notify you.

## Setup

First, make sure you have Python 3.13+ installed. Then:

1. Clone the repo and navigate to it
2. Create a virtual environment (if you haven't already):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## API Key Configuration

You'll need a Google API key to use the Gemini model. Get one from [Google AI Studio](https://ai.google.dev/tutorials/setup).

Set it as an environment variable:

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

To make it permanent, add it to your shell config file (`~/.zshrc` or `~/.bashrc`):

```bash
echo 'export GOOGLE_API_KEY="your-api-key-here"' >> ~/.zshrc
source ~/.zshrc
```


## Running it

Just run:

```bash
python alarm_agent.py
```

Then type your commands. For example:

```
You: schedule an alarm at 6
Agent: ✅ Alarm scheduled for 06:00 IST. I'll remind you at that time!

You: list alarms
Agent: [
  {
    "hour": 6,
    "minute": 0
  }
]

You: schedule an alarm at 18:30
Agent: ✅ Alarm scheduled for 18:30 IST. I'll remind you at that time!

You: cancel alarm at 6
Agent: ✅ Alarm at 06:00 IST has been cancelled.
```

When an alarm triggers, you'll see:
```
🔔 ALARM: It's 18:30 IST! Time to wake up!
```

Type `quit` or `exit` to stop the agent.

## How it works

The agent uses LangChain's `create_react_agent` to process natural language commands. It has three tools:

- `schedule_alarm`: Schedules an alarm at a specific time
- `list_alarms`: Lists all scheduled alarms
- `cancel_alarm`: Cancels a scheduled alarm

A background thread runs every minute checking if any alarms are due. When it finds one, it prints the alarm message.

The agent's conversation memory is handled by LangGraph's `MemorySaver`, so it remembers the context of your conversation.

## Notes

- Alarms are stored in memory (not persisted to disk)
- Default timezone is IST (Asia/Kolkata) - you can change this in the code
- The alarm checker runs as a daemon thread in the background
- Currently uses the `gemini-2.0-flash` model

## Requirements

See `requirements.txt` for the full list. Main dependencies:
- langchain
- langchain-google-genai
- langgraph
