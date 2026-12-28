import streamlit as st 
from backend_chatbot_tools import chatbot,retrive_all_threads ,delete_chat
from langchain_core.messages import HumanMessage , AIMessageChunk , ToolMessage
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

        status_holder={"box":None}
        def ai_only_stream():
            for message_chunk,metadata in chatbot.stream(
                {"messages":[HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
                ):

                if isinstance(message_chunk,ToolMessage):
                    tool_name=getattr(message_chunk,"name","tool")
                    if status_holder['box'] is None:
                        status_holder['box']=st.status(
                            f" Using {tool_name} ...",expanded=True
                        )
                    else:
                        status_holder['box'].update(
                            label="f Using {tool_name} ...",
                            expanded=True,
                            state='running'
                        )
                if isinstance(message_chunk,AIMessageChunk):
                    yield message_chunk.content
        ai_messages=st.write(ai_only_stream())

        if status_holder['box'] is not None:
            status_holder['box'].update(
                label="✅ Tool finished", state="complete", expanded=False
            )
        st.session_state['message_history'].append({'role':"assistant","content":ai_messages})    



        


