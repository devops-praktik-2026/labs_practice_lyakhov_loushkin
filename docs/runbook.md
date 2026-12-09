# Runbook: Восстановление после отказов (Карточка 4.5)

## Сценарий 1: Неверный SHA256 при загрузке новой версии
- **Симптом:** Ansible завершается с ошибкой на задаче `Скачать wheel-пакет из GitHub Release`.
- **Диагностика:** В выводе Ansible ошибка: `The checksum parameter has to be in format...` или `checksum mismatch`.
- **Причина:** Хеш, переданный в `-e release_checksum`, не совпадает с реальным хешем файла в GitHub Release.
- **Порядок восстановления:** 
  1. Взять корректный хеш из файла `SHA256SUMS` в нужном релизе на GitHub.
  2. Запустить `ansible-playbook` с правильным хешем.
  3. *Важно:* Рабочая версия приложения не ломается, так как проверка хеша и загрузка происходят **до** переключения симлинка `current`.

## Сценарий 2: Остановка процесса orders
- **Симптом:** `curl http://127.0.0.1:8101/health` возвращает `Connection refused`.
- **Диагностика:** Выполнить на сервере: `sudo supervisorctl status orders`. Статус будет `STOPPED` или `BACKOFF`.
- **Причина:** Процесс был остановлен вручную или упал из-за нехватки памяти.
- **Порядок восстановления:** 
  1. Выполнить: `sudo supervisorctl start orders`.
  2. Проверить статус: `sudo supervisorctl status orders` (должен быть `RUNNING`).
  3. Проверить `/health` через `curl`.

## Сценарий 3: Ошибка параметров запуска (поврежден .env или конфиг)
- **Симптом:** `supervisorctl status orders` показывает `FATAL` или бесконечный `BACKOFF`. Приложение не отвечает.
- **Диагностика:** Просмотр логов: `sudo supervisorctl tail orders stderr`. Там будет ошибка Python (например, `ModuleNotFoundError`, ошибка порта или `ValidationError` из pydantic).
- **Причина:** Ошибка в файле `/opt/orders/current/.env` или в шаблоне `orders.conf.j2`.
- **Порядок восстановления:**
  1. Если ошибка в `.env`: исправить файл `/opt/orders/current/.env` и выполнить `sudo supervisorctl restart orders`.
  2. Если ошибка глубже: выполнить откат на предыдущую стабильную версию через Ansible (как в Карточке 4.3), что автоматически восстановит корректные конфиги и симлинк.

---
### Полезные команды для диагностики:
- Проверка версии на серверах: `curl -s http://127.0.0.1:8101/health | jq .version`
- Проверка текущего симлинка: `ls -la /opt/orders/current`
- Чтение логов: `sudo supervisorctl tail orders stderr`