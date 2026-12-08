import threading


from core.monitor import start_monitor
from core.paper_trader import get_status as get_paper_status



bot_running = False

bot_thread = None






def run_monitor():


    global bot_running


    try:


        start_monitor(

            interval=60,

            status_check=lambda: bot_running

        )



    except Exception as error:


        print(

            "MONITOR ERROR:",

            error,

            flush=True

        )


    finally:


        bot_running = False






def start_bot():


    global bot_running

    global bot_thread



    if bot_running:


        return False



    bot_running = True



    bot_thread = threading.Thread(

        target=run_monitor,

        daemon=True

    )



    bot_thread.start()



    return True






def stop_bot():


    global bot_running


    bot_running = False


    print(

        "⏸ AI STOP REQUESTED",

        flush=True

    )


    return True






def get_status():


    return {


        "running": bot_running,


        "paper_trading": get_paper_status()

    }