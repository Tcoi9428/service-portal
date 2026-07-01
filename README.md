# Корпоративный веб-портал

Django-портал для компании, которая занимается проектированием, техническим обслуживанием и ремонтом шахтной спецтехники.

## Возможности MVP

- новости компании;
- полезные ссылки и быстрые ресурсы;
- библиотека документации с файлами;
- адресная книга сотрудников;
- фотогалерея объектов, ремонтов и техники;
- заявки на сервисную консультацию;
- админка Django для управления контентом;
- локальное хранение SQLite, static и media;
- настройки через `.env` для последующего переноса на PostgreSQL или SQL Server.

## Быстрый запуск

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

Портал будет доступен по адресу `http://127.0.0.1:8000/`, админка - `http://127.0.0.1:8000/admin/`.

## Настройки окружения

Создайте `.env` рядом с `manage.py`:

```env
SECRET_KEY=replace-me
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

Для PostgreSQL:

```env
DB_ENGINE=postgres
DB_NAME=portal
DB_USER=portal_user
DB_PASSWORD=secret
DB_HOST=localhost
DB_PORT=5432
```

Для SQL Server после установки совместимого backend-драйвера:

```env
DB_ENGINE=mssql
DB_NAME=Portal
DB_USER=portal_user
DB_PASSWORD=secret
DB_HOST=SERVERNAME
DB_PORT=1433
DB_DRIVER=ODBC Driver 17 for SQL Server
```

## Windows Server 2019

Для боевого запуска рекомендуется использовать IIS + wfastcgi или отдельный reverse proxy перед Django, вынести `SECRET_KEY`, `DEBUG=False`, настроить `ALLOWED_HOSTS`, регулярный backup `db.sqlite3`/media или перейти на PostgreSQL/SQL Server.
