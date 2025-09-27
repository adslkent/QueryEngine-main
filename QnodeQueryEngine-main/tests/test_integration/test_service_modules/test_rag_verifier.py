from query_engine.service_modules.qnode_query import verify_single_answer, generate_draft_answers, verify_answers
from query_engine.data_modeling.typing_hint import SearchedChunk
import pytest

@pytest.mark.asyncio
async def test_verify_single_answer_1(llm_model_config):
    question = "How can advancements in quantum computing influence the development of user interfaces and user experience in human-computer interaction?"
    answer_draft = "Advancements in quantum computing can influence the development of user interfaces and user experience in human-computer interaction by enabling more complex and efficient data processing capabilities. This could lead to interfaces that can handle larger datasets and provide real-time feedback, enhancing user experience with faster and more responsive systems. Additionally, quantum computing could facilitate the development of more sophisticated algorithms for personalization and adaptive interfaces, improving the way systems understand and anticipate user needs. Furthermore, quantum computing might enable new forms of interaction, such as more advanced simulations or virtual environments, which could transform user experiences in fields like gaming, education, and design."
    rationale = "Quantum computing has the potential to process information at speeds and scales beyond current classical computers, which could significantly enhance the capabilities of user interfaces and user experiences. Although current quantum computers are not yet more efficient than conventional computers, the long-term promise of quantum computing includes solving complex optimization problems and handling large datasets more effectively. This could lead to more responsive and personalized user interfaces. Additionally, quantum computing's ability to simulate complex systems could enable new forms of interaction, such as immersive virtual environments, which would transform user experiences in various applications. However, these advancements depend on overcoming current limitations in quantum hardware and algorithms, as highlighted in the evidence."

    answer = await verify_single_answer(question, answer_draft, rationale, llm_model_config)
    print(answer)
    assert answer is None

@pytest.mark.asyncio
async def test_verify_single_answer_2(llm_model_config):
    question = "How can advancements in quantum computing influence the development of user interfaces and user experience in human-computer interaction?"
    answer_draft = "Advancements in quantum computing can significantly influence the development of user interfaces (UI) and user experience (UX) in human-computer interaction by enabling more complex and efficient data processing, leading to faster and more responsive interfaces. Quantum computing can handle large datasets and complex computations more efficiently than classical computers, which can enhance real-time data processing and analytics capabilities. This can lead to more intuitive and adaptive interfaces that can better predict user needs and preferences, offering personalized experiences. Additionally, quantum computing can improve the performance of AI-driven interfaces, allowing for more sophisticated natural language processing and machine learning algorithms that can enhance user interaction through more accurate voice recognition, image processing, and decision-making capabilities."
    rationale = "Quantum computing has the potential to revolutionize computation by solving classically intractable problems, as evidenced by its ability to handle optimization problems and complex simulations (Evidence 1). This capability can be leveraged in UI/UX design to process large amounts of user data quickly and efficiently, leading to more responsive and adaptive interfaces. Furthermore, the ability of quantum computers to perform complex calculations can enhance AI-driven features in user interfaces, such as natural language processing and machine learning, which are crucial for creating intuitive and personalized user experiences (Evidence 2). As quantum computing progresses, these advancements can be integrated into human-computer interaction to create more seamless and efficient user experiences."

    answer = await verify_single_answer(question, answer_draft, rationale, llm_model_config)
    print(answer)
    assert answer is None

def test_verify_answers(llm_model_config):
    # Simple user prompt
    user_prompt = "What is quantum computing?"

    # Create sample ChunkResult objects (tuples with object_id, chunk_id, chunk_text)
    chunks = [
        (
            "doc1",
            "chunk1",
            "Quantum computing is a type of computation that harnesses quantum mechanics.",
        ),
        (
            "doc1",
            "chunk2",
            "Qubits can exist in multiple states simultaneously due to superposition.",
        ),
        ("doc2", "chunk1", "Classical computing uses bits which can only be 0 or 1."),
        (
            "doc2",
            "chunk2",
            "Quantum computers are expected to solve certain problems much faster than classical computers.",
        ),
    ]

    reranked_chunks = [
        SearchedChunk(object_id=obj_id, chunk_id=chunk_id, text=chunk_text)
        for obj_id, chunk_id, chunk_text in chunks
    ]

    # Define grouped indexes - two groups with 2 chunks each
    grouped_indexes = [
        (0, 1),  # First group: chunks about quantum computing
        (2, 3),  # Second group: chunks comparing classical and quantum
    ]

    results = generate_draft_answers(
        user_prompt=user_prompt,
        grouped_indexes=grouped_indexes,
        reranked_chunks=reranked_chunks,
        llm_model_config=llm_model_config,
        max_workers=7,
    )

    answer_scores = verify_answers(
        question=user_prompt,
        draft_answers=results,
        llm_model_config=llm_model_config,
        max_workers=7,
    )

    sorted_draft_answers = sorted(answer_scores.items(), key=lambda x: x[1]["draft_confidence_score"], reverse=True)

    print(sorted_draft_answers)
    assert False