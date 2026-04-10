import anthropic
from .config import config
from .logging import setup_logging

logger = setup_logging()

class AIClient:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def generate_report(self, prompt: str) -> str:
        try:
            message = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                temperature=0.7,
                system="You are a cybersecurity expert generating detailed reports.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            raise

ai_client = AIClient()