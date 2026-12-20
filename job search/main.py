from dotenv import load_dotenv
load_dotenv() 
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama
from pydantic import BaseModel,Field
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage
import os
from langchain_tavily import TavilySearch

from langchain.agents.structured_output import ToolStrategy
class Source(BaseModel):
    """Schema for a source used by the agent"""
    url :str = Field(description="The URL of the source")
    
class AgentResponse(BaseModel):
    """Schema for the response from the agent"""
    response:str = Field(description="The response from the agent")
    source:list[Source] = Field(default_factory=list, description="The sources used by the agent")
    
tavily = TavilySearch()



llm = ChatOllama(model="qwen3.5:9b", temperature=0)
tools = [tavily]
agent = create_agent(llm, tools, response_format=ToolStrategy(AgentResponse))
def main():
    print("Hello from langchain-course!")
    result = agent.invoke({"messages":HumanMessage(content="Find 5 AI engineer fresher jobs in India")})
    
    for m in result["messages"]:
        print(m.type, ":", str(m.content)[:300])

    answer = result.get("structured_response")
    print("STRUCTURED:", answer)
    
if __name__ == "__main__":
    main()
