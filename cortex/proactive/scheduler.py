# cortex/proactive/scheduler.py

from apscheduler.schedulers.background import BackgroundScheduler
import logging

class ProactiveScheduler:
    def __init__(self, connection_discovery, briefing_generator, config: dict):
        self.discovery = connection_discovery
        self.briefing = briefing_generator
        self.config = config
        self.scheduler = BackgroundScheduler()
        self.latest_briefing = None
        self.logger = logging.getLogger("cortex.scheduler")

    def start(self):
        if self.config.get('connection_discovery_interval') == 'daily':
            self.scheduler.add_job(self._discover, 'cron', hour=2)

        time_parts = self.config.get('briefing_time', '09:00').split(':')
        self.scheduler.add_job(self._brief, 'cron',
                              hour=int(time_parts[0]), minute=int(time_parts[1]))
        self.scheduler.start()
        self.logger.info("Proactive scheduler started")

    def _discover(self):
        self.logger.info("Running connection discovery...")
        results = self.discovery.run_session(n_pairs=15)
        self.logger.info(f"Found {len(results)} connections")

    def _brief(self):
        self.logger.info("Generating briefing...")
        self.latest_briefing = self.briefing.generate()

    def get_latest_briefing(self) -> str:
        if not self.latest_briefing:
            self.latest_briefing = self.briefing.generate()
        return self.latest_briefing