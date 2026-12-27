import streamlit as st 
from backend_chatbot_tools import chatbot,retrive_all_threads ,delete_chat
from langchain_core.messages import HumanMessage , AIMessageChunk
import uuid

#==================================================Utility Fn =========================================
def generate_id():
    thread_id=str(uuid.uuid4())
    return thread_id

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_thread']:   # no quotes
        st.session_state['chat_thread'].append(thread_id)

def load_conversational(thread_id):
    state=chatbot.get_state(config={"configurable":{"thread_id":thread_id}})
    return state.values.get("messages",[])
def reset_chat():
    thread_id=generate_id()
    add_thread(thread_id)
    st.session_state['message_history']=[]
    st.session_state['thread_id']=thread_id    
#=====================================Session==========================================

if "message_history" not in st.session_state:
    st.session_state['message_history']=[]

if "thread_id" not in st.session_state:
    st.session_state['thread_id']=generate_id()

if "chat_thread" not in st.session_state:
    st.session_state['chat_thread']=retrive_all_threads()

add_thread(st.session_state['thread_id'])

#==================================Sidebar UI ===============================================

st.sidebar.title("ChatBot")
if st.sidebar.button("New Chat"):
    reset_chat()

if st.sidebar.button("Delete Chats"):
    delete_chat()
    st.session_state['chat_thread'] = []
    reset_chat()   

st.sidebar.header("My Conversation")
for id in st.session_state['chat_thread'][::-1]:
    if st.sidebar.button(id):
        messages=load_conversational(id)
        st.session_state['thread_id']=id

        previous_mssg=[]
        for mssg in messages:
            if isinstance(mssg,HumanMessage):
                role='user'
            else:
                role="assistant"
            previous_mssg.append({"role":role,"content":mssg.content})   
        st.session_state['message_history']=previous_mssg

#=======================loading chat=====================================

for mssg in st.session_state['message_history']:
    with st.chat_message(mssg['role']):
        st.text(mssg['content'])

#===========================CHAT INPUT =========================================
CONFIG={"configurable":{"thread_id":st.session_state['thread_id']}}

user_input=st.chat_input("Enter a Prompt ")

if user_input:

    with st.chat_message("user"):
        st.text(user_input)
        st.session_state['message_history'].append({"role":"user","content":user_input})

    with st.chat_message("assistant"):
        ai_message=st.write_stream(
            message_chunk.content for message_chunk,metadata in chatbot.stream({
                "messages":[HumanMessage(content=user_input)]
            },
            config=CONFIG,
            stream_mode="messages"
            )
            if type(message_chunk) is AIMessageChunk and message_chunk.content
        )
        st.session_state['message_history'].append({"role":"assistant","content":ai_message})



        


