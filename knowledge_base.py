# FAQ data matching standard customer support queries
FAQS = {
    "hello": "Hello! How can I assist you today?",
    "hi": "Hi there! What can I help you with?",
    "what is your name": "I am an Intelligent AI Assistant built to answer your questions.",
    "who created you": "I was developed using Python, Flask, and NLP technologies.",
    "what services do you offer": "I can help answer frequently asked questions or look up information on Wikipedia for you!",
    "bye": "Goodbye! Have a great day!"
}

def check_knowledge_base(query):
    normalized_query = query.lower().strip().strip('?')
    return FAQS.get(normalized_query, None)