# import os
# from dotenv import load_dotenv
# from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel
# from agents.run import RunConfig

# # Load the environment variables from the .env file
# load_dotenv()

# gemini_api_key = os.getenv("GEMINI_API_KEY")

# # Check if the API key is present; if not, raise an error
# if not gemini_api_key:
#     raise ValueError("GEMINI_API_KEY is not set. Please ensure it is defined in your .env file.")

# # Initialize the model and configuration
# external_client = AsyncOpenAI(
#     api_key=gemini_api_key,
#     base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
# )

# model = OpenAIChatCompletionsModel(
#     model="gemini-2.0-flash",
#     openai_client=external_client
# )

# config = RunConfig(
#     model=model,
#     model_provider=external_client,
#     tracing_disabled=True
# )

# # Initialize the agent
# agent = Agent(name="Assistant", instructions="You are a helpful assistant", model=model)

# def process_message(message_content, chat_history=None):
#     """Process incoming messages and generate responses."""
#     if chat_history is None:
#         chat_history = []
    
#     # Append the user's message to the history.
#     chat_history.append({"role": "user", "content": message_content})
    
#     try:
#         print("\n[CALLING_AGENT_WITH_CONTEXT]\n", chat_history, "\n")
#         result = Runner.run_sync(starting_agent=agent,
#                     input=chat_history,
#                     run_config=config)
        
#         response_content = result.final_output
        
#         # Update the chat history with the assistant's response
#         updated_history = result.to_input_list()
        
#         # Optional: Log the interaction
#         print(f"User: {message_content}")
#         print(f"Assistant: {response_content}")
        
#         return response_content, updated_history
        
#     except Exception as e:
#         error_message = f"Error: {str(e)}"
#         print(f"Error: {str(e)}")
#         return error_message, chat_history

# # Example usage:
# if __name__ == "__main__":
#     # Initialize chat history
#     chat_history = []
    
#     print("Welcome to the Panaversity AI Assistant! How can I help you today?")
    
#     while True:
#         user_input = input("You: ")
#         if user_input.lower() in ['quit', 'exit', 'bye']:
#             print("Goodbye!")
#             break
            
#         response, chat_history = process_message(user_input, chat_history)
#         print(f"Assistant: {response}")