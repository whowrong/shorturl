#!/bin/bash

backup_dir=/home/monika/devops/shorturl/database_backup
log_file=/home/monika/devops/shorturl/log/database_backup_file_clean.log

find "$backup_dir" -type f -name "*.sql" -mtime +7 --delete 2>"$log_file"

if [ $? -eq 0 ]; then
  echo "[$(date +%F_%H%M%S)] 删除成功" 2>"$log_file"
else
  echo "[$(date +%F_%H%M%S)] 删除失败" 2>"$log_file"
fi
