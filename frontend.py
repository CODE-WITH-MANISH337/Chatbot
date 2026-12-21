import streamlit as st
from back_end import chatbot
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import StrOutputParser

st.title("ChatBot")

parser=StrOutputParser()
if "message_history" not in st.session_state:
    st.session_state['message_history']=[]

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content']) 




user_input=st.chat_input("Type Here")

if user_input:

    st.session_state['message_history'].append({"role":"user","content":user_input})
    with st.chat_message("user"):
        st.text(user_input)

    response=chatbot.invoke({'message':HumanMessage(content=user_input)},config={"configurable":{"thread_id":"1"}})
    ai_message=response['message'][-1].content

    st.session_state['message_history'].append({'role':"assistant","content":ai_message})
    with st.chat_message("assistant"):
        st.text(ai_message)