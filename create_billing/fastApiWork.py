import time
# import redisWork
from fastapi import FastAPI, Request, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi import BackgroundTasks
from pydantic import BaseModel
from pprint import pprint  
from datetime import datetime
from workBitrix import (
    create_billing_for_task,
    create_billing_for_event,
    update_billing_for_event, 
    add_billing_to_event,
    get_calendar_event
)
import asyncio
from dotenv import load_dotenv
import os
# from loguru import logger

# log = logger()
# from loguru import logger
# logger.add("logs/fastApi_{time}.log",format="{time} - {level} - {message}", rotation="100 MB", retention="10 days", level="DEBUG")

load_dotenv()

PORT = os.getenv('PORT')
app = FastAPI(title='pkGroup API', description='A pkGroup API billing')

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

REPORT_ITEM_ID = 159


#TODO
async def update_event_local(request: dict):
    """Обновление сущности"""
    # form_data = await request.form()
    # data = {key: form_data[key] for key in form_data.keys()}
    data= request
    pprint(data)

    event = data.get('event')
    print(f"{event=}")
    
    if event == 'ONCALENDARENTRYADD':
        eventID = data['data[id]']
        print(f"{eventID=}")
        event = await get_calendar_event(eventID)
        # pprint(event)
        billingID= await create_billing_for_event(event=event)
        await add_billing_to_event(eventID=eventID, billingID=billingID)

    elif event == 'ONCALENDARENTRYUPDATE':
        eventID = data['data[id]']
        print(f"{eventID=}")
        event = await get_calendar_event(eventID)
        # pprint(event)
        await update_billing_for_event(event=event)
        

    elif event == 'ONTASKUPDATE':
        taskID = data['data[FIELDS_BEFORE][ID]']
        await create_billing_for_task(taskID=taskID)

    return JSONResponse(content={'message': 'OK'})



if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=int(PORT), log_level="info")