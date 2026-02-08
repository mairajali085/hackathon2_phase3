"""
Cohere Adapter for Todo AI Chatbot

This module adapts the Cohere API to work with the OpenAI Agents SDK
as required by the constitution. It provides a bridge between the
OpenAI-compatible interface and Cohere's actual implementation.
"""

import os
from typing import Any, Dict, List, Optional
import cohere
import logging

# Set up logging
logger = logging.getLogger(__name__)

class CohereAdapter:
    """
    Adapter that provides OpenAI-compatible interface while using Cohere as the backend.
    This satisfies the constitutional requirement to use Cohere as the only LLM provider
    while maintaining compatibility with OpenAI Agents SDK.
    """

    def __init__(self):
        """
        Initialize the Cohere adapter with API key from environment.
        """
        self.api_key = os.getenv("COHERE_API_KEY")
        if not self.api_key:
            logger.warning("COHERE_API_KEY environment variable is not set. Cohere client disabled.")
            self.client = None
        else:
            self.client = cohere.Client(self.api_key)

    async def chat_completion(self, messages: List[Dict[str, str]],
                            model: str = "command-r-plus",
                            temperature: float = 0.7,
                            max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """
        Async method to generate chat completions using Cohere.

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Cohere model to use (defaults to command-r-plus)
            temperature: Controls randomness (0.0 to 1.0)
            max_tokens: Maximum tokens to generate

        Returns:
            Dictionary with the response in OpenAI-compatible format
        """
        try:
            # Log the incoming request
            logger.info(f"Making Cohere chat completion request with {len(messages)} messages, model: {model}")

            # Convert messages to Cohere format
            chat_history = []
            preamble = ""

            # Extract system message as preamble if it exists
            system_message = None
            user_messages = []

            for msg in messages:
                if msg.get('role') == 'system':
                    system_message = msg.get('content', '')
                else:
                    user_messages.append(msg)

            if system_message:
                preamble = system_message

            # Process the messages in pairs of user-assistant if possible
            # For Cohere, we'll concatenate messages for the chat history
            for msg in user_messages[:-1]:  # All but the last message go to chat_history
                chat_history.append({
                    'role': 'USER' if msg['role'] == 'user' else 'CHATBOT',
                    'message': msg['content']
                })

            # The last message is the current one to respond to
            current_message = user_messages[-1]['content'] if user_messages else "Hello"

            # Ensure client is available
            if not self.client:
                error_msg = "Cohere API key not configured. Set COHERE_API_KEY to enable AI features."
                logger.error(error_msg)
                return {
                    "error": "cohere_api_key_missing",
                    "choices": [
                        {
                            "index": 0,
                            "message": {
                                "role": "assistant",
                                "content": "Sorry, the AI service is not configured on the server. Please contact the administrator."
                            },
                            "finish_reason": "error"
                        }
                    ]
                }

            # Make the API call to Cohere
            response = self.client.chat(
                model=model,
                message=current_message,
                chat_history=chat_history if chat_history else None,
                preamble=preamble if preamble else None,
                temperature=temperature,
                max_tokens=max_tokens
            )

            # Log successful response
            logger.info(f"Cohere chat completion successful, response length: {len(response.text) if response.text else 0}")

            # Convert Cohere response to OpenAI-compatible format
            openai_response = {
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": response.text
                        },
                        "finish_reason": "stop"  # Simplified for now
                    }
                ],
                "usage": {
                    "prompt_tokens": len(current_message.split()) if current_message else 0,
                    "completion_tokens": len(response.text.split()) if response.text else 0,
                    "total_tokens": len(current_message.split()) + len(response.text.split()) if current_message and response.text else 0
                },
                "model": model
            }

            return openai_response

        except Exception as e:
            # Log the error for debugging
            logger.error(f"Cohere API error: {str(e)}", exc_info=True)

            # Check if it's an API key or connectivity issue
            if "api key" in str(e).lower() or "authentication" in str(e).lower():
                error_content = "Sorry, I'm currently unable to process your request due to an authentication issue. Please contact the administrator."
            elif "connection" in str(e).lower() or "network" in str(e).lower() or "timeout" in str(e).lower():
                error_content = "Sorry, I'm currently unable to connect to the AI service. Please try again in a moment."
            else:
                error_content = f"Sorry, I encountered an error: {str(e)}. Please try rephrasing your request."

            # Return error in OpenAI-compatible format
            return {
                "error": str(e),
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": error_content
                        },
                        "finish_reason": "error"
                    }
                ]
            }

    async def generate_text(self, prompt: str,
                          model: str = "command-r-plus",
                          temperature: float = 0.7,
                          max_tokens: Optional[int] = 100) -> str:
        """
        Generate text based on a prompt using Cohere.

        Args:
            prompt: Input text to generate continuation from
            model: Cohere model to use
            temperature: Controls randomness (0.0 to 1.0)
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text
        """
        try:
            response = self.client.generate(
                model=model,
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature
            )

            return response.generations[0].text if response.generations else ""

        except Exception as e:
            return f"Error generating text: {str(e)}"

    def list_models(self) -> List[str]:
        """
        List available Cohere models.

        Returns:
            List of available model names
        """
        # Note: Cohere doesn't have a direct API to list all models
        # Returning the most commonly used ones
        return ["command-r-plus", "command-r", "command", "command-light"]