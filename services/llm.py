from langchain_openai import ChatOpenAI
from config.setting import settings
from langchain_core.prompts import ChatPromptTemplate
from .vector_store import VectorService
from utils.format_input import format_input
from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from data.prompt import NOTES_HUMAN_PROMPT, NOTES_SYSTEM_PROMPT, COMBINE_NOTES_HUMAN_PROMPT, COMBINE_NOTES_SYSTEM_PROMPT, PROGRESSIVE_COMBINE_HUMAN_PROMPT, PROGRESSIVE_COMBINE_SYSTEM_PROMPT
from services.note_store import NotesStoreService
from utils.token_usage import RequestTokenUsage
from langchain_google_genai import ChatGoogleGenerativeAI
vector_db = VectorService()
notes_service = NotesStoreService()

class LLM : 
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini",api_key= settings.OPENAI_API_KEY)
        # sirf yeh change karo

        self.llm2 = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=settings.GITHUB_TOKEN,      # GitHub token
            base_url="https://models.inference.ai.azure.com"
        )

        
        self.llm3 = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=settings.GOOGLE_API_KEY
        )
        self.notes_prompt = ChatPromptTemplate.from_messages([
            ('system', NOTES_SYSTEM_PROMPT),
            ('human', NOTES_HUMAN_PROMPT)
        ])
        self.combine_prompt = ChatPromptTemplate.from_messages([
            ('system', COMBINE_NOTES_SYSTEM_PROMPT),
            ('human', COMBINE_NOTES_HUMAN_PROMPT)
        ])
        self.progressive_prompt = ChatPromptTemplate.from_messages([
            ('system', PROGRESSIVE_COMBINE_SYSTEM_PROMPT),
            ('human', PROGRESSIVE_COMBINE_HUMAN_PROMPT)
        ])
        self.str_parser = StrOutputParser()

    def _invoke_with_usage(self, prompt_template, payload: dict, token_usage: RequestTokenUsage | None = None) -> str:
        messages = prompt_template.format_messages(**payload)
        response = self.llm.invoke(messages)

        usage = getattr(response, "usage_metadata", {}) or {}
        if token_usage:
            token_usage.add_llm_usage(
                prompt_tokens=usage.get("input_tokens", 0),
                completion_tokens=usage.get("output_tokens", 0),
                total_tokens=usage.get("total_tokens", 0),
            )

        return response.content

    def generate_note_for_single_chunk(self, chunk: str, token_usage: RequestTokenUsage | None = None) : 
        return self._invoke_with_usage(
            self.notes_prompt,
            {'chunk': chunk},
            token_usage=token_usage,
        )
    
    def _combine_batch(self, notes_batch: list, token_usage: RequestTokenUsage | None = None) -> str:
        joined = "\n\n---\n\n".join(notes_batch)
        return self._invoke_with_usage(
            self.combine_prompt,
            {'all_notes': joined},
            token_usage=token_usage,
        )

    # ─────────────────────────────────────
    # Map Reduce combine
    # ─────────────────────────────────────
    def combine_in_batches_map_reduce(
        self,
        all_notes: list,
        batch_size: int = 5,
        token_usage: RequestTokenUsage | None = None,
    ) -> str:

        # sirf ek note hai toh seedha return karo
        if len(all_notes) == 1:
            return all_notes[0]

        # 10 se kam → direct combine
        if len(all_notes) <= 10:
            print(f"Direct combining {len(all_notes)} notes...")
            return self._combine_batch(all_notes, token_usage=token_usage)

        # 10 se zyada → map reduce
        print(f"Map Reduce — total notes: {len(all_notes)}")

        # Step 1 — batches banao
        batches = [
            all_notes[i:i + batch_size]
            for i in range(0, len(all_notes), batch_size)
        ]

        # Step 2 — har batch combine karo
        batch_results = []
        for i, batch in enumerate(batches):
            print(f"Combining batch {i+1}/{len(batches)}...")
            combined = self._combine_batch(batch, token_usage=token_usage)
            batch_results.append(combined)

        # Step 3 — recursively combine karo jab tak ek na ho jaaye
        print("Final round combining...")
        return self.combine_in_batches(batch_results, batch_size, token_usage=token_usage)

    async def combine_in_batches(self, all_notes, video_id, batch_size=5, token_usage=None) -> str:
        notes_so_far = ""
        total = len(all_notes)

        for i in range(0, total, batch_size):
            batch = all_notes[i:i + batch_size]
            
            
            existing = await notes_service.get_progressive_notes(video_id, i)
            if existing:
                print(f"Progressive DB hit {i} ✅")
                notes_so_far = existing["notes"]
                continue
            
            new_content = "\n\n".join(batch)
            is_last = (i + batch_size) >= total

            takeaways_instruction = (
                "This is the LAST batch. Please add Key Takeaways at the end."
                if is_last else
                "Do NOT add Key Takeaways yet."
            )

            print(f"Progressive {i+1}-{min(i+batch_size, total)}/{total}...")

            notes_so_far = self._invoke_with_usage(
                self.progressive_prompt,
                {
                    'notes_so_far': notes_so_far if notes_so_far else "No notes yet.",
                    'new_content': new_content,
                    'takeaways_instruction': takeaways_instruction
                },
                token_usage=token_usage
            )
            
            await notes_service.save_progressive_notes(video_id, i, notes_so_far)

        return notes_so_far    

    async def generate_notes(
        self,
        chunks: list,
        video_id: str,
        token_usage: RequestTokenUsage | None = None,
    ) : 
        existing_final = await notes_service.get_video_notes(video_id)
        if existing_final:
            print("Final note already in DB — skip ✅")
            return existing_final["final_notes"]
        
        
        all_chunk_notes = []
        for i, chunk in enumerate(chunks):

            existing_chunk = await notes_service.get_chunk_notes(video_id, i)

            if existing_chunk:
                print(f"DB hit — chunk {i+1} ✅")
                all_chunk_notes.append(existing_chunk["notes"])

            else:
                print(f"Processing chunk {i+1}/{len(chunks)}...")
                notes = self.generate_note_for_single_chunk(chunk, token_usage=token_usage)
                await notes_service.save_chunk_notes(video_id, i, notes)
                all_chunk_notes.append(notes)

        # Step 3 — combine karo topic wise headings ke saath
        print("Combining into final structured note...")
        final_notes = await self.combine_in_batches(all_chunk_notes, video_id, token_usage=token_usage)

        # Step 4 — final note DB mein save karo
        await notes_service.save_video_notes(video_id, final_notes)
        print("Final note saved to DB ✅")

        return final_notes
    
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

        
        
