# Изменения относительно исходной версии

Исходный коммит: `3beb2b0ae3ef3d1793edf80038c4f7f819e54da4`.

## Добавленные компоненты

| Файл | Назначение |
|------|------------|
| `flaskr/drafts.py` | состояния записи, список черновиков, публикация |
| `flaskr/templates/drafts/index.html` | страница «Мои черновики» |
| `flaskr/templates/drafts/_status_field.html` | поле выбора состояния |
| `flaskr/templates/blog/detail.html` | страница записи |
| `tests/test_drafts.py` | тесты модуля |

## Измененные компоненты

| Файл | Изменение |
|------|-----------|
| `flaskr/schema.sql` | столбец `status` с ограничением значений |
| `flaskr/db.py` | команда `upgrade-db` |
| `flaskr/__init__.py` | подключение модуля черновиков |
| `flaskr/blog.py` | фильтр ленты, сохранение и проверка состояния, страница записи, проверка доступа |
| `flaskr/templates/base.html` | ссылка «Черновики» |
| `flaskr/templates/blog/index.html` | ссылка на страницу записи |
| `flaskr/templates/blog/create.html`, `update.html` | выбор состояния |

## Соответствие заданию

| Требование | Реализация | Проверка (`tests/test_drafts.py`) |
|------------|------------|----------|
| два состояния записи | `schema.sql`, `drafts.py` | `test_draft_is_saved_but_hidden_from_feed`, `test_unknown_status_is_rejected` |
| выбор в редакторе | `_status_field.html` | `test_editor_keeps_current_status` |
| в ленте только опубликованные | `blog.index` | `test_draft_is_saved_but_hidden_from_feed` |
| список своих черновиков | `drafts.index` | `test_drafts_list_contains_only_own_drafts` |
| публикация автором | `drafts.publish` | `test_publish`, `test_other_user_cannot_publish` |
| чужой черновик недоступен | `blog.get_post` | `test_guest_cannot_read_draft`, `test_foreign_draft_is_not_found` |
| сохранность старых записей | `upgrade-db` | `test_upgrade_db_keeps_posts` |

## Собственный вклад

В рамках практики в готовое приложение Flaskr добавлен модуль черновиков публикаций. Выполнено:

- расширена структура базы данных и добавлено обновление существующей базы без потери записей;
- создан модуль `drafts.py` со списком своих черновиков и публикацией;
- в редактор и общую ленту интегрированы состояния записи;
- добавлена страница записи с проверкой доступа к черновикам;
- написаны тесты модуля (15 проверок);
- найдены и исправлены три дефекта, проведено инспектирование кода;
- подготовлена документация проекта.

Регистрация, вход и базовые операции с записями взяты из исходного приложения.

