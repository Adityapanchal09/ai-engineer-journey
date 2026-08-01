import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

#1.Load your notes
NOTES_PATH="notes.txt"

loader=TextLoader(NOTES_PATH,encoding="utf-8")
documents=loader.load()


#2.Splitter Configs

#BASIC — matches what Day 30 did. No explicit separators passed, so
# LangChain uses its default list: ["\n\n", "\n", " ", ""].
basic_splitter=RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=50
)

# SEMANTIC — explicitly prioritizes breaking on sentence boundaries (". ")
# BEFORE falling back to raw spaces. This is the one line of difference
# that matters: the default list jumps straight from "\n" to " ", skipping
# sentence-level splitting entirely.
semantic_splitter=RecursiveCharacterTextSplitter(
    separators=["\n\n","\n",". ",", "," "],
    chunk_size=100,
    chunk_overlap=50
)

basic_chunks=basic_splitter.split_documents(documents)
semantic_chunks=semantic_splitter.split_documents(documents)

print(f"Basic Splitter:{len(basic_chunks)} chunks")
print(f"Semantic Splitter:{len(semantic_chunks)} chunks")
print()

#3.build two seperate FAISS indexes
embeddings=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

basic_store=FAISS.from_documents(basic_chunks,embeddings)
semantic_store=FAISS.from_documents(semantic_chunks,embeddings)

basic_retriever=basic_store.as_retriever(search_kwargs={"k":2})
semantic_retriever=semantic_store.as_retriever(search_kwargs={"k":2})


#4.TEST QUERIES — reuse a few real questions from your Day 30 notes
test_queries=[
    "What is a vector database used for?",
    "How does RAG reduce hallucination?",
    "What is the difference between LangChain and LangGraph?",
]

def ends_cleanly(text:str)->bool:
    """Rough Heurisitc:does this chunk end on a sentence boundary(., !, ?) rather than being cut-off mid-word/mid-sentence"""
    stripped=text.strip()
    return stripped.endswith((".","!","?",":",'"'))


#5.RUN THE COMPARISON
for query in test_queries:
    print("=" * 80)
    print(f"QUERY: {query}")
    print("=" * 80)

    basic_results=basic_retriever.invoke(query)
    semantic_results=semantic_retriever.invoke(query)

    print("\n--- BASIC chunking results ---")
    for i, doc in enumerate(basic_results):
        clean = ends_cleanly(doc.page_content)
        print(f"[{i+1}] (ends cleanly: {clean}) {doc.page_content[:200]}...")
 
    print("\n--- SEMANTIC chunking results ---")
    for i, doc in enumerate(semantic_results):
        clean = ends_cleanly(doc.page_content)
        print(f"[{i+1}] (ends cleanly: {clean}) {doc.page_content[:200]}...")
 
    print()
 
# ---------------------------------------------------------------------------
# 6. AGGREGATE "CLEAN ENDING" RATE ACROSS ALL CHUNKS
# ---------------------------------------------------------------------------
# A rough proxy for "how often does this splitter cut off mid-thought?"
 
basic_clean_rate = sum(ends_cleanly(c.page_content) for c in basic_chunks) / len(basic_chunks)
semantic_clean_rate = sum(ends_cleanly(c.page_content) for c in semantic_chunks) / len(semantic_chunks)
 
print("=" * 80)
print("SUMMARY")
print("=" * 80)
print(f"Basic splitter    — chunks ending cleanly: {basic_clean_rate:.1%}")
print(f"Semantic splitter — chunks ending cleanly: {semantic_clean_rate:.1%}")
 






