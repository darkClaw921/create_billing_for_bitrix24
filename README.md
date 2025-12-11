# Инструкция по запуску скрипта для terraform

1. Запустить скрипт setup_apro.sh для создания конфигурации terraform для всех функций

```sh
sh setup_apro.sh
```

2. Запустить скрипт deploy_all.sh для развертывания всех функций

```sh
sh deploy_all.sh
```

3. Запустить скрипт deploy_selected.sh для развертывания выбранной функции

```sh
sh deploy_selected.sh
```

Уставовите переменные в setup_apro.sh

Обновление задачи (ONTASKUPDATE), Изменение события календаря (ONCALENDARENTRYUPDATE), Добавление события календаря (ONCALENDARENTRYADD)

## Errors

### Invalid provider registry host

Попробуйте запустить vpn если вы в россии
