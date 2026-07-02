import wikipediaapi
import nltk
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import threading
from transformers import pipeline
from knowledge_base import FAQS
from database import log_interaction

# Setup Wikipedia API with a user-agent to comply with their policies
wiki = wikipediaapi.Wikipedia(
    user_agent="IntelligentAIApp/1.0 (contact@example.com)",
    language="en"
)

# NLTK resources download lock
nltk_lock = threading.Lock()
nltk_downloaded = False

def download_nltk_resources():
    global nltk_downloaded
    if not nltk_downloaded:
        with nltk_lock:
            if not nltk_downloaded:
                try:
                    nltk.data.find('tokenizers/punkt')
                except LookupError:
                    nltk.download('punkt', quiet=True)
                try:
                    nltk.data.find('corpora/wordnet')
                except LookupError:
                    nltk.download('wordnet', quiet=True)
                try:
                    nltk.data.find('corpora/omw-1.4')
                except LookupError:
                    nltk.download('omw-1.4', quiet=True)
                nltk_downloaded = True

# Lazy loading of Transformers QA pipeline to keep startup fast
qa_pipeline = None
qa_lock = threading.Lock()

def get_qa_pipeline():
    global qa_pipeline
    if qa_pipeline is None:
        with qa_lock:
            if qa_pipeline is None:
                # Using a small, efficient QA model suitable for CPU runtime
                qa_pipeline = pipeline(
                    "question-answering",
                    model="distilbert-base-cased-distilled-squad"
                )
    return qa_pipeline

def preprocess_and_tokenize(text):
    download_nltk_resources()
    lemmatizer = WordNetLemmatizer()
    try:
        tokens = word_tokenize(text.lower())
    except Exception:
        # Fallback to simple split if NLTK tokenization fails
        tokens = text.lower().split()
    cleaned = [lemmatizer.lemmatize(t) for t in tokens if t.isalnum()]
    return set(cleaned)

def find_best_faq_match(user_query, faqs_dict, threshold=0.35):
    user_tokens = preprocess_and_tokenize(user_query)
    if not user_tokens:
        return None, 0.0
    
    best_match = None
    best_score = 0.0
    
    for faq_question in faqs_dict.keys():
        faq_tokens = preprocess_and_tokenize(faq_question)
        if not faq_tokens:
            continue
        
        # Jaccard Similarity: Intersection over Union
        intersection = user_tokens.intersection(faq_tokens)
        union = user_tokens.union(faq_tokens)
        similarity = len(intersection) / len(union)
        
        if similarity > best_score:
            best_score = similarity
            best_match = faq_question
            
    if best_score >= threshold:
        return faqs_dict[best_match], best_score
    return None, best_score

def get_wikipedia_summary(query):
    try:
        page = wiki.page(query)
        if page.exists():
            return page.summary
    except Exception as e:
        print(f"Wikipedia API Error: {e}")
    return None

def get_contextual_answer(user_query, context):
    try:
        nlp_qa = get_qa_pipeline()
        result = nlp_qa(question=user_query, context=context)
        if result and result.get('score', 0) > 0.05:
            # Capitalize first letter of answer for clean output
            answer = result['answer'].strip()
            if answer:
                return answer[0].upper() + answer[1:]
    except Exception as e:
        print(f"Transformers QA Error: {e}")
    return None

def generate_response(user_query):
    if not user_query.strip():
        return "Please ask a valid question.", "System"

    # Step 1: Check local FAQ knowledge base using NLP-based similarity (NLTK)
    faq_answer, similarity_score = find_best_faq_match(user_query, FAQS)
    if faq_answer:
        log_interaction(user_query, faq_answer, "FAQ Match (NLTK)")
        return faq_answer, "FAQ Match (NLTK)"

    # Step 2: Fallback to Wikipedia lookup & Transformers QA
    wiki_context = get_wikipedia_summary(user_query)
    if wiki_context:
        # Try to extract exact answer from Wikipedia context using Transformers QA
        extracted_answer = get_contextual_answer(user_query, wiki_context)
        if extracted_answer:
            log_interaction(user_query, extracted_answer, "Wikipedia AI (Transformers)")
            return extracted_answer, "Wikipedia AI (Transformers)"
        
        # Fallback to first 3 sentences of Wikipedia if QA fails or has low confidence
        sentences = wiki_context.split('. ')
        fallback_summary = ". ".join(sentences[:3]) + "."
        log_interaction(user_query, fallback_summary, "Wikipedia (Fallback)")
        return fallback_summary, "Wikipedia (Fallback)"

    # Step 3: Ultimate fallback
    fallback_response = "I am sorry, I couldn't find a matching answer in the FAQs or on Wikipedia."
    log_interaction(user_query, fallback_response, "Fallback")
    return fallback_response, "Fallback"