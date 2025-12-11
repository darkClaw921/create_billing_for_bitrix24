import random
from fast_bitrix24 import Bitrix
import os
from dotenv import load_dotenv
from pprint import pprint
from dataclasses import dataclass
from datetime import datetime, timedelta
# import urllib3
import urllib.request
import time
import asyncio
# from helper import get_last_day_of_month
load_dotenv()
webhook = os.getenv('WEBHOOK')
bit = Bitrix(webhook, ssl=False)
import traceback
# from loguru import logger
# logger.add("logs/workBitrix_{time}.log",format="{time} - {level} - {message}", rotation="100 MB", retention="10 days", level="DEBUG")
import logging
logger = logging.getLogger(__name__)
logger.warning('Watch out!')

BILLING_ITEM_ID=os.getenv('BILLING_ITEM_ID')
PROJECT_ITEM_ID=os.getenv('PROJECT_ITEM_ID')
CHECK_HAVE_UPDATE_UP_TASK=os.getenv('CHECK_HAVE_UPDATE_UP_TASK')
CHECK_HAVE_UPDATE_LOWER_TASK=os.getenv('CHECK_HAVE_UPDATE_LOWER_TASK')
BILLING_ID_EVENT=os.getenv('BILLING_ID_EVENT')
BILLING_TRYDOSATRATY=os.getenv('BILLING_TRYDOSATRATY')
BILLING_TRYDOSATRATY_K_OPLATE=os.getenv('BILLING_TRYDOSATRATY_K_OPLATE')
BILLING_DATE_CLOSE=os.getenv('BILLING_DATE_CLOSE')
BILLING_TITLE=os.getenv('BILLING_TITLE')
SOTRYDNIK_ITEM_ID=0 #тут нету

# TODO: нужно как-то получить id проекта автоматически а так можно посомтреть через get
# case ['T99', itemID]:
#ПРОЕКТЫ
# 'T9e_158'
@dataclass
class Lead:
    userName:str
    title:str='TITLE'
    userID:str='UF_CRM_1709220784686'
    photos:str='UF_CRM_1709223951925'
    urlUser:str='UF_CRM_1709224894080'
    messageURL:str='UF_CRM_1709293438392'

    description:str='COMMENTS'

@dataclass
class Deal:
    id:str='ID'
    title:str='TITLE'
    categoryID:str='CATEGORY_ID'
    statusID:str='STATUS_ID'
    comments:str='COMMENTS'
    responsibleID:str='ASSIGNED_BY_ID'

@dataclass
class BillingItem:
    id:str='id'
    title:str=BILLING_TITLE
    # duration:str='UF_CRM9_1713363122'

    # dateClose:str='ufCrm10_1715010793674'
    dateClose:str=BILLING_DATE_CLOSE
    # dateClose:str='ufCrm17Date'
    # entityTypeId:str='ENTITY_TYPE_ID 

    trydozatrary:str=BILLING_TRYDOSATRATY
    trydozatratyKoplate:str=BILLING_TRYDOSATRATY_K_OPLATE
    stavka:str='None'
    project:str=f'parentId{PROJECT_ITEM_ID}'#umbrella
    assigned:str='assignedById'
    # eventID:str='ufCrm17EventId'
    eventID:str=BILLING_ID_EVENT
    
@dataclass
class Task:
    id:str='id'
    title:str='title'
    check_have_update_up:str=CHECK_HAVE_UPDATE_UP_TASK.__str__()
    check_have_update_lower:str=CHECK_HAVE_UPDATE_LOWER_TASK.__str__()
    

@dataclass
class ProjectItem:
    id:str='id'
    title:str='title'
    # duration:str='UF_CRM9_1713363122'
    # dateClose:str='UF_CRM9_1713363093'
    trydozatrary:str='ufCrm10_1715009361575'
    stavka:str='ufCrm15Rates'
    UF_CRM_15_RATES:str='ufCrm15Rates'
@dataclass
class ReportItem:
    # month:str='ufCrm12_1715167326269'
    # month:str='ufCrm12_1715167326269'
    # trydozatrary:str='ufCrm12_1715167372937'
    trydozatrary:str='ufCrm27Durationfact' 
    trydozatratyKoplate:str='ufCrm27Durationfactbillable'
    # UF_CRM_27_DURATIONFACTBILLABLE:str='ufCrm27Durationfactbillable'
    countBilling:str='ufCrm27Billingsamount'
    startDate:str='begindate',
    closeDate:str='closedate',

@dataclass
class Calendar:
    id:str='ID'
    title:str='NAME'
    duration:str='DT_LENGTH'
    project:str='UF_CRM_CAL_EVENT'

@dataclass
class User:
    id:str='ID'
    name:str='NAME'
    lastName:str='LAST_NAME'
    secondName:str='SECOND_NAME'
    active:str='ACTIVE'
    email:str='EMAIL'
    department:str='UF_DEPARTMENT'
    lastProject:str='UF_USR_1716303188461'


#TODO
async def update_billing(billingID:str, fields:dict):
    await bit.call('crm.item.update', items={'entityTypeId':BILLING_ITEM_ID, 
                                       'id': billingID, 
                                       'fields':fields})
    return 0

#TODO
async def get_task(taskID):
    task = await bit.call('tasks.task.get', items={'taskId': taskID, 'select':['*','UF_CRM_TASK','TITLE']}, raw=True)
    task=task['result']['task']
    # pprint(task)
    return task


#TODO
async def create_billing_item(fields:dict):
    logger.debug(f'Создаем биллинг на основании {fields=}')
    id1= await bit.call('crm.item.add', items={'entityTypeId':BILLING_ITEM_ID, 'fields':fields})
    print(f'{id1=}')
    id1=id1['id']

    return id1



#TODO
def convert_hex_to_decimal(hex_string: str) -> int:
    """
    Преобразует строку в формате 'TXXX' из шестнадцатеричной системы в десятичную.
    
    Args:
        hex_string (str): Строка в формате 'TXXX' (например, 'T422')
        
    Returns:
        int: Десятичное число (например, 1058)
        
    Raises:
        ValueError: Если входная строка имеет неверный формат
    """
    if not hex_string.startswith('T'):
        raise ValueError("Строка должна начинаться с 'T'")
    
    # Извлекаем шестнадцатеричное число после 'T'
    hex_part = hex_string[1:]
    
    # Преобразуем шестнадцатеричное число в десятичное
    decimal_number = int(hex_part, 16)
    
    return decimal_number
#TODO
async def create_billing_for_event(event:dict):


    # project=get_item(projectIDtask)  
    # pprint(project)
    # try:
    try:
        event=event['order0000000000']
    except:
        1+0
    projectIDtask=event.get('UF_CRM_CAL_EVENT') # T89_13

    # projectIDtask=event.get('UF_CRM_CAL_EVENT') # T89_13
    print(f'{projectIDtask=}')
    if projectIDtask is False: return 0
        # projectLastID=get_last_project_for_sotrudnik(event['CREATED_BY'])
        # projectIDtask=f'T9e_{projectLastID}' # T89 просто для целосности данных
        # update_event(event['ID'], {'UF_CRM_CAL_EVENT': [projectIDtask]})
    else:
        projectIDtask=projectIDtask[0]
    
    typeItem=projectIDtask.split('_')[0]
    typeItem=convert_hex_to_decimal(hex_string=typeItem)
    if int(typeItem) != int(PROJECT_ITEM_ID): return 0

    duration=event['DT_LENGTH']
    duration=duration/3600

    duration=round(duration, 2)

    title=event['NAME']
    dateClose=event['DATE_FROM']

    
    dateClose=dateClose.split(' ')[0].split('.')
    dateClose=f"{dateClose[2]}-{dateClose[1]}-{dateClose[0]}T00:00:00"

    ATTENDEES_CODES=event['ATTENDEES_CODES']
    for code in ATTENDEES_CODES:
        try:
            code.startswith('U')
        except:
            code='U'+event['CREATED_BY']

        if code.startswith('U'):
            userID=code.replace('U','')
            
            fields={
                # BillingItem.assigned: event['CREATED_BY'],
                BillingItem.assigned: userID,
                BillingItem.title: title,
                BillingItem.trydozatrary: duration,
                BillingItem.trydozatratyKoplate: duration,
                BillingItem.dateClose: dateClose,
                BillingItem.project: projectIDtask.split('_')[1],
                BillingItem.eventID: event['ID'],                
            }
            # pprint(fields)
            logger.info(f'{fields=}')
            billingID= await create_billing_item(fields)
            return billingID

#TODO
async def find_billing(assignedID:int, title:str, dateClose:str, eventID:str)->list:
    # dateClose=dateClose.split(' ')[0].split('.')
    # dateClose=f"{dateClose[2]}-{dateClose[1]}-{dateClose[0]}T00:00:00"
    param={'entityTypeId':BILLING_ITEM_ID, \
                                               'filter': {
                                              'assignedById': assignedID,
                                            #   'title':title,
                                              BillingItem.eventID:eventID,
                                            #   BillingItem.dateClose:dateClose
                                              }}
    pprint(param)

    billing = await bit.get_all('crm.item.list', params=param)
    # pprint(billing)
    return billing



#TODO
async def update_billing_for_event(event:dict):
    try:
        event=event['order0000000000']
    except:
        1+0
    projectIDtask=event.get('UF_CRM_CAL_EVENT') # T89_13

    print(f'{projectIDtask=}')
    if projectIDtask is False: return 0
 
    else:
        projectIDtask=projectIDtask[0]

    duration=event['DT_LENGTH']
    duration=duration/3600
    duration=round(duration, 2)

    title=event['NAME']
    dateClose=event['DATE_FROM']
    # pprint(event)
    # print(f'{dateClose=}')

    
    dateClose=dateClose.split(' ')[0].split('.')
    dateClose=f"{dateClose[2]}-{dateClose[1]}-{dateClose[0]}"
    eventID=event['ID']
    ATTENDEES_CODES=event['ATTENDEES_CODES']
    for code in ATTENDEES_CODES:
        try:
            code.startswith('U')
        except:
            code='U'+event['CREATED_BY']

        if code.startswith('U'):
            userID=code.replace('U','')
            logger.info(f'Ищем биллинг assignedID={userID}, {title=}, {dateClose=}')
            billing = await find_billing(assignedID=userID, title=title, dateClose=dateClose, eventID=event['ID'])
            # logger.info(f'Нашли {billing=}')
            if billing==[]:
                
                fields={
                    # BillingItem.assigned: event['CREATED_BY'],
                    BillingItem.assigned: userID,
                    BillingItem.title: title,
                    BillingItem.trydozatrary: duration,
                    BillingItem.trydozatratyKoplate: duration,
                    BillingItem.dateClose: dateClose,
                    BillingItem.project: projectIDtask.split('_')[1],
                    BillingItem.eventID: eventID,
                }
                # pprint(fields)
                logger.info(f'Нет такого биллига создаем биллинг "{title}" на {dateClose}')
                try:

                    billingID=await create_billing_item(fields=fields)
                    if billingID is not None:
                        await add_billing_to_event(eventID=eventID, billingID=billingID)
                except Exception as e:
                    logger.error(f'не удалось создать биллинг "{title}" {e}')
                    logger.error(traceback.format_exc())
                    logger.error(traceback.print_exc())
                    
                    
            else:
                fields={
                    # BillingItem.assigned: event['CREATED_BY'],
                    # BillingItem.assigned: userID,
                    BillingItem.title: title,
                    BillingItem.trydozatrary: duration,
                    BillingItem.trydozatratyKoplate: duration,
                    BillingItem.dateClose: dateClose,
                    BillingItem.project: projectIDtask.split('_')[1],
                }
                # print('Есть такой человек обновляем биллинг')
                logger.info(f'Есть такой биллинг обновляем "{title}" на {dateClose}')
                try:
                    # logger.warning(billing)
                    await update_billing(billing[0]['id'], fields=fields)
                    await add_billing_to_event(eventID=eventID, billingID=billing[0]['id'])
                    
                except Exception as e:
                    logger.error(f'не удалось обновить биллинг "{title}" {e}')
                    logger.error(traceback.format_exc())
                    logger.error(traceback.print_exc())
                    
                

   
    pass



#TODO
async def get_calendar_event(eventID:str):
    # randomSecond=random.randint(2, 4)
    # time.sleep(randomSecond)
    try:
        event = await bit.call('calendar.event.getbyid', items={'id': eventID}, raw=True)
        return event['result']
    except Exception as e:
        print(e)
        print(f"не удалось получить эвент для {eventID}")
        return -1 
    # return event


#TODO
async def add_billings_to_task(taskID:int, taskCrm:list, billings:list):
    #переводим биллинг в 16 ричную систему
    hexBilling = hex(int(BILLING_ITEM_ID))[2:]
    # billings=[f'Tad_{i}' for i in billings]
    billings=[f'T{hexBilling}_{i}' for i in billings]
    

    # task=get_task(taskID) 
    # crm=task['ufCrmTask']
    taskCrm.extend(billings)
    firlds={'UF_CRM_TASK':taskCrm}
    pprint(firlds)
    task = await bit.call('tasks.task.update', {'taskId': taskID, 'fields':firlds}, raw=True)
    # ['result']
#TODO
async def create_billing_for_task(taskID:int):
    hexProject = hex(int(PROJECT_ITEM_ID))[2:]
    task=await get_task(taskID)
    pprint(task)
    if task['closedDate'] is None :
        return 0
    if task[Task.check_have_update_lower] == '1':
        return 0
    
    durationFact=float(task['durationFact'])
    if  task['durationType'] == 'days':
        durationFact=durationFact/60
    else:
        durationFact=durationFact/3600
    
    durationFact=round(durationFact, 2)

    users=task['accomplices']
    users.append(task['responsibleId'])

    title=task['title']
    
    dateClose=task['closedDate'].split('T')[0]+'T00:00:00'
    # dateClose=task['closedDate']
    if not str(task['ufCrmTask'][0].split('_')[0]).startswith(f'T{hexProject}'):
        return 0
    projectID=task['ufCrmTask'][0].split('_')[1]

    billings=[]
    for user in users:
        fields={
            BillingItem.title: title,
            BillingItem.trydozatrary: durationFact,
            BillingItem.trydozatratyKoplate: durationFact,
            BillingItem.assigned: user,
            BillingItem.dateClose: dateClose,
            BillingItem.project: projectID,
        }
        pprint(fields)
        task=await get_task(taskID)
        
        if task[Task.check_have_update_lower] == '1':
            return 0
        
        billingID= await create_billing_item(fields)
        print(f'{billingID=}')
        billings.append(billingID)
    
    fields={Task.check_have_update_up:'1'}
    pprint(fields)
    await bit.call('tasks.task.update', {'taskId': taskID, 'fields':fields})
    task=await get_task(taskID)
    pprint(task)
    await add_billings_to_task(taskID=taskID, taskCrm=task['ufCrmTask'], billings=billings)
    
    

#TODO
async def add_billing_to_event(eventID:str, billingID:str):
    event=await get_calendar_event(eventID)
    pprint(event)

    billingIDHex=hex(int(BILLING_ITEM_ID))[2:]
    print(f'{billingIDHex=}')
    billingID=f'T{billingIDHex}_{billingID}'
    crmFields=event.get('UF_CRM_CAL_EVENT')
    pprint(crmFields)
    if billingID in crmFields:
        return 0
    if crmFields is None or crmFields==[]:
        crmFields=[]
    
        crmFields.append(billingID)
    
    elif billingID not in crmFields:
        crmFields.append(billingID)
    
    
    print(f'{crmFields=}')
    # 1/0
    params={
        'ownerId':1, 
        'type':'company', 
        'id':eventID, 
        # 'UF_CRM_CAL_EVENT':[enityID], 
        # 'name':'test2', 
        'crm_fields':crmFields,
        # 'UF_CRM_CAL_EVENT_ID':enityID
        }
    events = await bit.call('calendar.event.update', params)
    pprint(events)

import asyncio

async def main2():
    await add_billing_to_event(eventID='2', billingID=8)
    a= await get_calendar_event('2') 
    pprint(a)

async def main():
   
    WEBHOOK = os.getenv('WEBHOOK')
    global bit
    bit=Bitrix(WEBHOOK,ssl=False)
    event=await get_calendar_event('3118')
    # event=event['order0000000000']
    pprint(event)
    # 1/0
    # eventID=await create_billing_for_event(event)
    eventID=await update_billing_for_event(event)
    print(f'{eventID=}')
    event1=await get_calendar_event(eventID=eventID)
    pprint(event1)
    print('done')

if __name__ == '__main__':
    # create_billing_for_task(153)
    # a=bit.call('tasks.task.getFields', raw=True)
    # pprint(a)
    # asyncio.run(find_billing(assignedID='23',
    #                          title='тест2',
    #                          dateClose='2024-05-23'))
    # pass
    # eventt=asyncio.run(get_calendar_event('2'))
    # pprint(eventt)
    # asyncio.run(main())
    
    asyncio.run(main2())
    # pprint(event)
    # asyncio.run(create_billing_for_event(event=event))
    # billing= find_billing(11, 'Пример Ratio', '2024-07-26')
    # pprint(billing)
    
    # get_item(23)

    # item=bit.call('crm.item.get', items={'entityTypeId':BILLING_ITEM_ID,'id':'437' }, raw=True)
    # pprint(item)


