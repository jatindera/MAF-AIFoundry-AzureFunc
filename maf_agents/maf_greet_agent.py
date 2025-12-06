# import os
# from dotenv import load_dotenv

# from agent_framework import ChatAgent
# from agent_framework.azure import AzureAIAgentClient
# from azure.identity.aio import AzureCliCredential

# # Load environment variables
# load_dotenv('.env02')

# PROJECT_ENDPOINT = os.getenv("AZURE_AI_PROJECT_ENDPOINT")


# async def main():
#     """Interactive demo: Connect to existing agent."""
#     async with (
#         AzureCliCredential() as credential,
#         ChatAgent(
#             chat_client=AzureAIAgentClient(
#                 async_credential=credential,
#                 project_endpoint=PROJECT_ENDPOINT,
#                 agent_id=AGENT_ID,
#                 agent_name="greet_agent"
#             )
#         ) as agent
#     ):
#         print("✅ Connected successfully to `Greet Agent` ")
        
