import os
import logging
from mistralai import Mistral
from langchain_community.chat_models import ChatOllama
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain.retrievers.multi_query import MultiQueryRetriever
from langchain.callbacks.tracers import ConsoleCallbackHandler
from get_vector_db import get_vector_db

LLM_MODEL = os.getenv('LLM_MODEL', 'mistral')

api_key = os.getenv('MISTRAL_API_KEY')

logger = logging.getLogger(__name__)

# Function to get the prompt templates for generating alternative questions and answering based on context
def get_prompt():
    QUERY_PROMPT = PromptTemplate(
        input_variables=["question"],
        template="""You are an AI language model assistant. Your task is to generate five
        different versions of the given user question to retrieve relevant documents from
        a vector database. By generating multiple perspectives on the user question, your
        goal is to help the user overcome some of the limitations of the distance-based
        similarity search. Provide these alternative questions separated by newlines.
        Original question: {question}""",
    )

    template = """Answer the question based ONLY on the following context:
    {context}
    Question: {question}
    """

    prompt = ChatPromptTemplate.from_template(template)

    return QUERY_PROMPT, prompt

# Main function to handle the query process
def query(input):
    if input:
        # Initialize the language model with the specified model name
        llm = ChatOllama(model=LLM_MODEL)
        # Get the vector database instance
        db = get_vector_db()
        # Get the prompt templates
        QUERY_PROMPT, prompt = get_prompt()

        # Set up the retriever to generate multiple queries using the language model and the query prompt
        retriever = MultiQueryRetriever.from_llm(
            db.as_retriever(), 
            llm,
            prompt=QUERY_PROMPT
        )

        # Define the processing chain to retrieve context, generate the answer, and parse the output
        chain = (
            {"context": retriever, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )

        response = chain.invoke(input)
        
        return response

    return None

def run_mistral(client, user_message, model="mistral-large-latest"):
    messages = [
        {
            "role": "user", "content": user_message
        }
    ]
    chat_response = client.chat.complete(
        model=model,
        messages=messages
    )
    return (chat_response.choices[0].message.content)


# Alternative query
def test1query(input):
    if input:
        client = Mistral(api_key=api_key)

        # Get the vector database instance
        db = get_vector_db()

        #Search the DB.
        results = db.similarity_search_with_score(input, k=5)
        context = "\n\n---\n\n".join([doc.page_content for doc, _score in results])

        # PROMPT = """
        # Answer the question based only on the following context:
        # {context}
        # ---
        # Answer the question based on the above context, If the above context does 
        # not have any information about the question asked, Please tell that you do not have 
        # any information regarding the question asked: {question}
        # """
        PROMPT = f"""
        Context information is below.
        ---------------------
        {context}
        ---------------------
        Given the context information and not prior knowledge, answer the query.
        Query: {input}
        Answer:
        """

        response = run_mistral(client, PROMPT)



        #prompt_template = ChatPromptTemplate.from_template(PROMPT)
        #prompt = prompt_template.format(context=context, question=input)

        #response = llm.invoke(prompt, config={'callbacks': [ConsoleCallbackHandler()]})

        #return {'temp': 'temp'}
        return response

    return None