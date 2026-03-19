# cortex/proactive/tagger.py

import json
from cortex.interfaces.llm import TextGenerator

class AutoTagger:
    """SRP: Only generates tags. Nothing else."""

    def __init__(self, generator: TextGenerator):
        self.generator = generator

    def tag(self, title: str, summary: str, content_excerpt: str) -> list:
        prompt = f"""Extract 3-7 topic tags as JSON array of lowercase strings.
Title: {title}
Summary: {summary}
Content: {content_excerpt[:1500]}

Example: ["machine-learning", "python", "data-pipelines"]"""

        try:
            response = self.generator.generate_structured(prompt)
            tags = json.loads(response)
            return tags if isinstance(tags, list) else []
        except (json.JSONDecodeError, ValueError):
            return []