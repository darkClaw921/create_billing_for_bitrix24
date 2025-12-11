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

# Перебираем все поддиректории в terraform
for func_dir in terraform/*/; do
    if [ -d "$func_dir" ]; then
        func_name=$(basename "$func_dir")
        echo "Деплой функции: $func_name"
        
        cd "$func_dir"
        
        echo "Инициализация Terraform..."
        terraform init
        
        if [ $? -eq 0 ]; then
            echo "Применение конфигурации..."
            terraform apply -auto-approve
            
            if [ $? -eq 0 ]; then
                echo "Функция $func_name успешно развернута"
            else
                echo "Ошибка при развертывании функции $func_name"
            fi
        else
            echo "Ошибка при инициализации Terraform для функции $func_name"
        fi
        
        cd ../..
        echo "----------------------------------------"
    fi
done

echo "Деплой завершен" 