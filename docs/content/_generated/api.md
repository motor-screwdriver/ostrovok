<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

| Метод | Путь | Что делает | Коды ответа |
| --- | --- | --- | --- |
| `GET` | `/health` | Состояние сервиса и зависимостей | 200, 503 |
| `GET` | `/api/v1/status` | Состояние источников и MCP-серверов для индикатора деградации в UI | 200 |
| `POST` | `/api/v1/search` | Поиск свободным текстом | 200, 422, 503 |
| `GET` | `/api/v1/search/{query_id}` | Обновление выдачи в течение 10 минут без QU, MCP и постановки задач | 200, 404, 422 |
| `POST` | `/api/v1/search/reels` | Выдача для ленты (рилсов) | 200, 422, 503 |
| `GET` | `/api/v1/locations` | Районы и кварталы региона (enum для Query Understanding) | 200 |
| `GET` | `/api/v1/hotels` | listHotels | 200, 422 |
| `GET` | `/api/v1/hotels/{hotel_id}` | getHotel | 200, 404, 422 |
| `POST` | `/api/v1/hotels/{hotel_id}/ask` | Агент по отелю: ответ на вопрос гостя по фактам карточки (LLM, фолбэк на данные) | 200, 404, 422 |
| `GET` | `/api/v1/hotels/{hotel_id}/observations` | listObservations | 200, 404, 422 |
| `GET` | `/api/v1/hotels/{hotel_id}/room-request` | Какой номер просить: сторона здания и этаж под пожелания + готовая просьба на ресепшен (EN/ES/RU) | 200, 404, 422 |
| `GET` | `/api/v1/compare` | compareHotels | 200, 404, 422 |
| `GET` | `/api/v1/catalog/features` | listFeatures | 200 |
| `POST` | `/api/v1/catalog/features` | Новый признак из текстового описания (агент нового признака, асинхронно) | 202, 422 |
| `GET` | `/api/v1/catalog/features/{code}` | getFeature | 200, 404 |
| `GET` | `/api/v1/catalog/requests/{request_id}` | Прогресс создания и расчёта нового признака | 200, 404 |
| `GET` | `/api/v1/hotelier/hotels` | Отели для выбора в демо-кабинете (с числом открытых вопросов) | 200 |
| `GET` | `/api/v1/hotelier/{hotel_id}/questions` | listQuestions | 200, 403, 404, 422 |
| `GET` | `/api/v1/hotelier/questions/{question_id}` | getQuestion | 200, 403, 404, 422 |
| `POST` | `/api/v1/hotelier/questions/{question_id}/answer` | answerQuestion | 202, 403, 404, 409, 422 |
| `GET` | `/api/v1/hotelier/{hotel_id}/facts` | Что система знает об отеле | 200, 403, 404, 422 |
| `GET` | `/api/v1/hotelier/{hotel_id}/passport` | Паспорт отельера — готовность данных и упущенные запросы гостей | 200, 403, 404, 422 |
| `GET` | `/api/v1/hotelier/{hotel_id}/rooms` | Стороны здания и номера на них (форма «номера по сторонам») | 200, 403, 404, 422 |
| `POST` | `/api/v1/hotelier/{hotel_id}/rooms` | Отельер указывает номера всех сторон разом («501–510, 601–612»). Воркер (задача rooms_form) создаёт юниты-номера: каждый наследует значения своего фасада (вид — только с этажа, с которого он виден). Пустая сторона пропускается. | 202, 403, 404, 422 |
| `POST` | `/api/v1/hotelier/{hotel_id}/facts/{feature_code}` | Отельер подтверждает или исправляет значение (становится наблюдением hotelier) | 202, 403, 404, 409, 422 |
