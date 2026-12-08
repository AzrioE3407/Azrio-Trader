"""Fail-closed trade decision gate."""
def make_decision(signal, confidence, risk_ok=True, context_ready=False, data_complete=True, position_open=False):
    if position_open:
        return {"decision": "MANAGE_POSITION", "reason": ["Уже есть открытая позиция"]}
    reasons = []
    if not data_complete: reasons.append("Неполные или устаревшие рыночные данные")
    if not context_ready: reasons.append("Не все обязательные источники рынка доступны")
    if not risk_ok: reasons.append("Риск-менеджер запретил вход")
    if signal not in ("BUY", "SELL"): reasons.append("Нет согласованного направленного сигнала")
    if not isinstance(confidence, (int, float)) or confidence < 80:
        reasons.append("Недостаточный score confluence (минимум 80/100)")
    if reasons: return {"decision": "WAIT", "reason": reasons}
    return {"decision": "ENTER_LONG" if signal == "BUY" else "ENTER_SHORT", "reason": ["Все проверки допуска пройдены"]}
