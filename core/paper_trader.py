# AzrioTrade AI
# Database Connected Paper Trader


from core.database import (
    save_paper_trade,
    update_paper_trade,
    close_paper_trade,
    get_open_trade
)



import datetime





balance = 1000.0





def open_trade(side, price, stop_loss, take_profit):


    existing = get_open_trade()


    if existing:

        return False




    save_paper_trade(

        side,

        price,

        stop_loss,

        take_profit

    )



    print(

        "📈 PAPER TRADE OPEN:",

        {

            "side": side,

            "entry": price,

            "stop_loss": stop_loss,

            "take_profit": take_profit

        },

        flush=True

    )



    return True








def update_position(price):


    trade = get_open_trade()



    if not trade:

        return None



    side = trade[1]

    entry = trade[2]



    if side == "LONG":

        profit = price - entry


    else:

        profit = entry - price





    update_paper_trade(

        price,

        profit

    )



    return {


        "side": side,

        "entry": entry,

        "current_price": price,

        "floating_profit": round(

            profit,

            2

        )

    }









def check_trade(price):


    trade = get_open_trade()



    if not trade:

        return None




    side = trade[1]

    entry = trade[2]

    stop = trade[4]

    target = trade[5]





    if side == "LONG":


        if price <= stop:

            return close_trade(

                price,

                "STOP LOSS"

            )


        if price >= target:

            return close_trade(

                price,

                "TAKE PROFIT"

            )






    if side == "SHORT":


        if price >= stop:

            return close_trade(

                price,

                "STOP LOSS"

            )


        if price <= target:

            return close_trade(

                price,

                "TAKE PROFIT"

            )



    return None








def close_trade(price, reason):


    trade = get_open_trade()



    if not trade:

        return None



    side = trade[1]

    entry = trade[2]





    if side == "LONG":

        profit = price - entry


    else:

        profit = entry - price





    close_paper_trade(

        profit

    )





    result = {


        "side": side,

        "entry": entry,

        "exit": price,

        "profit": round(

            profit,

            2

        ),

        "reason": reason,

        "time": str(

            datetime.datetime.now()

        )

    }



    print(

        "💰 PAPER TRADE CLOSED:",

        result,

        flush=True

    )



    return result







def get_status():


    trade = get_open_trade()



    position = None



    if trade:


        position = {


            "side": trade[1],

            "entry": trade[2],

            "current_price": trade[3],

            "stop_loss": trade[4],

            "take_profit": trade[5],

            "profit": trade[6]

        }




    return {


        "balance": balance,


        "position": position

    }