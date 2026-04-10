from anthropic import Anthropic
import json
from shared.config import config
from shared.logging import setup_logging

logger = setup_logging()

class AIService:
    def __init__(self):
        self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)

    def generate_report(self, data: list, target: str = None) -> str:
        # Exact prompt as per requirements (assuming this is the prompt)
        prompt = f"""Generate a structured threat intelligence report based on the following cybersecurity data from the last 24 hours. Focus on high-impact threats only. Include Traffic Light Protocol (TLP) markings.

Data: {json.dumps(data, indent=2)}

Target (if specified): {target or 'General'}

Report Structure:
1. Executive Summary
2. Key Findings
3. Threat Analysis
4. Recommendations
5. TLP: RED (if sensitive) or AMBER (if shareable with partners)

Ensure the report is professional and actionable."""

        try:
            message = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                temperature=0.3,
                system="You are a senior cybersecurity analyst generating threat intelligence reports.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Error generating AI report: {e}")
            raise