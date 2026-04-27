# OpenAI API Examples

This folder contains examples and tutorials for using the OpenAI API with Python.

## Prerequisites

1. **Python 3.9+** installed on your system
2. **OpenAI API Key** - Get one from [OpenAI Platform](https://platform.openai.com/api-keys)
3. **Required Python packages** - Install using:
   ```bash
   pip install openai python-dotenv
   ```

## Quick Setup

1. **Configure your API key:**
   - Open the `.env` file in this folder
   - Replace `your-api-key-here` with your actual OpenAI API key
   - Save the file

2. **Run the examples:**
   - All scripts and notebooks will automatically load the API key from the `.env` file
   - No need to set environment variables manually!

## Files in this Folder

### 1. `openai_chat_example.py`
An interactive command-line script that demonstrates how to use the OpenAI API.

**Features:**
- Accepts API key from user input or environment variable
- Allows model selection (GPT-4o, GPT-4o-mini, GPT-3.5-turbo, etc.)
- Supports custom system messages
- Easy-to-use interactive interface

**Usage:**
```bash
python openai_chat_example.py
```

The script will prompt you for:
- Your API key (or use the `OPENAI_API_KEY` environment variable)
- Model selection
- Optional system message
- Your prompt/question

### 2. `api_example.ipynb`
A comprehensive Jupyter notebook with multiple examples covering:

- **Example 1:** Simple chat completion
- **Example 2:** Using system messages
- **Example 3:** Multi-turn conversations
- **Example 4:** Exploring response objects (tokens, usage, etc.)
- **Example 5:** Working with different models
- **Additional Parameters:** Temperature, max_tokens, etc.
- **Error Handling:** Proper exception handling

**Usage:**
1. Open the notebook in VS Code or Jupyter
2. Make sure your API key is set in the `.env` file
3. Run the cells sequentially

## Setting Up Your API Key

### Option 1: Using .env File (Recommended - Already Set Up!)

This folder includes a `.env` file for managing your API key securely:

1. Open the `.env` file
2. Replace `your-api-key-here` with your actual OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```
3. Save the file

All scripts and notebooks in this folder are configured to automatically load the API key from the `.env` file using `python-dotenv`.

**Important:** The `.env` file should be added to `.gitignore` to prevent accidentally committing your API key to version control!

### Option 2: System Environment Variable

You can als3: Pass Directly in Code (Not Recommended)riable in your system:

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY = "sk-your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=sk-your-api-key-here
```

**macOS/Linux:**
```bash
export OPENAI_API_KEY=sk-your-api-key-here
```

### Option 2: Pass Directly in Code
```python
from openai import OpenAI
client = OpenAI(api_key="sk-your-api-key-here")
```

⚠️ **Security Warning:** Never commit your API key to version control!

## Quick Start Example

```python
from openai import OpenAI
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()

# Initialize client (automatically uses OPENAI_API_KEY from .env)
client = OpenAI()

# Make a simple request
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "user", "content": "Hello, how are you?"}
    ]
)

# Print the response
print(response.choices[0].message.content)
```

## Available Models

| Model | Description | Best For |
|-------|-------------|----------|
| `gpt-4o` | Most capable model | Complex tasks, reasoning |
| `gpt-4o-mini` | Fast and cost-effective | Most use cases |
| `gpt-4-turbo` | Good balance | General purpose |
| `gpt-3.5-turbo` | Fastest, lowest cost | Simple tasks |

## Common Parameters

- **`model`**: Which model to use (required)
- **`messages`**: List of conversation messages (required)
- **`temperature`**: Randomness (0-2). Lower = more focused, higher = more creative
- **`max_tokens`**: Maximum length of response
- **`top_p`**: Alternative to temperature (0-1)
- **`n`**: Number of responses to generate
- **`stream`**: Stream response in real-time (true/false)

## Cost Considerations

The API charges based on token usage:
- **Input tokens**: Tokens in your prompt
- **Output tokens**: Tokens in the model's response

Check current pricing at: https://openai.com/pricing

**Tip:** Use `gpt-4o-mini` for development and testing to minimize costs.

## Error Handling

Always wrap API calls in try-except blocks:

```python
import openai

try:
    response = client.chat.completions.create(...)
except openai.APIConnectionError as e:
    print(f"Connection error: {e}")
except openai.RateLimitError as e:
    print(f"Rate limit exceeded: {e}")
except openai.AuthenticationError as e:
    print(f"Invalid API key: {e}")
except Exception as e:
    print(f"Error: {e}")
```

## Resources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [OpenAI Python SDK GitHub](https://github.com/openai/openai-python)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [OpenAI Pricing](https://openai.com/pricing)

## Troubleshooting

### "No API key provided" error
- Make sure you've set the `OPENAI_API_KEY` environment variable, or
- Pass the API key directly when creating the client

### Rate limit errors
- Implement exponential backoff and retry logic
- Consider upgrading your API plan for higher rate limits

### Connection timeouts
- Check your internet connection
- The default timeout is 10 minutes; adjust if needed using the `timeout` parameter

## Next Steps

After running these examples, you can:
1. Experiment with different models and parameters
2. Build a chatbot with conversation history
3. Integrate the API into your applications
4. Explore streaming responses for real-time output
5. Try function calling for advanced use cases

## License

These examples are provided for educational purposes.
