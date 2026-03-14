import json
from dataclasses import dataclass

import anthropic

import config
from sources.base import Item

_CLIENT: anthropic.Anthropic | None = None

SYSTEM_PROMPT = """\
You are a financial analyst specializing in how political statements and actions affect Bitcoin and cryptocurrency markets.

Your job is to analyze content from or about Donald Trump and determine the likely short-term directional impact on Bitcoin price.

Respond ONLY with valid JSON — no markdown, no explanation outside the JSON object.
"""

USER_TEMPLATE = """\
Analyze this activity and its potential Bitcoin market impact:

SOURCE: {source}
TITLE: {title}
CONTENT: {content}

Respond with this exact JSON structure:
{{
  "direction": "BULLISH" | "BEARISH" | "NEUTRAL",
  "confidence": <integer 1-10>,
  "reasoning": "<2-3 sentences explaining the market impact>",
  "key_factor": "<the single most important factor driving your assessment>"
}}

Classification rules:
- BULLISH (Bitcoin price likely UP): Pro-crypto statements, deregulation, economic stimulus, positive trade deals, stock market optimism, endorsement of digital assets, weakening dollar policy
- BEARISH (Bitcoin price likely DOWN): New tariffs, trade wars, geopolitical conflict escalation, regulatory crackdowns, financial system stress, risk-off sentiment, dollar strengthening
- NEUTRAL: Social commentary, personal attacks on political opponents, entertainment/sports topics, routine administrative actions with no market relevance

Confidence scale:
- 1-4: Weak signal, unlikely to move markets
- 5-6: Moderate signal, may cause minor movement
- 7-8: Strong signal, likely market-moving
- 9-10: Very strong signal, almost certainly market-moving (reserved for major policy announcements)
"""


@dataclass
class MarketSignal:
    direction: str      # "BULLISH" | "BEARISH" | "NEUTRAL"
    confidence: int     # 1-10
    reasoning: str
    key_factor: str


def _client() -> anthropic.Anthropic:
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    return _CLIENT


def analyze(item: Item) -> MarketSignal:
    """Call Claude to assess market impact. Returns NEUTRAL with confidence 0 on error."""
    prompt = USER_TEMPLATE.format(
        source=item.source.replace("_", " ").title(),
        title=item.title,
        content=item.content[:1500],
    )

    try:
        response = _client().messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text.strip()

        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        data = json.loads(raw)
        return MarketSignal(
            direction=data.get("direction", "NEUTRAL").upper(),
            confidence=int(data.get("confidence", 0)),
            reasoning=data.get("reasoning", ""),
            key_factor=data.get("key_factor", ""),
        )
    except json.JSONDecodeError as e:
        print(f"[claude] JSON parse error: {e} | raw: {raw[:200]}")
        return MarketSignal("NEUTRAL", 0, "Parse error", "")
    except Exception as e:
        print(f"[claude] API error: {e}")
        return MarketSignal("NEUTRAL", 0, str(e), "")
