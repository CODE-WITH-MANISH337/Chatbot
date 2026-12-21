from langgraph.graph import StateGraph , START , END 
from typing import TypedDict ,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage , HumanMessage , AIMessage
from langchain_core.output_parsers import StrOutputParser
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages

load_dotenv()

parser=StrOutputParser()

checkpoint=InMemorySaver()

class ChatState(TypedDict):
    message:Annotated[BaseMessage,add_messages]

model=ChatGroq(model="openai/gpt-oss-20b")

def chat_node(state:ChatState):
    prompt=state['message']
    chain=model|parser
    response=chain.invoke(prompt)
    return {"message":[AIMessage(content=response)]}
graph=StateGraph(ChatState)

#node
graph.add_node("chat_node",chat_node)

#edge
graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot=graph.compile(checkpointer=checkpoint)
for message_chunk, metadata in chatbot.stream(
                {'message': [HumanMessage(content="what is capital of india ")]},
                config= {'configurable': {'thread_id': 'thread-1'}},
                stream_mode= 'messages'
):
    print(message_chunk.content, end="", flush=True)
