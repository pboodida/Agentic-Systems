# app.py
from dotenv import load_dotenv
load_dotenv()  # Critical: Loaded at the absolute top before importing framework components

import streamlit as st
import asyncio
from typing import cast

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.agents import BaseAgent
from google.genai import types

# Correctly import the Workflow AND the state reset function from main_graph.py
from src.workflow.main_graph import agentic_rag_workflow, reset_workflow_state

st.set_page_config(page_title="RAG Agent", page_icon="🏢")
st.title("🏢 Enterprise Multi-Agent RAG (Vertex AI)")

# Initialize session state for the chat UI
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User Input
user_query = st.chat_input("Ask a question...")

if user_query:
    # --- PHASE 4 FIX: Reset the autonomous loop counter for the new query ---
    reset_workflow_state(max_iters=3)
    
    # Display user query in UI
    st.chat_message("user").markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    # Async function to run the ADK Workflow
    async def run_adk_agent(query: str):
        # Setup ADK Session
        session_service = InMemorySessionService()
        session = await session_service.create_session(
            app_name="streamlit_app", 
            user_id="company_user"
        )
        
        # Formally cast the workflow to a BaseAgent to satisfy strict typing rules
        runner = Runner(
            agent=cast(BaseAgent, agentic_rag_workflow), 
            session_service=session_service, 
            app_name="streamlit_app"
        )
        
        # Format the query
        formatted_query = types.Content(
            role='user', 
            parts=[types.Part.from_text(text=query)]
        )
        
        # Run workflow and capture the final text response
        full_response = ""
        agen = runner.run_async(
            session_id=session.id, 
            user_id=session.user_id, 
            new_message=formatted_query
        )
        
        async for event in agen:
            # Captures output specifically from your Synthesizer Agent
            if event.author == "synthesizer_agent" and event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        full_response += part.text
        return full_response

    # Execute and Display output
    with st.chat_message("assistant"):
        with st.spinner("Agents are planning, executing, and reviewing via Vertex AI..."):
            try:
                # Use the safe async execution block for Streamlit
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                agent_response = loop.run_until_complete(run_adk_agent(user_query))
                
                # Display output in application
                st.markdown(agent_response)
                st.session_state.messages.append({"role": "assistant", "content": agent_response})
                
            except Exception as e:
                st.error(f"Workflow Execution Error: {str(e)}")