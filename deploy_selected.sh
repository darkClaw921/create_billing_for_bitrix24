#!/bin/bash
# Проверяем наличие terraform
if ! command -v terraform &> /dev/null; then
    echo "Ошибка: Terraform не установлен"
    # exit 1
fi

# Проверяем наличие директории terraform
if [ ! -d "terraform" ]; then
    echo "Ошибка: Директория terraform не найдена"
    # exit 1
fi

# Получаем список доступных функций
functionsFolder=()
echo "Доступные функции:"
i=1
for func_dir in terraform/*/; do
    if [ -d "$func_dir" ]; then
        func_name=$(basename "$func_dir" | tr -d '[:space:]')  # Полностью удаляем все пробелы
        functionsFolder[$i]="$func_name"
        echo "$i) $func_name"
        ((i++))
    fi
done

if [ ${#functionsFolder[@]} -eq 0 ]; then
    echo "Функции для деплоя не найдены"
    # exit 1
fi

# Запрашиваем выбор функции
echo ""
echo "Введите номер функции для деплоя (1-$((i-1))):"
read choice

# Проверяем корректность ввода
if ! [[ "$choice" =~ ^[0-9]+$ ]] || [ "$choice" -lt 1 ] || [ "$choice" -gt $((i-1)) ]; then
    echo "Ошибка: Некорректный выбор"
    # exit 1
fi

# Получаем имя выбранной функции
selected_function=${functionsFolder[$choice]}

func_dir="terraform/${selected_function// /}"  # Убираем пробелы из имени функции

# Проверяем наличие директории перед переходом
if [ ! -d "$func_dir" ]; then
    echo "Ошибка: Не удалось перейти в директорию $func_dir"
    # exit 1
fi

# Удаляем лишние пробелы
selected_function=$(echo "$selected_function" | xargs)
func_dir=$(echo "$func_dir" | xargs)

# Проверяем наличие директории перед переходом
if [ ! -d "$func_dir" ]; then
    echo "Ошибка: Директория $func_dir не найдена"
    # exit 1
fi

# Создаем requirements.txt если есть poetry
if [ -f "$func_dir/pyproject.toml" ]; then
    (cd "$func_dir" && poetry export -f requirements.txt --output requirements.txt)
fi

echo "Выполняется деплой функции: $selected_function"
cd "$func_dir" || { echo "Ошибка: Не удалось перейти в директорию $func_dir"; }

echo "Инициализация Terraform..."
terraform init

if [ $? -eq 0 ]; then
    echo "Применение конфигурации..."
    terraform apply -auto-approve
    if [ $? -eq 0 ]; then
        echo "Функция $selected_function успешно развернута"
    else
        echo "Ошибка при развертывании функции $selected_function"
    fi
else
    echo "Ошибка при инициализации Terraform"
fi

cd ../.. 

# Ожидание перед завершением, чтобы увидеть вывод
echo "Нажмите любую клавишу для выхода..."
read -n 1 -s 

# Не закрываем терминал при ошибках
echo "Скрипт завершен. Вы можете закрыть терминал, когда будете готовы."