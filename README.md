# Azure OpenAI Foundry Endpoints Demo App

## 🚀 TLDR for Hackathon Participants

**New to LLM endpoints? Start here!**

1. **Setup** (2 min): `python -m venv .venv` → activate → `pip install -r requirements.txt` → Create `.env` with your `FOUNDRY_KEY`
2. **Run** (1 min): `python src/app.py` → Pick streaming mode → Chat!
3. **Learn**: This app shows you how to:
   - Connect to Azure OpenAI endpoints
   - Dynamically select models (cheap Nano vs powerful Mini/5)
   - Stream responses for real-time output
   - Build multi-turn conversations
4. **Copy this pattern** to your hackathon project for instant LLM integration!

The code is production-ready. Modify `src/clients.py` for your endpoint, `src/app.py` for your logic.

## Project Overview

This app showcases best practices for integrating multiple Azure OpenAI models (GPT-4.1 Nano, GPT-4.1 Mini, and GPT-5 Mini) with an intelligent system that automatically selects the most appropriate model based on conversation complexity.

### Key Features

- **Dynamic Model Selection**: Automatically chooses the best model based on conversation word count
- **Streaming Support**: Real-time response streaming for supported models
- **Multiple Models**: Works with GPT-4.1 Nano, GPT-4.1 Mini, and GPT-5 Mini
- **Response Timing**: Displays response time and model information for each assistant message
- **Poetry Responses**: All responses formatted as JSON-embedded poetry
- **Conversation History**: Maintains full conversation context for intelligent responses

## Project Structure

```txt
.
├── README.md                           # This file
├── requirements.txt                    # Python dependencies
├── example.env                         # Environment variables template
├── .venv/                              # Python virtual environment (created during setup)
├── examples/                           # Example usage files
│   ├── multiturn_4-1_mini_nano.py      # Multi-turn example with GPT-4.1 Mini/Nano
│   ├── multiturn_5_mini.py             # Multi-turn example with GPT-5 Mini
│   └── stream_4-1_mini_nano.py         # Streaming example with GPT-4.1 models
└── src/                                # Application source code
    ├── __init__.py                     # Package initialization
    ├── app.py                          # Main application entry point
    ├── clients.py                      # Azure OpenAI client classes
    └── utils.py                        # Utility functions
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Azure OpenAI API key (will be set as `FOUNDRY_KEY` environment variable)

### Installation (Windows PowerShell)

```powershell
# 1. Navigate to project directory
cd "c:\Users\OmriNardiNiri\OneDrive - Semperis\Documents\TKO 2026\Hackathon\example_repos\hackathon_example_of_endpoints_usage_python"

# 2. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with your API key
# Create a file named `.env` in the project root with:
# FOUNDRY_KEY=your-azure-openai-api-key

# 5. Run the application
python src/app.py
```

### Installation (macOS/Linux)

```bash
# 1. Navigate to project directory
cd /path/to/hackathon_example_of_endpoints_usage_python

# 2. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file with your API key
echo 'FOUNDRY_KEY=your-azure-openai-api-key' > .env

# 5. Run the application
python src/app.py
```

## Usage Guide

### Starting the Application

When you run `python src/app.py`, you'll see:

```txt
=== Azure OpenAI Chat Application ===

Do you want to enable streaming? (y/N):
```

- **Type `y`** to enable streaming mode (real-time response output)
  - Note: GPT-5 Mini will NOT be available in streaming mode
- **Type `n` or press Enter** to disable streaming (default)

### System Prompt Display

The application displays the complete system instructions:

```txt
System Prompt:
You are an expert assistant for an Azure OpenAI demonstration app...
[Full instructions about model selection, streaming, response format, etc.]

--------------------------------------------------
```

### Initial Conversation

The app automatically starts with the message: **"Tell me everything you know about this app"**

The assistant responds providing complete information about the app's functionality as poetry within JSON format.

### Interactive Chat

After the initial response, you can type any messages:

```txt
You: How do you decide which model to use?
Assistant: {
  "song": "I count the words with care so true,
  Below a hundred, Nano's my cue,
  Up to one-fifty, Mini will do,
  Beyond that point, Foundry's breakthrough!
  With streaming turned on, I skip the Five,
  But without it, all models thrive!"
}
[0.45s, Model: gpt-4.1-nano]
```

Each response shows:

- The assistant's response in JSON format with poetry
- Response time in seconds
- The model that was used

Type `exit` to quit the application.

## Model Selection Logic

The app automatically selects the appropriate model based on the total word count in the conversation (excluding the system prompt):

| Word Count | Model Used | Supports Streaming |
| - | - | - |
| 1-100 | GPT-4.1 Nano | Yes |
| 101-150 | GPT-4.1 Mini | Yes |
| 151+ | GPT-5 Mini (no stream) or GPT-4.1 Mini (with stream) | No (GPT-5 Mini) |

### Model Details

**GPT-4.1 Nano**:

- Deployment: `hackathon_gpt-4.1-nano`
- Max Tokens: 13,107
- Temperature: 1.0 (default)
- Top P: 1.0 (default)
- Frequency Penalty: 0.0 (default)
- Presence Penalty: 0.0 (default)
- Streaming: Supported

**GPT-4.1 Mini**:

- Deployment: `hackathon_gpt-4.1-mini`
- Max Tokens: 13,107
- Temperature: 1.0 (default)
- Top P: 1.0 (default)
- Frequency Penalty: 0.0 (default)
- Presence Penalty: 0.0 (default)
- Streaming: Supported

**GPT-5 Mini**:

- Deployment: `hackathon_gpt-5-mini`
- Max Tokens: 16,384
- Temperature: Not supported
- Top P: Not supported
- Frequency Penalty: Not supported
- Presence Penalty: Not supported
- Streaming: NOT supported

## Architecture

### Client Classes (src/clients.py)

The application uses object-oriented design with a base class and model-specific implementations:

**BaseClient (Abstract)**:

- Initializes Azure OpenAI client
- Defines interface for all clients
- Provides `create_completion()` method
- Raises NotImplementedError for `create_completion_stream()`
- Abstract properties: `deployment`, `model_name`
- Abstract method: `_get_completion_params()`

**GPT41NanoClient, GPT41MiniClient**:

- Inherit from BaseClient
- Implement full parameter support (temperature, top_p, etc.)
- Override `create_completion_stream()` for streaming

**GPT5MiniClient**:

- Inherits from BaseClient
- Limited parameter support (only max_completion_tokens)
- Inherits base `create_completion_stream()` which raises NotImplementedError

### Application Flow (src/app.py)

1. **Initialize**: Ask for streaming preference, display system prompt
2. **First Message**: Send hardcoded "Tell me everything you know about this app"
3. **Main Loop**:
   - Accept user input
   - Add to conversation history
   - Count words, select appropriate client
   - Get response (streaming or non-streaming)
   - Display response with timing info
   - Repeat until "exit"

### Utilities (src/utils.py)

- `get_foundry_key()`: Loads Azure OpenAI API key from environment

## Requirements

See `requirements.txt`:

- **openai** (>= 1.0.0): Azure OpenAI client library
- **python-dotenv** (>= 1.0.0): Environment variable management from .env files

## Example Files

Reference implementations in `examples/`:

- **multiturn_4-1_mini_nano.py**: Multi-turn conversation with GPT-4.1 models (non-streaming)
- **multiturn_5_mini.py**: Multi-turn conversation with GPT-5 Mini
- **stream_4-1_mini_nano.py**: Streaming example with GPT-4.1 models

## Troubleshooting

### "ModuleNotFoundError: No module named 'src'"

**Solution**: Ensure you're running from the project root directory and have activated the virtual environment.

### "FOUNDRY_KEY not found in environment variables"

**Solution**:

1. Create `.env` file in the project root
2. Add: `FOUNDRY_KEY=your-api-key-here`
3. Restart the application

### "ImportError: No module named 'openai'"

**Solution**: Install dependencies: `pip install -r requirements.txt`

### "Certificate/SSL errors"

**Solution**: For corporate networks, try:

```powershell
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.8 or higher
- **RAM**: 512 MB minimum
- **Network**: Internet connection required for API calls

## API Configuration

All models use the same Azure OpenAI endpoint:

- **Endpoint**: `https://ai-foundry-rnd-dev.cognitiveservices.azure.com/`
- **API Version**: `2024-12-01-preview`
- **Authentication**: API key in header

## Key Features Explained

### Dynamic Model Selection

- Counts total words in conversation (excluding system prompt)
- Selects model to balance cost and quality
- Automatically falls back when streaming is unavailable (GPT-5 Mini)

### Streaming Support

- GPT-4.1 models support real-time response streaming
- Streams chunks as they arrive
- Measures response time for streamed responses
- GPT-5 Mini does not support streaming

### Response Format

- All responses are JSON with poetry
- Format: `{"song": "your poetry response"}`
- Ensures consistent parsing and handling

### Response Information

- **Timing**: Shows response time in seconds
- **Model**: Displays which model generated the response
- Helps understand model performance characteristics

## Future Enhancements

Potential improvements:

- Conversation history persistence
- Cost tracking and reporting
- Custom system prompts
- Rate limiting and throttling
- Analytics dashboard
- Model comparison tools
- Multi-user support
- Configuration UI

## Support & Documentation

- Azure OpenAI Documentation: <https://learn.microsoft.com/en-us/azure/ai-services/openai/>
- OpenAI Python Client: <https://github.com/openai/openai-python>
- Project examples in `examples/` directory
- System prompt displayed at startup

## License

This project is part of the Hackathon 2026 initiative.
