#!/bin/bash

# Конфигурация облака
cloud_id=
folder_id=

# Функция для создания конфигурации terraform для одной функции
create_terraform_config() {
    local function_dir=$1
    # Преобразуем имя функции в формат с дефисами (например, create_billing -> create-billing)
    local function_name=$(basename "$function_dir" | sed 's/_/-/g')
    local target_dir="terraform/$function_name"
    
    # Создаем директорию для terraform конфигурации
    mkdir -p "$target_dir"
    
    # Генерируем user_hash для функции
    local user_hash=$(openssl rand -hex 16)
    
    # Проверяем наличие .env файла
    local env_vars=""
    local description="$function_name"
    if [ -f "$function_dir/.env" ]; then
        while IFS= read -r line; do
            if [[ ! -z "$line" && ! "$line" =~ ^# ]]; then
                key=$(echo "$line" | cut -d '=' -f 1)
                value=$(echo "$line" | cut -d '=' -f 2-)
                # Сохраняем описание из DESCRIPTION если оно есть
                if [ "$key" = "DESCRIPTION" ]; then
                    description=$value
                fi
                env_vars+="         $key = \"$value\"
"
            fi
        done < "$function_dir/.env"
    fi
    
    # Создаем requirements.txt если есть poetry
    if [ -f "$function_dir/pyproject.toml" ]; then
        (cd "$function_dir" && poetry export -f requirements.txt --output requirements.txt)
    fi
    
    # Создаем zip архив с кодом функции
    echo "Создаем zip архив для $function_name..."
    (cd "$function_dir" && \
     zip -r "$OLDPWD/$target_dir/function.zip" . \
         -x ".*" -x "__pycache__/*" -x "*.pyc" -x "tests/*" -x "test/*" -x ".pytest_cache/*")
    
    if [ ! -f "$target_dir/function.zip" ]; then
        echo "Ошибка: Не удалось создать zip архив для $function_name"
        return 1
    fi
    
    # Создаем main.tf
    cat <<EOF > "$target_dir/main.tf"
terraform {
    required_version = ">= 0.12"
    required_providers {
        yandex = {
            source  = "yandex-cloud/yandex"
            version = "0.90.0"
        }
    }
}

locals {
    cloud_id = "$cloud_id"
    folder_id = "$folder_id"
}

provider "yandex" {
    service_account_key_file = "../../authorized_key.json"
    cloud_id = local.cloud_id
    folder_id = local.folder_id
}

resource "yandex_function" "$function_name" {
    name               = "$function_name"
    description        = "$description"
    user_hash          = "$user_hash"
    runtime            = "python312"
    entrypoint         = "handler.main"
    memory             = "128"
    execution_timeout  = "10"
    environment = {
$env_vars
    }
    tags               = ["terraform"]

    content {
        zip_filename = "function.zip"
    }
}
EOF

    echo "Создана конфигурация Terraform для функции $function_name в $target_dir"
}

# Находим все директории, содержащие handler.py (предполагаем, что это папки с функциями)
find . -type f -name "handler.py" | while read -r handler_path; do
    function_dir=$(dirname "$handler_path")
    create_terraform_config "$function_dir"
done

echo "Создание конфигураций Terraform завершено"