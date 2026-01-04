"""RAG pipeline with optional embeddings (sentence-transformers) fallback.

Features:
- If `sentence-transformers` is available, index `.txt` files into embeddings and
  perform vector retrieval via cosine similarity.
- Otherwise, fall back to a simple keyword search over texts.
"""
from pathlib import Path
from typing import Dict, Any, List
import logging
import os
import json
import re

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def strip_markdown_for_tts(text: str) -> str:
    """Remove markdown formatting from text for TTS reading."""
    if not text:
        return text
    
    # Remove bold/italic markers
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)  # **bold**
    text = re.sub(r'\*(.+?)\*', r'\1', text)      # *italic*
    text = re.sub(r'__(.+?)__', r'\1', text)      # __bold__
    text = re.sub(r'_(.+?)_', r'\1', text)        # _italic_
    
    # Remove headers
    text = re.sub(r'^#{1,6}\s*', '', text, flags=re.MULTILINE)
    
    # Remove bullet points and numbered lists
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    
    # Remove code blocks
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    
    # Remove links but keep text
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    
    # Remove extra whitespace and newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    
    return text.strip()


class TravelRAG:
    """RAG for travel info with optional embedding retrieval."""

    def __init__(self, docs_path: str = None, persist_path: str = None):
        # Determine project root
        project_root = Path(__file__).resolve().parent.parent.parent
        
        if docs_path is None:
            docs_path = project_root / "data" / "knowledge"
        if persist_path is None:
            persist_path = project_root / "models" / "rag_embeddings.npz"
            
        self.docs_path = Path(docs_path)
        self.persist_path = Path(persist_path)
        self.docs: List[Dict[str, str]] = []
        self.embeddings = None
        self.embedding_model = None
        self.use_embeddings = False
        self.llm_available = False
        self.llm_model = None

        # Try to import sentence-transformers
        try:
            from sentence_transformers import SentenceTransformer
            import numpy as np

            self.np = np
            self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
            self.use_embeddings = True
            logger.info("SentenceTransformer available — using embedding retrieval")
        except Exception as e:
            logger.info(f"sentence-transformers not available; using keyword fallback: {e}")
            self.use_embeddings = False

        # Try to configure LLM (Ollama local, Azure OpenAI, or OpenAI)
        logger.info("[RAG] Initializing LLM provider...")
        try:
            from dotenv import load_dotenv
            load_dotenv()
            from src.rag.llm_client import LLMClient
            self.llm_client = LLMClient()
            if self.llm_client.client:
                self.llm_available = True
                self.llm_model = self.llm_client.model
                self.llm_provider = self.llm_client.provider
                logger.info(f"[RAG] LLM initialized via {self.llm_provider} with model {self.llm_model}")
            else:
                self.llm_available = False
                logger.warning("[RAG] LLM client failed to initialize.")
        except Exception as e:
            logger.info(f"LLM configuration failed: {e}")
            self.llm_available = False

        # load docs and optionally embeddings
        self._load_docs()
        if self.use_embeddings:
            self._load_or_build_embeddings()

    def _load_docs(self):
        self.docs = []
        if not self.docs_path.exists():
            logger.info("No knowledge folder found; RAG will use fallback answers")
            return

        for txt in sorted(self.docs_path.rglob("*.txt")):
            try:
                text = txt.read_text(encoding="utf-8")
                # Split by double newlines to get chunks/paragraphs
                chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
                
                if not chunks:
                    continue
                    
                for i, chunk in enumerate(chunks):
                    # Use a fragmented path identifier
                    self.docs.append({
                        "path": f"{txt}#chunk{i}", 
                        "text": chunk
                    })
            except Exception:
                continue

    def _load_or_build_embeddings(self):
        # If persisted embeddings exist and match docs count, load them
        try:
            if self.persist_path.exists():
                arr = self.np.load(self.persist_path, allow_pickle=True)
                emb = arr["embeddings"]
                meta = arr["meta"].tolist()
                if len(meta) == len(self.docs):
                    self.embeddings = emb
                    self.meta = meta
                    logger.info(f"Loaded persisted embeddings ({len(self.embeddings)})")
                    return
                else:
                    logger.info("Persisted embeddings count mismatch; rebuilding")

            # Build embeddings
            texts = [d["text"] for d in self.docs]
            if texts:
                self.embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
                self.meta = [d["path"] for d in self.docs]
                # persist
                self.np.savez_compressed(self.persist_path, embeddings=self.embeddings, meta=self.meta)
                logger.info(f"Built and persisted embeddings ({len(self.embeddings)})")
        except Exception as e:
            logger.warning(f"Failed building/loading embeddings: {e}")
            self.use_embeddings = False

    def index_documents(self, docs_path: str = None) -> int:
        self.docs_path = Path(docs_path) if docs_path else self.docs_path
        self._load_docs()
        if self.use_embeddings:
            self._load_or_build_embeddings()
        return len(self.docs)


    def _normalize(self, text: str) -> str:
        """Normalize text: lowercase, remove accents"""
        import unicodedata
        try:
            text = unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('utf-8')
        except Exception:
            pass
        return text.lower()

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve relevant documents using embeddings or keyword fallback"""
        if self.use_embeddings and self.embeddings is not None:
            try:
                # Embedding retrieval
                q_emb = self.embedding_model.encode([query])
                scores = self.np.dot(self.embeddings, q_emb.T).flatten()
                # Get top k indices
                top_indices = scores.argsort()[-top_k:][::-1]
                return [self.docs[i] for i in top_indices]
            except Exception as e:
                logger.warning(f"Embedding retrieval failed: {e}, falling back to keyword")
        
        return self.retrieve_keyword(query, top_k)

    def retrieve_keyword(self, query: str, top_k: int = 3) -> List[Dict]:
        """Simple keyword-based retrieval fallback with scoring boost for title/filename matches"""
        import re
        
        q_norm = self._normalize(query)
        # Tokenize: words and numbers
        query_tokens = set(re.findall(r'\w+', q_norm))
        # Filter: keep tokens > 2 chars OR digits (like "2")
        query_tokens = {t for t in query_tokens if len(t) > 2 or t.isdigit()}
        
        # Mapping Roman numerals to digits for better matching (Hassan II -> Hassan 2)
        if 'ii' in q_norm or '2' in q_norm:
            query_tokens.add('2')
            query_tokens.add('ii')

        scored_docs = []
        for doc in self.docs:
            text_norm = self._normalize(doc["text"])
            path_norm = self._normalize(doc["path"])
            filename = os.path.basename(path_norm)
            
            score = 0
            
            # 1. Content Matching
            for token in query_tokens:
                if token in text_norm:
                    score += 1
            
            # 2. Filename Boosting (Higher weight)
            filename_tokens = set(re.findall(r'\w+', filename))
            for token in query_tokens:
                if token in filename_tokens:
                    score += 5 # High boost for filename match
            
            # 3. Direct Filename string contains (for multi-word matches)
            # e.g. "hassan" in "hassan_ii_casablanca.txt"
            important_tokens = {t for t in query_tokens if t not in ['monument', 'quoi', 'info', 'infos']}
            if important_tokens:
                matches_filename = sum(1 for t in important_tokens if t in filename)
                if matches_filename >= len(important_tokens) / 2:
                    score += 10
                    
            if score > 0:
                scored_docs.append((score, doc))
        
        # Sort by score descending
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        
        top_docs = [d for s, d in scored_docs[:top_k]]
        return top_docs

    def ask(self, question: str = None, top_k: int = 3, language: str = "fr", audio_base64: str = None) -> Dict[str, Any]:
        
        # Case 0: Audio Input (Direct to LLM)
        if audio_base64 and self.llm_available:
            try:
                logger.info("[RAG] Processing audio input with LLM...")
                # ... (existing audio logic)
            except Exception as e:
                logger.error(f"Audio processing failed: {e}")

        # Case 1: Simple text fallback (if LLM fails or is slow)
        if not self.llm_available:
             # ... (existing fallback logic)
             pass

        # Case 2: RAG with LLM
        context_docs = []
        try:
            # Retrieve context
            context_docs = self.retrieve(question, top_k=top_k)
            context_text = "\n\n".join([d["text"] for d in context_docs])
            
            if not context_text:
                # Fallback if no context found
                if language == "fr":
                    return {"answer": "Je n'ai pas trouvé d'information spécifique dans ma base de connaissances."}
                else:
                    return {"answer": "I couldn't find specific information in my knowledge base."}

            # Generate answer - Sanitize context to avoid content filter issues
            safe_context = context_text.replace('\n', ' ').strip()[:2000]  # Limit context size
            
            system_prompt = f"""You are Atlas, a friendly travel guide assistant specializing in Morocco tourism and CAN 2025 football event.
Your role is to provide helpful, accurate tourist information based on the provided context.

IMPORTANT GUIDELINES:
- Respond in 1-2 short sentences maximum.
- Use plain text only, no formatting symbols.
- Be warm, welcoming and professional.
- Only discuss tourism, culture, history and travel.
- Response language: {language}

Tourist Information Context:
{safe_context}
"""
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ]
            
            response = self.llm_client.chat(messages)
            # Clean markdown for TTS
            clean_response = strip_markdown_for_tts(response)
            return {"answer": clean_response}
            
        except Exception as e:
            logger.error(f"RAG generation failed: {e}")
            # Fallback to simple retrieval
            if context_docs:
                return {"answer": f"Voici ce que j'ai trouvé : {context_docs[0]['text'][:200]}..."}
            return {"answer": "Désolé, une erreur est survenue."}

        # Case 0: Audio Input (Direct to LLM) - MOVED DOWN to avoid syntax error in previous edit
        if audio_base64 and self.llm_available:
            try:
                logger.info("[RAG] Processing audio input with LLM...")
                messages = [
                    {"role": "system", "content": "Tu es Atlas, un assistant de voyage expert du Maroc. Réponds de façon concise et chaleureuse."},
                    {
                        "role": "user", 
                        "content": [
                            {"type": "input_audio", "input_audio": {"data": audio_base64, "format": "wav"}}
                        ]
                    }
                ]
                # Note: This assumes the LLM client supports this message structure (e.g. GPT-4o-audio)
                # If using a model that expects text only, this will fail or needs adaptation.
                # For Phi-4-mini-instruct, if it supports audio, it likely follows a similar pattern or needs a specific endpoint.
                # We'll try the standard OpenAI multimodal format.
                
                answer = self.llm_client.chat(messages, max_tokens=256, temperature=0.7)
                return {"answer": answer, "sources": []}
            except Exception as e:
                logger.error(f"Audio processing failed: {e}")
            except Exception as e:
                logger.error(f"Audio processing failed: {e}")
                return {"answer": "Désolé, je n'ai pas pu traiter votre message vocal.", "sources": []}

        if not question or not question.strip():
            return {"answer": "", "sources": []}
        
        question = question.strip()

        if self.use_embeddings and self.embeddings is not None:
            try:
                q_emb = self.embedding_model.encode([question])[0]
                # cosine similarity
                import numpy as np

                sims = (self.embeddings @ q_emb) / (
                    np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(q_emb) + 1e-10
                )
                top_idx = list(np.argsort(sims)[-top_k:][::-1])
                sources = [self.meta[i] for i in top_idx]
                answer_parts = [self.docs[i]["text"][:1000] for i in top_idx]
                answer = "\n\n".join(answer_parts)

                # If LLM available, ask it to synthesize/enrich the answer using retrieved contexts
                if self.llm_available:
                    try:
                        system_prompt = (
                            "You are Atlas, a travel guide for Morocco and CAN 2025. "
                            "CRITICAL: Answer in 1-2 short sentences MAXIMUM. "
                            "Plain text only, NO markdown (no **, #, *, lists). "
                            "Be friendly and concise."
                        )
                        # build content with sources
                        context_blocks = []
                        for idx, src in enumerate(sources):
                            block = f"[source_{idx+1}] {src}\n{answer_parts[idx]}"
                            context_blocks.append(block)

                        user_prompt = (
                            f"Question: {question}\n\n"
                            f"Language: {language}\n\n"
                            "Use the following sources to answer (cite source tags like [source_1]):\n\n"
                            + "\n\n".join(context_blocks)
                        )

                        messages = [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ]

                        logger.info(f"[RAG] LLM provider: {getattr(self, 'llm_provider', None)} — Enriching answer with LLM...")
                        llm_answer = self.llm_client.chat(messages, max_tokens=512, temperature=0.0)
                        # Clean markdown for TTS
                        clean_answer = strip_markdown_for_tts(llm_answer)
                        logger.info(f"[RAG] LLM answer: {clean_answer[:100]}")
                        return {"answer": clean_answer, "sources": sources}
                    except Exception as e:
                        logger.warning(f"LLM enrichment failed: {e}")

                return {"answer": answer, "sources": sources}
            except Exception as e:
                logger.warning(f"Embedding retrieval failed: {e}")

        # 2. Keyword fallback (with smarter threshold)
        q_norm = self._normalize(question)
        import re
        query_tokens = set(re.findall(r'\w+', q_norm))
        # Important tokens only for thresholding
        stopwords = {
            'monument', 'quel', 'quels', 'quelle', 'quelles', 'est', 'sont', 'connais', 'connaissez', 
            'parle', 'moi', 'info', 'infos', 'sur', 'dans', 'au', 'aux', 'le', 'la', 'les', 'un', 'une', 'des',
            'bonjour', 'salut', 'hello', 'vous', 'nous', 'je', 'tu', 'il', 'elle', 'on', 'pour', 'avec', 
            'entendez', 'entendre', 'ecoutez', 'comment', 'allez', 'ca', 'va', 'merci', 's\'il', 'plait',
            'est-ce', 'que', 'qui', 'quoi', 'ou', 'quand', 'pourquoi'
        }
        important_tokens = {t for t in query_tokens if t not in stopwords}
        important_tokens = {t for t in important_tokens if len(t) > 2 or t.isdigit()}

        top_docs = self.retrieve_keyword(question, top_k=1)
        
        # Check if we have a "meaningful" match
        is_strong_match = False
        if top_docs:
            # Re-verify if at least one important token is present
            best_doc_text = self._normalize(top_docs[0]["text"])
            if any(t in best_doc_text or t in self._normalize(top_docs[0]["path"]) for t in important_tokens):
                is_strong_match = True

        if is_strong_match:
            best_doc = top_docs[0]
            answer = best_doc["text"][:1000]
            sources = [best_doc["path"]]
        else:
            # Fallback to general LLM for chat/greetings
            if self.llm_available:
                try:
                    messages = [
                        {"role": "system", "content": "Tu es Atlas, guide touristique du Maroc et de la CAN 2025. RÈGLE CRITIQUE: Réponds en 1-2 phrases courtes MAXIMUM. Texte simple, PAS de markdown (**, #, *, listes). Sois chaleureux et concis."},
                        {"role": "user", "content": question}
                    ]
                    answer = self.llm_client.chat(messages, max_tokens=256, temperature=0.7)
                    # Clean markdown for TTS
                    clean_answer = strip_markdown_for_tts(answer)
                    return {"answer": clean_answer, "sources": []}
                except Exception as e:
                    logger.warning(f"LLM fallback failed: {e}")
            
            answer = "Je n'ai pas de détails spécifiques à ce sujet dans mes documents, mais je peux vous renseigner sur les monuments du Maroc !"
            sources = []

        return {"answer": answer, "sources": sources}

    def ask_stream(self, question: str = None, top_k: int = 3, language: str = "fr", audio_base64: str = None):
        """
        Streaming version of ask(). Yields text chunks.
        """
        if not question or not question.strip():
            yield ""
            return

        question = question.strip()
        sources = []
        
        # 1. Retrieval (Embeddings)
        context_prompt = ""
        if self.use_embeddings and self.embeddings is not None:
            try:
                q_emb = self.embedding_model.encode([question])[0]
                import numpy as np
                sims = (self.embeddings @ q_emb) / (
                    np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(q_emb) + 1e-10
                )
                top_idx = list(np.argsort(sims)[-top_k:][::-1])
                sources = [self.meta[i] for i in top_idx]
                answer_parts = [self.docs[i]["text"][:1000] for i in top_idx]
                
                # Build context prompt
                context_blocks = []
                for idx, src in enumerate(sources):
                    block = f"[source_{idx+1}] {src}\n{answer_parts[idx]}"
                    context_blocks.append(block)
                
                context_prompt = "\n\n".join(context_blocks)
            except Exception as e:
                logger.warning(f"Embedding retrieval failed: {e}")

        # 3. LLM Generation
        if self.llm_available:
            # Sanitize context to avoid content filter issues
            safe_context = context_prompt.replace('\n', ' ').strip()[:2000] if context_prompt else ""
            
            system_prompt = f"""You are Atlas, a friendly travel guide assistant specializing in Morocco tourism and CAN 2025 football event.
Your role is to provide helpful, accurate tourist information.

GUIDELINES:
- Respond in 1-2 short sentences maximum.
- Use plain text only, no formatting.
- Be warm and professional.
- Only discuss tourism, culture, history and travel.
- Response language: {language}"""
            
            user_prompt = question
            
            if safe_context:
                user_prompt = f"Tourist question: {question}\n\nTourist information context:\n{safe_context}"

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
            
            for chunk in self.llm_client.chat_stream(messages, max_tokens=512, temperature=0.7):
                yield chunk
        else:
            yield "Le service LLM est indisponible pour le streaming."


if __name__ == "__main__":
    rag = TravelRAG()
    print("Documents:", len(rag.docs))
    print(rag.ask("Quelle est l'histoire de la Tour Eiffel?"))
