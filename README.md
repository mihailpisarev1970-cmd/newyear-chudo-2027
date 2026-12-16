<div align="center">

# 🎄 Новогоднее чудо 2027

**Образовательная платформа с викторинами, квестами и играми для детей и всей семьи**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![NiceGUI](https://img.shields.io/badge/NiceGUI-2.x-5898D4?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

[🌐 Живой сайт](https://game.pisarev-n8n.ru/)

</div>

---

## 🎯 О проекте

**Новогоднее чудо 2027** — это веб-платформа с новогодними викторинами, сюжетными квестами и тренажёрами для детей, родителей и учителей. Проект объединяет игровую механику, образовательный контент, рейтинг звёзд, личный кабинет и админку для управления заданиями.

Платформа подходит для:

- домашнего использования;
- классных часов и новогодних мероприятий;
- онлайн-игры в компании друзей и семьи;
- тренировки внимания, памяти и скорости реакции.

Главная идея — сделать новогоднее обучение интересным, понятным и безопасным: без рекламы и лишних внешних сервисов.

---

## ✨ Возможности

### Игры и задания

- новогодние викторины;
- интерактивный квест **«Тайна пропавшего дня рождения Деда Мороза»**;
- игра **«Спасение Нового года»**;
- тренажёр **«Лаборатория Снежной Феи»**;
- викторина по рассказу Дмитрия Мордаса **«Зайчик»**;
- прогресс по этапам, звёзды и достижения.

### Пользовательские функции

- регистрация без подтверждения почты;
- вход по email и паролю;
- восстановление пароля по email;
- личный кабинет с прогрессом;
- страница политики конфиденциальности;
- адаптивная вёрстка для мобильных устройств.

### Администрирование

- Django Admin;
- управление викторинами, вопросами и вариантами ответов;
- управление квестами и этапами;
- сброс прогресса пользователей;
- управление публикациями через `published`.

### Технические особенности

- Django как основной backend;
- NiceGUI для главной страницы и страницы «Об авторе»;
- PostgreSQL в production;
- Docker Compose для запуска;
- system nginx и Let's Encrypt;
- gzip и долгосрочное кэширование статики;
- оптимизированные видео и изображения;
- открытый исходный код без секретов в репозитории.
---

## 🧱 Технологии

- **Python 3.12+**
- **Django 5.2**
- **NiceGUI 2.x**
- **PostgreSQL 17**
- **Gunicorn**
- **Docker / Docker Compose**
- **nginx**
- **Let's Encrypt**
- **FFmpeg** для подготовки медиа
- **HTML / CSS / JavaScript** для встроенных игр

---

## 🚀 Быстрый запуск локально

### 1. Клонировать репозиторий

```bash
git clone https://github.com/mihailpisarev1970-cmd/newyear-chudo-2027.git
cd newyear-chudo-2027
```

### 2. Создать виртуальное окружение

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Подготовить `.env`

```powershell
Copy-Item .env.example .env
```

Заполните параметры PostgreSQL и другие значения в `.env`. Файл `.env` не должен попадать в Git.

### 4. Применить миграции

```powershell
python manage.py migrate
python manage.py check
```

### 5. Загрузить стартовые игры

```powershell
python manage.py load_starter_quizzes
python manage.py load_battle_quiz_20
python manage.py load_zaychik_quiz
python manage.py load_film_quiz
```

### 6. Запустить сервисы

Терминал 1 — Django:

```powershell
python manage.py runserver 127.0.0.1:8000
```

Терминал 2 — NiceGUI:

```powershell
python -m frontend.main
```

Откройте:

- http://127.0.0.1:8080 — главная на NiceGUI;
- http://127.0.0.1:8000/accounts/login/ — вход;
- http://127.0.0.1:8000/admin/ — админка.

---

## 🐳 Запуск через Docker Compose

```bash
cp deploy/.env.production.example .env
# отредактируйте .env: задайте секреты, пароль БД и почту
docker compose up -d --build
```

Production-deploy скрипт:

```bash
bash deploy/deploy.sh
```

---

## 🧪 Тесты

Для локальных тестов можно использовать SQLite:

```powershell
$env:DATABASE_ENGINE='sqlite'
.\.venv\Scripts\python.exe manage.py test accounts game
Remove-Item Env:DATABASE_ENGINE
```
---

## 📁 Структура проекта

```text
new_year_2027/
├── accounts/                         # пользователи, регистрация, вход, кабинет
│   ├── templates/accounts/
│   └── views.py
├── config/                           # настройки Django, URLs, middleware
├── game/                             # викторины, квесты, прогресс, админка
│   ├── management/commands/
│   ├── templates/game/
│   └── views.py
├── frontend/                         # NiceGUI: главная и страница «Об авторе»
├── happy.new.year-main/              # игра «Спасение Нового года»
├── den-rozhdeniya-deda-moroza-main/  # квест про Деда Мороза
├── deploy/                           # nginx, SSL, deploy-скрипты
├── docker/                           # entrypoint контейнера Django
├── static/                           # оптимизированные медиа и картинки
├── tests/                            # дополнительные тесты
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## 🔒 Безопасность

В репозитории **нет**:

- `.env`;
- паролей администратора;
- SSH-ключей;
- приватных токенов;
- production-секретов;
- почтовых паролей.

Все секреты задаются через переменные окружения на сервере.

Если секрет был случайно опубликован — его нужно немедленно отозвать и создать новый.

---

## 🗺️ Дорожная карта

- [x] регистрация и вход;
- [x] восстановление пароля;
- [x] личный кабинет;
- [x] викторины и квесты;
- [x] рейтинг и звёзды;
- [x] Django Admin;
- [x] SSL и nginx;
- [x] оптимизация тяжёлых медиа;
- [x] мобильная адаптация;
- [ ] новые образовательные сюжеты;
- [ ] расширение админских метрик;
- [ ] дополнительные языковые версии.

---

## 📄 Лицензия

Проект распространяется под лицензией **MIT**. Подробности — в файле `LICENSE`.

---

## 🔑 Ключевые слова / Keywords

`новогодняя игра`, `викторина`, `квест`, `Дед Мороз`, `Снегурочка`, `образовательная игра`, `детский квест`, `Python`, `Django`, `NiceGUI`, `PostgreSQL`, `Docker`, `nginx`, `Let's Encrypt`, `викторины для детей`, `новогоднее чудо`, `интерактивная игра`, `brain games`, `quiz platform`, `New Year game`, `educational games`

> **SEO:** Новогоднее чудо 2027 — бесплатная образовательная платформа с викторинами, квестами и новогодними играми для детей и всей семьи. Проект на Python, Django и NiceGUI с открытым исходным кодом.

---

<div align="center">

Сделано с ❤️ для детей, родителей и учителей

[⬆ Наверх](#-новогоднее-чудо-2027)

</div>