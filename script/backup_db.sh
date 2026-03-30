#!/bin/bash

backup_dir=/home/monika/devops/shorturl/database_backup
user=shorturl
user_password=shorturl123
docker_container=db
database=shorturl
log_file=/home/monika/devops/shorturl/log/database_backup.log
docker_compose_file=/home/monika/devops/shorturl/docker-compose.yml

mkdir -p "$backup_dir"

docker compose -f "$docker_compose_file" exec -T "$docker_container" mariadb-dump -u${user} -p${user_password} "$database" >$backup_dir/shorturl_$(date +%F_%H%M%S).sql 2>$log_file

if [ $? -eq 0 ]; then
  echo "成功导出数据库至$backup_dir目录下" 2>$log_file
  exit 0
else
  echo "导出失败" 2>$log_file
  exit 1
fi
