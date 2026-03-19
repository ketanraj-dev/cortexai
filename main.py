# cortex/main.py

"""
COMPOSITION ROOT PATTERN:
This is the ONLY place where concrete classes are imported
and wired together. Every other module depends only on
interfaces from cortex/interfaces/.

Why this matters:
- Changing SQLite to Postgres = change 2 lines here
- Changing OpenAI to Gemini = change config.yaml
- Adding a new tool = create class + add 1 line here
- Nothing else in the codebase changes
"""

import yaml
import os
import logging
from pathlib import Path
from dataclasses import dataclass

# Interfaces (what everyone depends on)
from cortex.interfaces.llm import TextGenerator, TextEmbedder

# Concrete implementations (only imported HERE)
from cortex.llm.factory import ProviderFactory, LLMConfig
from cortex.storage.sqlite_document_store import SQLiteDocumentStore
from cortex.storage.sqlite_connection_store import SQLiteConnectionStore, SQLiteNoteStore
from cortex.storage.chroma_vector_index import ChromaVectorIndex
from cortex.ingestion.registry import ParserRegistry
from cortex.ingestion.parsers.pdf_parser import PdfParser
from cortex.ingestion.parsers.markdown_parser import MarkdownParser
from cortex.ingestion.parsers.docx_parser import DocxParser
from cortex.ingestion.parsers.html_parser import HtmlParser
from cortex.ingestion.parsers.text_parser import TextParser
from cortex.ingestion.chunker import HierarchicalChunker
from cortex.ingestion.pipeline import IngestionPipeline
from cortex.ingestion.watcher import KnowledgeWatcher
from cortex.retrieval.keyword_search import BM25KeywordSearch
from cortex.retrieval.hybrid import HybridRetriever
from cortex.retrieval.reranker import LLMReranker
from cortex.agent.planner import AgentPlanner
from cortex.agent.executor import AgentExecutor
from cortex.agent.evaluator import ResultEvaluator
from cortex.agent.memory import ConversationMemory
from cortex.agent.tools.search_tool import SearchKnowledgeTool
from cortex.agent.tools.document_tool import ListRecentDocumentsTool, GetDocumentSummaryTool
from cortex.agent.tools.connection_tool import FindConnectionsTool
from cortex.agent.tools.write_tool import WriteNoteTool
from cortex.agent.tools.memory_tool import RecallConversationTool
from cortex.proactive.summarizer import DocumentSummarizer
from cortex.proactive.tagger import AutoTagger
from cortex.proactive.contradiction_detector import ContradictionDetector
from cortex.proactive.connection_discovery import ConnectionDiscovery
from cortex.proactive.orchestrator import IngestionOrchestrator
from cortex.proactive.briefing import BriefingGenerator
from cortex.proactive.scheduler import ProactiveScheduler

logging.basicConfig(level=logging.INFO, format='%(name)s - %(levelname)s - %(message)s')


def build_application(config_path: str = "config.yaml") -> dict:
    with open(config_path) as f:
        config = yaml.safe_load(f)

    llm_config = LLMConfig(
        provider=config['llm']['provider'],
        model=config['llm']['model'],
        api_key_env=config['llm'].get('api_key_env', ''),
        base_url=config['llm'].get('base_url', 'http://localhost:11434'),
        embedding_model=config['llm'].get('embedding_model', '')
    )

    # ============================================================
    # 1. CREATE LLM PROVIDERS (returned as interfaces)
    # ============================================================
    generator: TextGenerator = ProviderFactory.create_generator(llm_config)
    embedder: TextEmbedder = ProviderFactory.create_embedder(llm_config)

    # ============================================================
    # 2. CREATE STORAGE (all behind interfaces)
    # ============================================================
    document_store = SQLiteDocumentStore()
    connection_store = SQLiteConnectionStore()
    note_store = SQLiteNoteStore()
    vector_index = ChromaVectorIndex()

    # ============================================================
    # 3. BUILD PARSER REGISTRY (OCP: add parsers here)
    # ============================================================
    parser_registry = ParserRegistry()
    parser_registry.register(PdfParser())
    parser_registry.register(MarkdownParser())
    parser_registry.register(DocxParser())
    parser_registry.register(HtmlParser())
    parser_registry.register(TextParser())
    # To add epub: parser_registry.register(EpubParser())

    # ============================================================
    # 4. BUILD INGESTION PIPELINE
    # ============================================================
    chunker_config = config.get('chunking', {})
    chunker = HierarchicalChunker(
        max_chunk_tokens=chunker_config.get('max_chunk_tokens', 512),
        overlap_tokens=chunker_config.get('overlap_tokens', 50)
    )
    ingestion_pipeline = IngestionPipeline(
        parser_registry=parser_registry, chunker=chunker,
        embedder=embedder, vector_index=vector_index,
        document_store=document_store
    )

    # ============================================================
    # 5. BUILD RETRIEVAL PIPELINE
    # ============================================================
    keyword_search = BM25KeywordSearch()
    retrieval_config = config.get('retrieval', {})
    hybrid_retriever = HybridRetriever(
        vector_index=vector_index, keyword_search=keyword_search,
        rrf_k=retrieval_config.get('rrf_k', 60)
    )
    reranker = LLMReranker(generator=generator)  # ISP: only needs TextGenerator

    # ============================================================
    # 6. BUILD AGENT TOOLS (OCP: add new tools here)
    # ============================================================
    memory = ConversationMemory()
    tools = {
        "search_knowledge": SearchKnowledgeTool(retriever=hybrid_retriever, embedder=embedder),
        "list_recent_documents": ListRecentDocumentsTool(document_store=document_store),
        "get_document_summary": GetDocumentSummaryTool(
            document_store=document_store, vector_index=vector_index,
            generator=generator, embedder=embedder
        ),
        "find_connections": FindConnectionsTool(
            vector_index=vector_index, generator=generator, embedder=embedder
        ),
        "write_note": WriteNoteTool(note_store=note_store),
        "recall_conversation": RecallConversationTool(memory=memory),
    }

    # ============================================================
    # 7. BUILD AGENT CORE
    # ============================================================
    agent_config = config.get('agent', {})
    planner = AgentPlanner(generator=generator, tools=tools)
    evaluator = ResultEvaluator(generator=generator)
    executor = AgentExecutor(
        planner=planner, evaluator=evaluator, tools=tools,
        generator=generator, memory=memory,
        max_replans=agent_config.get('max_replans', 2)
    )

    # ============================================================
    # 8. BUILD PROACTIVE SYSTEM (SRP: each service = one job)
    # ============================================================
    summarizer = DocumentSummarizer(generator=generator)
    tagger = AutoTagger(generator=generator)
    contradiction_detector = ContradictionDetector(
        generator=generator, embedder=embedder, vector_index=vector_index
    )
    connection_discovery = ConnectionDiscovery(
        generator=generator, embedder=embedder, vector_index=vector_index,
        document_store=document_store, connection_store=connection_store
    )
    ingestion_orchestrator = IngestionOrchestrator(
        summarizer=summarizer, tagger=tagger,
        contradiction_detector=contradiction_detector,
        document_store=document_store, note_store=note_store
    )
    briefing = BriefingGenerator(
        generator=generator, document_store=document_store,
        connection_store=connection_store, note_store=note_store
    )
    scheduler = ProactiveScheduler(
        connection_discovery=connection_discovery,
        briefing_generator=briefing,
        config=config.get('proactive', {})
    )

    # ============================================================
    # 9. BUILD FILE WATCHER (connects ingestion + proactive)
    # ============================================================
    def on_new_file(path: Path):
        document = ingestion_pipeline.ingest(path)
        if document and config.get('proactive', {}).get('on_new_document', True):
            ingestion_orchestrator.on_new_document(document)

    watcher = KnowledgeWatcher(
        supported_extensions=parser_registry.supported_extensions,
        on_file_created=on_new_file,
        on_file_modified=lambda p: ingestion_pipeline.reingest(p)
    )

    return {
        "executor": executor,
        "ingestion_pipeline": ingestion_pipeline,
        "ingestion_orchestrator": ingestion_orchestrator,
        "watcher": watcher,
        "scheduler": scheduler,
        "vector_index": vector_index,
        "document_store": document_store,
        "connection_store": connection_store,
        "connection_discovery": connection_discovery,
        "memory": memory,
        "reranker": reranker,
        "keyword_search": keyword_search,
        "config": config,
    }


if __name__ == "__main__":
    app = build_application()
    
    # Start background services
    watch_dir = app['config'].get('knowledge_base', {}).get('watch_directory', './knowledge')
    Path(watch_dir).mkdir(parents=True, exist_ok=True)
    observer = app['watcher'].start(watch_dir)

    if app['config'].get('proactive', {}).get('enabled', True):
        app['scheduler'].start()

    print("Cortex is running. Starting UI...")
    # Launch Streamlit or CLI here