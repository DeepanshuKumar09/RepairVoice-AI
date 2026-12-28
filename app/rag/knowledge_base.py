from pathlib import Path
import re

from app.intelligence.llm import get_llm


class RepairKnowledgeBase:

    def __init__(self):
        project_root = Path(__file__).resolve().parents[2]

        self.faq_path = (
            project_root / "data" / "knowledge_base" / "repair_faq.txt"
        )

        self.documents = self.load_faq()

        self.stop_words = {
            "the", "is", "a", "an", "and", "or", "of", "to",
            "for", "in", "on", "my", "i", "me", "can", "you",
            "what", "how", "much", "does", "do", "will", "your",
            "please", "tell", "about", "it", "this", "that",
            "are", "be", "with", "have", "has"
        }

        self.synonyms = {
            "fridge": "refrigerator",
            "ac": "airconditioner",
            "conditioner": "airconditioner",
            "washer": "washingmachine",
            "cost": "price",
            "charges": "price",
            "fee": "price",
            "amount": "price",
            "rates": "price",
        }

    def load_faq(self):
        if not self.faq_path.exists():
            raise FileNotFoundError(
                f"FAQ file not found: {self.faq_path}"
            )

        content = self.faq_path.read_text(encoding="utf-8")

        # Split FAQ into individual numbered sections.
        sections = re.split(
            r"(?=^\d+\.\s)",
            content,
            flags=re.MULTILINE
        )

        documents = [
            section.strip()
            for section in sections
            if re.match(r"^\d+\.\s", section.strip())
        ]

        return documents

    def tokenize(self, text):
        words = re.findall(r"[a-zA-Z]+", text.lower())

        normalized = []

        for word in words:
            if word in self.stop_words:
                continue

            normalized.append(
                self.synonyms.get(word, word)
            )

        return set(normalized)

    def is_pricing_question(self, question):
        keywords = {
            "price", "cost", "charge", "charges",
            "fee", "fees", "amount", "estimate",
            "expensive", "payment", "rate"
        }

        question_words = set(
            re.findall(r"[a-zA-Z]+", question.lower())
        )

        return bool(question_words.intersection(keywords))

    def retrieve_faq(self, question):

        question_words = self.tokenize(question)

        if not question_words:
            return None

        best_document = None
        best_score = 0

        for document in self.documents:

            document_words = self.tokenize(document)

            common_words = question_words.intersection(
                document_words
            )

            score = len(common_words) / len(question_words)

            if score > best_score:
                best_score = score
                best_document = document

        if best_score < 0.30:
            return None

        return {
            "content": best_document,
            "score": round(best_score, 2)
        }

    @staticmethod
    def extract_response_text(response):

        content = response.content

        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            text_parts = [
                item["text"]
                for item in content
                if isinstance(item, dict) and item.get("type") == "text"
            ]

            return "\n".join(text_parts).strip()

        return str(content)

    def answer_question(self, question):

        # Pricing must always be escalated.
        if self.is_pricing_question(question):
            return {
                "status": "handoff",
                "answer": (
                    "Repair costs depend on the appliance, fault, "
                    "and spare parts. I don't have confirmed prices "
                    "available, so I'll forward your question "
                    "to human support."
                ),
                "reason": "Exact repair pricing is unavailable."
            }

        retrieved = self.retrieve_faq(question)

        if retrieved is None:
            return {
                "status": "handoff",
                "answer": (
                    "I don't have reliable information about that. "
                    "I'll forward your question to human support."
                ),
                "reason": "Information not found in the knowledge base."
            }

        prompt = f"""
You are a customer support assistant for a home appliance
repair service.

Answer the customer's question using ONLY the FAQ information
provided below.

Rules:
1. Do not invent information.
2. Do not provide prices or estimates.
3. Keep the response short and customer-friendly.
4. If the FAQ does not answer the question, say the information
   is unavailable and recommend human support.

FAQ INFORMATION:
{retrieved["content"]}

CUSTOMER QUESTION:
{question}

CUSTOMER-FACING ANSWER:
"""

        try:
            llm = get_llm()
            response = llm.invoke(prompt)

            answer = self.extract_response_text(response)

            return {
                "status": "answered",
                "answer": answer,
                "source": retrieved["content"],
                "retrieval_score": retrieved["score"]
            }

        except Exception as error:
            return {
                "status": "handoff",
                "answer": (
                    "I'm unable to retrieve an answer right now. "
                    "I'll forward your question to human support."
                ),
                "reason": f"Knowledge base response failed: {str(error)}"
            }


knowledge_base = RepairKnowledgeBase()