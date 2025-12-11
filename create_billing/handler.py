#для загрузки в yandex cloud function
import logging
from pythonjsonlogger import jsonlogger
import json

def extract_braces_content(text):
    result = []
    stack = []
    start_index = -1

    for i in range(len(text)):
        if text[i] == '{':
            if not stack:
                start_index = i  # Начало нового блока
            stack.append('{')
        elif text[i] == '}':
            stack.pop()
            if not stack:  # Конец текущего блока
                result.append(text[start_index:i+1])
    
    return result

class YcLoggingFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super(YcLoggingFormatter, self).add_fields(log_record, record, message_dict)

        try:
            json_str=extract_braces_content(log_record['message'])[0]
            json_str= json_str.strip()
            json_str = json_str.replace("'", '"').replace("None", "null")
            parsed_json = json.loads(json_str)
            log_record['testName'] = parsed_json
        except:
            1+0
        # if isinstance(log_record.get('message'), str) and 'Response:' in log_record['message']:
        #         # Удаляем префикс 'Response: '
        #         json_str = log_record['message'].replace('Response: {', '{')

        #         json_str= json_str.strip()
        #         json_str = json_str.replace("'", '"').replace("None", "null")
    
        #         parsed_json = json.loads(json_str)
        #         # print(parsed_json)
        #         # Добавляем парсенный словарь в лог-запись
        #         log_record['testName'] = parsed_json
            
        log_record['logger'] = record.name
        # log_record['testName']='asd'
        log_record['level'] = str.replace(str.replace(record.levelname, "WARNING", "WARN"), "CRITICAL", "FATAL")

logHandler = logging.StreamHandler()
logFormatter = YcLoggingFormatter('%(message)s %(level)s %(logger)s')
logHandler.setFormatter(logFormatter)

logger = logging.getLogger('fast_bitrix24')
logger.propagate = False
logger.addHandler(logHandler)
logger.setLevel(logging.DEBUG)


from pprint import pprint
from fastApiWork import update_event_local

import asyncio
def prepare_body(event):
    import base64
    from urllib.parse import unquote
    body = event['body']
    print(body)
    body = str(base64.b64decode(body))
    print(body)
    body = str(unquote(body))
    body = body.split('&')
    body[0] = body[0].split("'")[1]
    print(body)
    # ['document_id[0]=crm', 'document_id[1]=CCrmDocumentDeal', 'document_id[2]=DEAL_106', ...]
    
    
    # Создаем пустой словарь
    result_dict = {}

    # Проходим по каждому элементу массива
    for item in body:
        # Разделяем строку на ключ и значение
        key, value = item.split('=', 1)  # Разделяем только на первое вхождение '='
        # Убираем лишние кавычки и пробелы
        key = key.strip()
        value = value.strip().strip("'")  # Убираем одинарные кавычки, если они есть
        # Добавляем в словарь
        result_dict[key] = value

    # Выводим результат
    print(result_dict)
    # {
    #     'document_id[0]': 'crm',
    #     'document_id[1]': 'CCrmDocumentDeal',
    #     'document_id[2]': 'DEAL_106',
    #     ...
    # }


    return result_dict

def main(event, context):

    body = prepare_body(event)
    pprint(body)
    # dealID = body['document_id[2]'].split('DEAL_')[1]
    # print(f'{dealID=}')
    
    asyncio.run(update_event_local(body))
    return 'ОК'