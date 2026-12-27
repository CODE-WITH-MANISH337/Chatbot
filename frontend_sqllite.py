import streamlit as st 
from langchain_core.messages import HumanMessage ,AIMessageChunk
from back_end import chatbot,retrive_all_threads,delete_chat
import uuid

#***************************************Utility_fn********************************
def generate_id():
    thread_id=str(uuid.uuid4())
    return thread_id


def add_thread(thread_id):
     if thread_id not in st.session_state['chat_thread']:
          st.session_state['chat_thread'].append(thread_id)

def load_conversation(thread_id):
     state=chatbot.get_state(config={"configurable":{"thread_id":thread_id}})          
     return state.values.get("message",[])
def reset_chat():
     thread_id=generate_id()
     add_thread(thread_id)
     st.session_state['message_history']=[]
     st.session_state['thread_id']=thread_id 

# **************************************Session************************************
if "message_history" not in st.session_state:
    st.session_state['message_history']=[]

if "thread_id" not in st.session_state:
     st.session_state['thread_id']=generate_id()    

if "chat_thread" not in st.session_state:
     st.session_state['chat_thread']=retrive_all_threads()

add_thread(st.session_state['thread_id'])

#*************************************Sliderbar************************************
st.sidebar.title("chabot")
if st.sidebar.button("New Chat"):
     reset_chat()

     
st.sidebar.header("My Conversation")
for id in st.session_state['chat_thread'][::-1]:
     if st.sidebar.button(id):
          messages=load_conversation(id)
          st.session_state['thread_id']=id

          previous_mssg=[]
          for msg in messages:
               if isinstance(msg,HumanMessage):
                    role="user"
               else:
                    role="assistant"
               previous_mssg.append({"role":role,"content":msg.content}) 
          st.session_state['message_history']=previous_mssg     

if st.sidebar.button("Delete Chats"):
     delete_chat()          


#*****************************loading chats ***************************************
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

# ****************************input************************************************
CONFIG={"configurable":{"thread_id":st.session_state['thread_id']},
        "metadata":{
             "thread_id":st.session_state['thread_id']
        },
        "run_name":"chat_turn"
        }

user_input=st.chat_input("Enter a Prompt ")

if user_input:


    with st.chat_message("user"):
            st.text(user_input)
            st.session_state['message_history'].append({"role":'user',"content":user_input})



    with st.chat_message("assistant"):
        ai_message=st.write_stream(message_chunk.content for message_chunk,metadata in 
            chatbot.stream(
              {"message":[HumanMessage(content=user_input)]},
              config=CONFIG,
                stream_mode="messages"
         ) 
         if type(message_chunk) is AIMessageChunk and message_chunk.content
         )       
        st.session_state['message_history'].append({"role":"assistant","content":ai_message})