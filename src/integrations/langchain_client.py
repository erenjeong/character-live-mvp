from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import SupabaseVectorStore
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langgraph.graph import StateGraph, END
from langsmith import Client as LangSmithClient
from typing import Optional, List, Dict, Any, TypedDict
import logging

from src.core.config import settings
from src.integrations.supabase_client import supabase_client

logger = logging.getLogger(__name__)


class ConversationState(TypedDict):
    """State for conversation graph"""
    messages: List[Dict[str, str]]
    context: Optional[str]
    response: Optional[str]


class LangChainClient:
    """LangChain integration client"""
    
    def __init__(self):
        self.llm: Optional[ChatOpenAI] = None
        self.embeddings: Optional[OpenAIEmbeddings] = None
        self.vector_store: Optional[SupabaseVectorStore] = None
        self.langsmith_client: Optional[LangSmithClient] = None
        self._initialize()
    
    def _initialize(self):
        """Initialize LangChain components"""
        if not settings.openai_api_key:
            logger.warning("OpenAI API key not configured")
            return
        
        try:
            # Initialize LLM
            self.llm = ChatOpenAI(
                api_key=settings.openai_api_key,
                model="gpt-4-turbo-preview",
                temperature=0.7
            )
            
            # Initialize embeddings
            self.embeddings = OpenAIEmbeddings(
                api_key=settings.openai_api_key
            )
            
            # Initialize vector store if Supabase is configured
            if supabase_client.client:
                self.vector_store = SupabaseVectorStore(
                    client=supabase_client.client,
                    embedding=self.embeddings,
                    table_name="documents",
                    query_name="match_documents"
                )
            
            # Initialize LangSmith if configured
            if settings.langchain_api_key and settings.langchain_tracing_v2:
                self.langsmith_client = LangSmithClient(
                    api_key=settings.langchain_api_key,
                    api_url=settings.langchain_endpoint
                )
            
            logger.info("LangChain components initialized")
        except Exception as e:
            logger.error(f"Failed to initialize LangChain: {e}")
    
    async def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """Generate a response using the LLM"""
        if not self.llm:
            return "LLM not initialized"
        
        try:
            messages = []
            if context:
                messages.append({"role": "system", "content": context})
            messages.append({"role": "user", "content": prompt})
            
            response = await self.llm.ainvoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return f"Error: {str(e)}"
    
    async def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """Embed documents using OpenAI embeddings"""
        if not self.embeddings:
            return []
        
        try:
            return await self.embeddings.aembed_documents(documents)
        except Exception as e:
            logger.error(f"Error embedding documents: {e}")
            return []
    
    async def add_documents(self, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None):
        """Add documents to vector store"""
        if not self.vector_store:
            logger.warning("Vector store not initialized")
            return
        
        try:
            documents = [
                Document(page_content=text, metadata=metadata or {})
                for text, metadata in zip(texts, metadatas or [{}] * len(texts))
            ]
            
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )
            
            split_docs = text_splitter.split_documents(documents)
            await self.vector_store.aadd_documents(split_docs)
            logger.info(f"Added {len(split_docs)} document chunks to vector store")
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
    
    async def search_similar(self, query: str, k: int = 5) -> List[Document]:
        """Search for similar documents"""
        if not self.vector_store:
            return []
        
        try:
            return await self.vector_store.asimilarity_search(query, k=k)
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return []
    
    def create_conversation_chain(self, system_prompt: Optional[str] = None):
        """Create a conversational retrieval chain"""
        if not self.llm or not self.vector_store:
            return None
        
        memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
        
        return ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 3}),
            memory=memory,
            return_source_documents=True,
            verbose=True
        )
    
    def create_workflow_graph(self) -> StateGraph:
        """Create a LangGraph workflow"""
        workflow = StateGraph(ConversationState)
        
        async def process_input(state: ConversationState) -> ConversationState:
            """Process user input"""
            last_message = state["messages"][-1]["content"] if state["messages"] else ""
            
            # Search for context
            if self.vector_store and last_message:
                docs = await self.search_similar(last_message, k=3)
                state["context"] = "\n".join([doc.page_content for doc in docs])
            
            return state
        
        async def generate_response(state: ConversationState) -> ConversationState:
            """Generate AI response"""
            if not state["messages"]:
                return state
            
            last_message = state["messages"][-1]["content"]
            response = await self.generate_response(last_message, state.get("context"))
            state["response"] = response
            state["messages"].append({"role": "assistant", "content": response})
            
            return state
        
        # Add nodes
        workflow.add_node("process_input", process_input)
        workflow.add_node("generate_response", generate_response)
        
        # Add edges
        workflow.set_entry_point("process_input")
        workflow.add_edge("process_input", "generate_response")
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()
    
    async def log_to_langsmith(self, run_name: str, inputs: Dict[str, Any], 
                              outputs: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None):
        """Log a run to LangSmith"""
        if not self.langsmith_client:
            return
        
        try:
            self.langsmith_client.create_run(
                name=run_name,
                inputs=inputs,
                outputs=outputs,
                project_name=settings.langchain_project,
                metadata=metadata or {}
            )
        except Exception as e:
            logger.error(f"Error logging to LangSmith: {e}")


# Global LangChain client instance
langchain_client = LangChainClient()