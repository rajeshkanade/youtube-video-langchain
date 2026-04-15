from langchain_openai import ChatOpenAI
from config.setting import settings
from langchain_core.prompts import ChatPromptTemplate
from .vector_store import VectorService
from utils.format_input import format_input
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
 
vector_db = VectorService()

class LLM : 
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini",api_key= settings.OPENAI_API_KEY)
    
    def answer_question(self, question) : 
        vectors = vector_db.load_vector_store()
        
        retriver = vectors.as_retriever(search_kwargs={"k": 3})

        prompt = ChatPromptTemplate.from_template("""
                                    answer the question using context below. 
                                    Context : {context}
                                    Question : {question}
                                    """)
        
        chain = RunnableLambda(format_input) | prompt | self.llm |  StrOutputParser()
        
        parallel_chain = RunnableParallel(
            original_question = RunnablePassthrough(),
            rag_answer = chain 
        )
        
        return parallel_chain.invoke(question) 

        
        