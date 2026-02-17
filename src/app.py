import json
import time
import sys
from pathlib import Path
from typing import Optional

# Add workspace root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils import get_foundry_key
from src.clients import GPT41NanoClient, GPT41MiniClient, GPT5MiniClient, BaseClient


SYSTEM_PROMPT = """You are an expert assistant for an Azure OpenAI demonstration app. This app showcases how to work with Foundry endpoints and implements the following functionality:

1. Dynamic Model Selection: The app automatically selects the best model based on conversation length:
   - GPT-4.1 Nano: Used for conversations under 100 words
   - GPT-4.1 Mini: Used for conversations 101-150 words
   - GPT-5 Mini: Used for conversations over 150 words (non-streaming only)

2. Streaming Support: GPT-4.1 Nano and Mini support streaming mode for real-time responses. GPT-5 Mini does not support streaming.

3. Response Format: All responses must be returned as JSON in this format: {"song": your_response_as_poetry}

4. Response Information: The app displays response time (in seconds) and which model provided the response.

5. Your Role: Assist the user in understanding how this app works, explain the model selection logic, and demonstrate Foundry endpoint usage. Always respond with helpful information formatted as poetry within the JSON structure."""


def count_words(messages: list) -> int:
    """Count total words in all messages."""
    total_words = 0
    for message in messages:
        content = message.get("content", "")
        total_words += len(content.split())
    return total_words


def select_client(api_key: str, word_count: int, enable_streaming: bool) -> BaseClient:
    """Select appropriate client based on word count and streaming preference.
    
    Args:
        api_key: Azure OpenAI API key
        word_count: Total word count in conversation
        enable_streaming: Whether streaming is enabled
        
    Returns:
        Appropriate client instance
    """
    # If streaming is enabled, GPT-5 Mini cannot be used
    if word_count <= 100:
        return GPT41NanoClient(api_key)
    elif word_count <= 150:
        return GPT41MiniClient(api_key)
    else:
        # Use GPT-5 Mini if word count exceeds 150 and streaming not enabled
        if enable_streaming:
            # Fall back to GPT-4.1 Mini for streaming
            return GPT41MiniClient(api_key)
        else:
            return GPT5MiniClient(api_key)


def format_response(content: str) -> dict:
    """Parse and format response from assistant."""
    try:
        response_dict = json.loads(content)
        return response_dict
    except json.JSONDecodeError:
        return {"song": content}


def main():
    """Main application entry point."""
    print("=== Azure OpenAI Chat Application ===\n")
    
    # Get streaming preference
    while True:
        stream_choice = input("Do you want to enable streaming? (y/N): ").strip().lower()
        if stream_choice in ["y", "n", ""]:
            enable_streaming = stream_choice == "y"
            break
        print("Invalid choice. Please enter 'y' or 'N'.\n")
    
    if enable_streaming:
        print("✓ Streaming enabled (GPT-5 Mini will not be used)")
    else:
        print("✓ Streaming disabled")
    
    print("\nStarting conversation (type 'exit' to quit)...\n")
    print("-" * 50)
    print(f"\nSystem Prompt:\n{SYSTEM_PROMPT}\n")
    print("-" * 50)
    
    # Initialize
    try:
        api_key = get_foundry_key()
    except ValueError as e:
        print(f"Error: {e}")
        return
    
    # Initialize conversation with system prompt
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]
    
    # Send initial hardcoded message
    print("\nStarting conversation (type 'exit' to quit)...\n")
    print("-" * 50)
    
    initial_message = "Tell me everything you know about this app"
    print(f"\nYou: {initial_message}")
    
    # Add user message
    messages.append({
        "role": "user",
        "content": initial_message,
    })
    
    # Count words to select client (excluding system prompt from count)
    conv_messages = messages[1:]  # Exclude system prompt from count
    word_count = count_words(conv_messages)
    
    # Select appropriate client
    client = select_client(api_key, word_count, enable_streaming)
    model_name = client.model_name
    
    # Get response with timing
    start_time = time.time()
    
    if enable_streaming and hasattr(client, 'create_completion_stream'):
        # Streaming response
        response_text = ""
        print(f"\nAssistant: ", end="", flush=True)
        
        for chunk in client.create_completion_stream(messages):
            if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                response_text += content
                print(content, end="", flush=True)
        
        print()  # New line after streaming
        elapsed_time = time.time() - start_time
    else:
        # Non-streaming response
        response = client.create_completion(messages)
        response_text = response.choices[0].message.content or ""
        elapsed_time = time.time() - start_time
        print(f"\nAssistant: {response_text}")
    
    # Display timing and model info
    print(f"[{elapsed_time:.2f}s, Model: {model_name}]")
    
    # Add assistant response to messages
    messages.append({
        "role": "assistant",
        "content": response_text,
    })
    
    client.close()
    
    # Chat loop
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() == "exit":
                print("\nGoodbye!")
                break
            
            if not user_input:
                continue
            
            # Add user message
            messages.append({
                "role": "user",
                "content": user_input,
            })
            
            # Count words to select client (excluding system prompt from count)
            conv_messages = messages[1:]  # Exclude system prompt from count
            word_count = count_words(conv_messages)
            
            # Select appropriate client
            client = select_client(api_key, word_count, enable_streaming)
            model_name = client.model_name
            
            # Get response with timing
            start_time = time.time()
            
            if enable_streaming and hasattr(client, 'create_completion_stream'):
                # Streaming response
                response_text = ""
                print(f"\nAssistant: ", end="", flush=True)
                
                for chunk in client.create_completion_stream(messages):
                    if chunk.choices and chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        response_text += content
                        print(content, end="", flush=True)
                
                print()  # New line after streaming
                elapsed_time = time.time() - start_time
            else:
                # Non-streaming response
                response = client.create_completion(messages)
                response_text = response.choices[0].message.content or ""
                elapsed_time = time.time() - start_time
                print(f"\nAssistant: {response_text}")
            
            # Display timing and model info
            print(f"[{elapsed_time:.2f}s, Model: {model_name}]")
            
            # Add assistant response to messages
            messages.append({
                "role": "assistant",
                "content": response_text,
            })
            
            client.close()
            
        except KeyboardInterrupt:
            print("\n\nConversation interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            continue


if __name__ == "__main__":
    main()
