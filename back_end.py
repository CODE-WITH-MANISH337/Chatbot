from langgraph.graph import StateGraph , START , END 
from typing import TypedDict ,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage , HumanMessage , AIMessage
from langchain_core.output_parsers import StrOutputParser
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
import sqlite3

load_dotenv()

parser=StrOutputParser()


conn=sqlite3.connect(database="chatbot.db",check_same_thread=False)
checkpoint=SqliteSaver(conn=conn)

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
def delete_chat():
    with sqlite3.connect(database="chatbot.db",check_same_thread=False) as conn:
        cursor=conn.cursor()
        cursor.execute("DELETE FROM checkpoints")
        cursor.execute("DELETE FROM  writes")
        conn.commit()



def retrive_all_threads():
    with sqlite3.connect(database="chatbot.db",check_same_thread=False) as conn:
        cursor=conn.cursor()
        cursor.execute("SELECT DISTINCT thread_id FROM checkpoints")
        return [value[0] for value in cursor.fetchall()]

