"""The one wiring of config and adapters for CLI, MCP server and HTTP server."""
from __future__ import annotations


def build():
    """(orchestrator, store, scoring, ha_notifier); imports are lazy so `--help` and imports stay cheap."""
    from crisis_radar.adapters.notify_console import ConsoleNotifier
    from crisis_radar.adapters.notify_ha import HomeAssistantNotifier
    from crisis_radar.adapters.price_api import PriceApiSource
    from crisis_radar.adapters.research_llm import LLMResearchSource
    from crisis_radar.adapters.store_json import JsonFileStore
    from crisis_radar.application.orchestrator import DailyRunOrchestrator
    from crisis_radar.config import load_scoring, load_sources

    scoring = load_scoring()
    sources_cfg = load_sources()
    cluster_map = {ik: ck for ck, cc in scoring.clusters.items() for ik in cc.indicators}
    store = JsonFileStore()
    ha = HomeAssistantNotifier()
    orch = DailyRunOrchestrator(
        scoring_config=scoring,
        sources_config=sources_cfg,
        sources=[PriceApiSource(sources_cfg, cluster_map), LLMResearchSource(sources_cfg, cluster_map)],
        store=store,
        notifiers=[ConsoleNotifier(), ha],
    )
    return orch, store, scoring, ha
