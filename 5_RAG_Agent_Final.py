from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader, PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import InMemoryVectorStore
from langchain_core.prompts import PromptTemplate
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
import streamlit as st

### data in st session

if "document_uploaded" not in st.session_state:
    st.session_state.document_uploaded = False

if "agent" not in st.session_state:
    st.session_state.agent = None

if "vectore_store" not in st.session_state:
    st.session_state.vector_store = None

if "messages" not in st.session_state:
    st.session_state.messages = [] 


def process_document(path):
    ## Load the document
    loader = PyPDFDirectoryLoader(path)
    docs = loader.load()

    ## Split it into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size = 1000, chunk_overlap = 200)
    chunks = splitter.split_documents(docs)

    ## Create Embeddings of those chunks
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    ## Store it in vector DB
    vector_store = InMemoryVectorStore.from_documents(documents=chunks, embedding=embeddings)

    ## create an agent - tools, llm, prompt

    ## LLM 
    llm = ChatOpenAI(model="gpt-6.3-astra")

    ## tool
    @tool
    def retrieval_tool(query:str):
        """
        This tool will help you to retrieve the relevant data from the knowledge base
        """
        docs = vector_store.similarity_search(query)
        context = ""
        ## print("Tool called ", query)
        for doc in docs:
            context += doc.page_content + "\n\n"
        return context

    ## System Prompt
    system_prompt = """You are helpful assistant that answers questions based on the knowledge base. My knowledge base consist of documents
    from the uploaded documents and always use retrieval_tool for questions requiring external knowledge """

    ## Assigning memory
    memory = InMemorySaver()

    ## create agent
    agent = create_agent(
        model = llm,
        tools = [retrieval_tool],
        system_prompt = system_prompt,
        checkpointer = memory
    )

   
    st.session_state.agent = agent
    st.session_state.document_uploaded = True
    
### Upload UI

if not st.session_state.document_uploaded:
    uploaded = st.file_uploader(label="Select PDF Files", type=["pdf"],accept_multiple_files=True)
    if uploaded:
        with st.spinner("Processing..."):
            path = "./doc_files/"
            for file in uploaded:
                with open(path + file.name, "wb") as f:
                    f.write(file.getvalue())  ## whatever we are uploading i.e. file contents are written into new file that we are storing in our local
            process_document(path)
            st.rerun() ## UI would be reloaded based on the updated data


### Chat UI

if st.session_state.document_uploaded and st.session_state.agent:
    for message in st.session_state.messages:
        st.chat_message(message["role"]).markdown(message["content"])
    query = st.chat_input("Ask Anything related to uploaded documents")
    if query:
        st.session_state.messages.append({"role":"user", "content":query})
        st.chat_message("user").markdown(query)
        response = st.session_state.agent.invoke(
            {"messages":[{"role":"user","content":query}]},
            {"thread_id":"q"}
        )
        answer = response["messages"][-1].text
        st.session_state.messages.append({"role":"ai", "content":answer})
        st.chat_message("ai").markdown(answer or "The model returned no answer text. Please try again.")
