import os
from langchain_aws import ChatBedrock
from dotenv import load_dotenv

load_dotenv()

def get_bedrock_llm(model_id="amazon.nova-pro-v1:0", temperature=0.0):
    """
    Initializes and returns the Bedrock LLM client.
    Defaulting to Nova Pro as requested by the user.
    """
    # Langchain-aws handles the Bedrock client creation automatically 
    # if valid AWS credentials exist in the environment or ~/.aws/credentials
    llm = ChatBedrock(
        model_id=model_id,
        model_kwargs={"temperature": temperature},
    )
    return llm
