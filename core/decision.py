# AzrioTrade AI
# Модуль принятия торгового решения


def make_decision(signal, confidence, risk_ok=True):

    decision = "WAIT"
    reason = []


    if not risk_ok:

        decision = "BLOCK"
        reason.append("❌ Риск превышен")

        return {
            "decision": decision,
            "reason": reason
        }


    if signal == "BUY":

        if confidence >= 70:

            decision = "ENTER_LONG"
            reason.append("✓ Сигнал BUY подтверждён")
            reason.append("✓ Уверенность выше 70%")

        else:

            decision = "WAIT"
            reason.append("⚠ Недостаточная уверенность")


    elif signal == "SELL":

        if confidence >= 70:

            decision = "ENTER_SHORT"
            reason.append("✓ Сигнал SELL подтверждён")
            reason.append("✓ Уверенность выше 70%")

        else:

            decision = "WAIT"
            reason.append("⚠ Недостаточная уверенность")


    else:

        decision = "WAIT"
        reason.append("• Нет торгового сигнала")


    return {
        "decision": decision,
        "reason": reason
    }



if __name__ == "__main__":


    result = make_decision(
        signal="BUY",
        confidence=85,
        risk_ok=True
    )


    print("🤖 AzrioTrade Decision Engine")
    print("-" * 40)

    print(
        f"Решение: {result['decision']}"
    )

    print("\nПричины:")

    for item in result["reason"]:
        print(item)