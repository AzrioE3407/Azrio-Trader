"""
AzrioTrade AI Decision Engine

Central trade decision layer.
Keeps compatibility with existing imports.
"""


class DecisionEngine:

    WEIGHTS = {
        "trend": 20,
        "ema": 15,
        "macd": 15,
        "rsi": 10,
        "adx": 10,
        "atr": 10,
        "volume": 10,
        "market": 10,
    }

    def score(self, factors):
        total = 0
        for key, limit in self.WEIGHTS.items():
            value = factors.get(key, 0)
            value = max(0, min(value, limit))
            total += value
        return total

    def decide(self, signal, factors, confidence=None, risk_ok=True, context_ready=True):
        reasons = []

        if not risk_ok:
            return {
                "decision": "BLOCK",
                "score": 0,
                "confidence": 0,
                "reason": ["Risk manager blocked trade"]
            }

        if not context_ready:
            reasons.append("Market context unavailable")

        score = self.score(factors)
        final_confidence = score if confidence is None else min(score, confidence)

        if signal not in ("BUY", "SELL"):
            reasons.append("No valid signal")

        if final_confidence < 80:
            reasons.append("Confidence below 80")

        if reasons:
            return {
                "decision": "WAIT",
                "score": score,
                "confidence": final_confidence,
                "reason": reasons
            }

        return {
            "decision": "ENTER_LONG" if signal == "BUY" else "ENTER_SHORT",
            "score": score,
            "confidence": final_confidence,
            "reason": [
                "AI confluence confirmed",
                "Risk checks passed"
            ]
        }


def make_decision(signal, confidence, risk_ok=True, context_ready=True, **kwargs):
    engine = DecisionEngine()

    factors = kwargs.get("factors", {
        "trend": 20 if signal in ("BUY", "SELL") else 0,
        "ema": 15,
        "macd": 15,
        "rsi": 10,
        "adx": 10,
        "atr": 10,
        "volume": 10,
        "market": 10,
    })

    return engine.decide(
        signal=signal,
        factors=factors,
        confidence=confidence,
        risk_ok=risk_ok,
        context_ready=context_ready
    )
