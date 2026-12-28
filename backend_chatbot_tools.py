from langgraph.graph import StateGraph ,START , END
from langchain_groq import ChatGroq 
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage , HumanMessage
import requests
from langgraph.checkpoint.sqlite import SqliteSaver
from typing import TypedDict , Annotated
from langgraph.prebuilt import ToolNode , tools_condition
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from dotenv import load_dotenv
import sqlite3


load_dotenv()
# *******************************LLM**********************************

llm=ChatGroq(model='openai/gpt-oss-20b')

# ****************************************************Define Tool*****************************************
search_tool=DuckDuckGoSearchRun(region="us-en")

@tool
def calculator(first_num:float , second_num:float , operation:str) -> dict:
    """
    Perform the basic artimetic like addition , substraction , multiplication , division  with two number + use add, - use  sub, * use mul, / use div"""

    try:
        if operation=="add":
            return first_num + second_num
        elif operation=="sub":
            return first_num - second_num
        elif operation=="mul":
            return first_num* second_num
        elif operation=="div":
            return first_num/second_num 
        else:
            return {"error":f"Unsupported operator {operation}"}

    except Exception as e:
        return {'error':str(e)}

@tool
def get_exchange_rate(base_currency:str,target_currency:str):
    """"Pass base_currency and target_currency it give exchange rate between them""" 
    url=f"https://v6.exchangerate-api.com/v6/fb9c9fd9ec6c94b3ffd0264a/pair/{base_currency}/{target_currency}" 
    r = requests.get(url)
    return r.json()

@tool
def get_stock_price(symbol: str) -> dict:
    """
    Fetch latest stock price for a given symbol (e.g. 'AAPL', 'TSLA') 
    using Alpha Vantage with API key in the URL.
    """
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=156W8SMDNHYOMLG2"
    r = requests.get(url)
    return r.json()            

tools=[search_tool,get_stock_price,calculator,get_exchange_rate]

llm_with_tools=llm.bind_tools(tools)

# **************************************STATE************************************

class ChatState(TypedDict):
    messages:Annotated[list[str],add_messages]

#******************************Checkpointer**********************************

conn=sqlite3.connect(database="chatbot.db",check_same_thread=False)
checkpointer=SqliteSaver(conn=conn)    

#*******************************Node define *********************************
def chat_node(state:ChatState):
    """"LLM node that answer use to format and also tells that may answer or request the tool call"""
    message=state['messages']
    response=llm_with_tools.invoke(message)
    return {"messages":[response]}

tool_node=ToolNode(tools) 
# ********************************GRAPH****************************************
graph=StateGraph(ChatState)

graph.add_node("chat_node",chat_node)
graph.add_node("tools",tool_node)

# edges
graph.add_edge(START,"chat_node")
graph.add_conditional_edges("chat_node",tools_condition)

graph.add_edge("tools","chat_node")

chatbot=graph.compile(checkpointer=checkpointer)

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
