# API Contract Documentation

This document provides a complete specification of the REST API endpoints, request parameters, payloads, and response schemas for frontend integration.

---

## General Information & Conventions

### Authentication
* Endpoints marked with **Auth Required: `Yes (CurrentUserId)`** rely on the `CurrentUserId` / `get_current_user` dependency. The frontend must pass valid authentication credentials (e.g., `Authorization: Bearer <token>` header or session cookie, depending on your auth middleware setup) so the backend can resolve the current user automatically.
* Endpoints marked with **Auth Required: `Yes (Admin)`** rely on the `get_admin_user` dependency and require an authenticated user with administrator privileges (`UserRole`).

### Data Types & Formats
* **`date`**: ISO 8601 date string (`YYYY-MM-DD`, e.g., `"2026-11-25"`).
* **`datetime`**: ISO 8601 date-time string (e.g., `"2026-11-25T15:30:00Z"`).
* **`MealType`**: Enum string representing the meal category (e.g., `"breakfast"`, `"lunch"`, `"dinner"`, `"snack"` — verify exact enum values in `db_enums.py`).
* **`UserGender`**: Enum string representing user gender (verify exact enum values in `db_enums.py`).
* **`UserRole`**: Enum string representing user access role (e.g., `"user"`, `"admin"` — verify exact enum values in `db_enums.py`).
* **File Uploads**: Endpoints accepting `UploadFile` expect `multipart/form-data`.

---

## 1. Diary (`/diary`)
Endpoints for managing user food diary records.

### 1.1 Health Check (Teapot)
* **Method:** `GET`
* **Path:** `/diary/teapot`
* **Auth Required:** No
* **Response (`200 OK`):**
```json
{
  "messsage": "Diary is teapot!"
}
```
*(Note: The key `"messsage"` contains three "s" characters in the backend implementation).*

---

### 1.2 Get All Diary Records
Retrieves a paginated list of all diary records.
* **Method:** `GET`
* **Path:** `/diary/`
* **Auth Required:** No
* **Query Parameters:**
  * `limit` (`integer`, optional, default: `10`): Maximum number of records to return.
  * `offset` (`integer`, optional, default: `0`): Number of records to skip.
* **Response (`200 OK`):** `Array<FullDiaryResponse>`
```json
[
  {
    "id": 1,
    "product_name_snapshot": "Oatmeal",
    "product_id": 12,
    "user_id": 5,
    "weight": 150.0,
    "calories_consumed": 550.5,
    "proteins_consumed": 18.0,
    "carbohydrates_consumed": 90.0,
    "fats_consumed": 10.5,
    "meal_type": "breakfast",
    "timestamp": "2026-11-25T08:30:00"
  }
]
```

---

### 1.3 Get Diary Records by Date
Retrieves all diary records for the authenticated user on a specific date.
* **Method:** `GET`
* **Path:** `/diary/date/{date}`
* **Auth Required:** Yes (`CurrentUserId`)
* **Path / Query Parameters:**
  * `date` (`string` / `date`, required in path): Target date in path.
  * `target_date` (`string` / `date`, required in query, format: `YYYY-MM-DD`): Target date passed to the service.
  *(Note to Frontend: Due to a parameter name mismatch between the route `{date}` and function argument `target_date`, FastAPI expects `date` in the URL path AND `target_date` as a query parameter, e.g., `/diary/date/2026-11-25?target_date=2026-11-25`).*
* **Response (`200 OK`):** `Array<FullDiaryResponse>`

---

### 1.4 Get Single Diary Record
Retrieves a specific diary entry by its ID.
* **Method:** `GET`
* **Path:** `/diary/{id}`
* **Auth Required:** No
* **Path Parameters:**
  * `id` (`integer`, required): ID of the diary record.
* **Response (`200 OK`):** `FullDiaryResponse`

---

### 1.5 Create Diary Record
Creates a new diary record.
* **Method:** `POST`
* **Path:** `/diary/`
* **Auth Required:** No
* **Request Body (`application/json`):** `DiaryModel`
```json
{
  "user_id": 5,
  "product_name_snapshot": "Chicken Breast",
  "product_id": 42,
  "weight": 200.0,
  "calories_consumed": 330.0,
  "proteins_consumed": 62.0,
  "carbohydrates_consumed": 0.0,
  "fats_consumed": 7.2,
  "meal_type": "lunch"
}
```
* **Response (`200 OK`):** `FullDiaryResponse`

---

### 1.6 Update Diary Record
Partially updates an existing diary record.
* **Method:** `PATCH`
* **Path:** `/diary/{id}`
* **Auth Required:** No
* **Path Parameters:**
  * `id` (`integer`, required): ID of the diary record to update.
* **Request Body (`application/json`):** `DiaryUpdate` (all fields optional)
```json
{
  "product_id": 45,
  "weight": 250.0,
  "meal_type": "dinner"
}
```
* **Response (`200 OK`):** `FullDiaryResponse`

---

### 1.7 Delete Diary Record
Deletes a diary record by ID.
* **Method:** `DELETE`
* **Path:** `/diary/{id}`
* **Auth Required:** No
* **Path Parameters:**
  * `id` (`integer`, required): ID of the diary record to delete.
* **Response (`200 OK`):** `StatusResonse`
```json
{
  "id": 1,
  "status": "deleted"
}
```

---

## 2. Physical Activity (`/physical_activity`)
Read-only endpoints for retrieving physical activity types and their metabolic ratios.

### 2.1 Health Check (Teapot)
* **Method:** `GET`
* **Path:** `/physical_activity/teapot`
* **Auth Required:** No
* **Response (`200 OK`):**
```json
{
  "messsage": "PhysicalActivity is teapot!"
}
```

---

### 2.2 Get All Physical Activities
Retrieves a paginated list of physical activities.
* **Method:** `GET`
* **Path:** `/physical_activity/`
* **Auth Required:** No
* **Query Parameters:**
  * `limit` (`integer`, optional, default: `10`): Maximum number of items to return.
  * `offset` (`integer`, optional, default: `0`): Number of items to skip.
* **Response (`200 OK`):** `Array<FullPhysicalActivityResponce>`
```json
[
  {
    "id": 1,
    "name": "Sedentary",
    "description": "Little or no exercise, desk job",
    "activity_ratio": 1.2
  }
]
```

---

### 2.3 Get Single Physical Activity
Retrieves details of a specific physical activity by ID.
* **Method:** `GET`
* **Path:** `/physical_activity/{id}`
* **Auth Required:** No
* **Path Parameters:**
  * `id` (`integer`, required): ID of the physical activity.
* **Response (`200 OK`):** `FullPhysicalActivityResponce`

---

## 3. Product (`/product`)
Endpoints for managing the food product catalog. All endpoints in this router require user authentication (`get_current_user`).

### 3.1 Health Check (Teapot)
* **Method:** `GET`
* **Path:** `/product/teapot`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Response (`200 OK`):**
```json
{
  "messsage": "Product is teapot!"
}
```

---

### 3.2 Get All Products
Retrieves a paginated list of products, optionally filtered by approval/acceptance state.
* **Method:** `GET`
* **Path:** `/product/`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Query Parameters:**
  * `limit` (`integer`, optional, default: `10`): Maximum number of products to return.
  * `offset` (`integer`, optional, default: `0`): Number of products to skip.
  * `is_accept_state` (`boolean | null`, optional, default: `null`): Filter by whether the product is accepted/verified.
* **Response (`200 OK`):** `Array<FullProductResponse>`
```json
[
  {
    "id": 10,
    "name": "Banana",
    "calories": 89.0,
    "proteins": 1.1,
    "carbohydrates": 22.8,
    "fats": 0.3,
    "user_id": 1,
    "photo_path": "https://cdn.example.com/products/banana.jpg",
    "is_accepted": true
  }
]
```

---

### 3.3 Get Single Product
Retrieves a single product by ID.
* **Method:** `GET`
* **Path:** `/product/{id}`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Path Parameters:**
  * `id` (`integer`, required): Product ID.
* **Query Parameters:**
  * `include_embedding` (`boolean`, optional, default: `false`): Whether to include vector embeddings in backend processing.
* **Response (`200 OK`):** `FullProductResponse`

---

### 3.4 Create Product
Creates a new product manually using form data and an uploaded image file. The backend automatically resolves `user_id` from the authenticated user, generates the image embedding vector, uploads the photo to S3, and sets `is_accepted` to `true`.
* **Method:** `POST`
* **Path:** `/product/`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Content-Type:** `multipart/form-data`
* **Form Fields (`ProductCreate` + `file`):**
  * `name` (`string`, required): Product name.
  * `calories` (`float`, required): Calories per 100g.
  * `proteins` (`float`, required): Proteins per 100g.
  * `carbohydrates` (`float`, required): Carbohydrates per 100g.
  * `fats` (`float`, required): Fats per 100g.
  * `file` (`binary` / `UploadFile`, required): Product image file.
* **Response (`200 OK`):** `FullProductResponse`

---

### 3.5 Update Product
Partially updates an existing product using `multipart/form-data` and replaces its image in S3 (generating a new embedding and deleting the previous image file). Automatically sets `is_accepted` to `true` via `ProductUpdateModel`.
* **Method:** `PATCH`
* **Path:** `/product/{id}`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Path Parameters:**
  * `id` (`integer`, required): ID of the product to update.
* **Content-Type:** `multipart/form-data`
* **Form Fields (`ProductUpdate` + `file`):**
  * `name` (`string | null`, optional): Updated product name.
  * `calories` (`float | null`, optional): Updated calories per 100g.
  * `proteins` (`float | null`, optional): Updated proteins per 100g.
  * `carbohydrates` (`float | null`, optional): Updated carbohydrates per 100g.
  * `fats` (`float | null`, optional): Updated fats per 100g.
  * `file` (`binary` / `UploadFile`, required): New product image file.
* **Response (`200 OK`):** `FullProductResponse`

---

### 3.6 Delete Product
Deletes a product by ID and removes its associated photo from S3 storage.
* **Method:** `DELETE`
* **Path:** `/product/{id}`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Path Parameters:**
  * `id` (`integer`, required): ID of the product to delete.
* **Response (`200 OK`):** `StatusResonse`
```json
{
  "id": 10,
  "status": "deleted"
}
```

---

## 4. Scales (`/scales`)
Endpoints for smart-scale workflows: AI product recognition from photos and quick logging to the diary.

### 4.1 Health Check (Teapot)
* **Method:** `GET`
* **Path:** `/scales/teapot`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Response (`200 OK`):**
```json
{
  "messsage": "Scale is teapot!"
}
```

---

### 4.2 Identify Product from Photo
Uploads an image from the scale camera, recognizes the product (or creates a new unaccepted entry in the catalog with `is_accepted=false`), and returns its nutritional profile.
* **Method:** `POST`
* **Path:** `/scales/identify_product`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Content-Type:** `multipart/form-data`
* **Form Fields:**
  * `file` (`binary` / `UploadFile`, required): Image of the food item on the scale.
* **Response (`200 OK`):** `ProductNutritionResponse`
```json
{
  "id": 15,
  "name": "Avocado",
  "calories": 160.0,
  "proteins": 2.0,
  "carbohydrates": 8.5,
  "fats": 14.7
}
```

---

### 4.3 Save Weighed Product to Diary
Saves the recognized and weighed product directly into the authenticated user's diary.
* **Method:** `POST`
* **Path:** `/scales/save_to_diary`
* **Auth Required:** Yes (`CurrentUserId` / `get_current_user`)
* **Request Body (`application/json`):** `SaveToDiaryRequest`
```json
{
  "product_id": 15,
  "product_name": "Avocado",
  "weight": 120.0,
  "calories": 192.0,
  "proteins": 2.4,
  "carbohydrates": 10.2,
  "fats": 17.64,
  "meal_type": "breakfast"
}
```
* **Response (`200 OK`):**
```json
{
  "message": "Запис успішно збережено"
}
```

---

## 5. User Weight Log (`/user_weight_log`)
Endpoints for tracking the user's body weight over time.

### 5.1 Health Check (Teapot)
* **Method:** `GET`
* **Path:** `/user_weight_log/teapot`
* **Auth Required:** No
* **Response (`200 OK`):**
```json
{
  "messsage": "UserWeightLog is teapot!"
}
```

---

### 5.2 Get User Weight Records by Period
Retrieves weight logs for the authenticated user within a specified date range.
* **Method:** `GET`
* **Path:** `/user_weight_log/`
* **Auth Required:** Yes (`CurrentUserId`)
* **Query Parameters:**
  * `start_period` (`string` / `date`, required, format: `YYYY-MM-DD`): Start date of the period.
  * `end_period` (`string` / `date`, required, format: `YYYY-MM-DD`): End date of the period.
* **Response (`200 OK`):** `Array<FullUserWeightResponce>`
```json
[
  {
    "user_id": 5,
    "weight": 74.5,
    "timestamp": "2026-11-20T07:15:00"
  }
]
```

---

### 5.3 Get Single Weight Record
Retrieves a single weight log entry by ID.
* **Method:** `GET`
* **Path:** `/user_weight_log/{id}`
* **Auth Required:** No
* **Path Parameters:**
  * `id` (`integer`, required): ID of the weight log record.
* **Response (`200 OK`):** `FullUserWeightResponce`

---

### 5.4 Create Weight Record
Logs a new body weight measurement.
* **Method:** `POST`
* **Path:** `/user_weight_log/`
* **Auth Required:** No
* **Request Body (`application/json`):** `UserWeightLogModel`
```json
{
  "user_id": 5,
  "weight": 74.2
}
```
* **Response (`200 OK`):** `FullUserWeightResponce`

---

## 6. User & Authentication (`/user`)
Endpoints for user registration, login/logout session management, and administrative user CRUD operations.

### 6.1 Health Check (Teapot)
* **Method:** `GET`
* **Path:** `/user/teapot`
* **Auth Required:** No
* **Response (`200 OK`):**
```json
{
  "messsage": "User is teapot!"
}
```

---

### 6.2 Register User
Registers a new user account in the system.
* **Method:** `POST`
* **Path:** `/user/register`
* **Auth Required:** No
* **Request Body (`application/json`):** `UserCreate`
```json
{
  "login": "john_doe",
  "email": "john.doe@example.com",
  "password": "StrongPassword123!",
  "gender": "male",
  "weight": 75.5,
  "height": 180.0,
  "birth_year": 1995,
  "physical_activity": 2
}
```
* **Response (`200 OK`):** `UserOut`
```json
{
  "id": 1,
  "login": "john_doe",
  "email": "john.doe@example.com",
  "gender": "male",
  "weight": 75.5,
  "height": 180.0,
  "birth_year": 1995,
  "physical_activity": 2,
  "role": "user"
}
```

---

### 6.3 Login User
Authenticates a user with login and password, setting auth credentials/cookies on the response.
* **Method:** `POST`
* **Path:** `/user/login`
* **Auth Required:** No
* **Request Body (`application/json`):** `UserLogin`
```json
{
  "login": "john_doe",
  "password": "StrongPassword123!"
}
```
* **Response (`200 OK`):** Returns auth token / login confirmation payload from `AuthService.login` and sets authentication headers/cookies on the HTTP response.

---

### 6.4 Logout User
Logs out the current user by clearing authentication cookies/session data on the response.
* **Method:** `POST`
* **Path:** `/user/logout`
* **Auth Required:** No
* **Response (`200 OK`):** Returns logout confirmation payload from `AuthService.logout` and removes authentication cookies from the HTTP response.

---

### 6.5 Get All Users
Retrieves a paginated list of all registered users.
* **Method:** `GET`
* **Path:** `/user/`
* **Auth Required:** Yes (`Admin` — `get_admin_user`)
* **Query Parameters:**
  * `limit` (`integer`, optional, default: `10`): Maximum number of users to return.
  * `offset` (`integer`, optional, default: `0`): Number of users to skip.
* **Response (`200 OK`):** `Array<UserOut>`
```json
[
  {
    "id": 1,
    "login": "john_doe",
    "email": "john.doe@example.com",
    "gender": "male",
    "weight": 75.5,
    "height": 180.0,
    "birth_year": 1995,
    "physical_activity": 2,
    "role": "user"
  }
]
```

---

### 6.6 Get Single User
Retrieves details of a specific user by ID.
* **Method:** `GET`
* **Path:** `/user/{id}`
* **Auth Required:** Yes (`Admin` — `get_admin_user`)
* **Path Parameters:**
  * `id` (`integer`, required): ID of the user.
* **Response (`200 OK`):** `UserOut | null`

---

### 6.7 Update User
Partially updates an existing user's profile data.
* **Method:** `PATCH`
* **Path:** `/user/{id}`
* **Auth Required:** Yes (`Admin` — `get_admin_user`)
* **Path Parameters:**
  * `id` (`integer`, required): ID of the user to update.
* **Request Body (`application/json`):** `UserUpdate` (all fields optional)
```json
{
  "weight": 74.0,
  "physical_activity": 3
}
```
* **Response (`200 OK`):** `UserOut`

---

### 6.8 Delete User
Deletes a user account by ID.
* **Method:** `DELETE`
* **Path:** `/user/{id}`
* **Auth Required:** Yes (`Admin` — `get_admin_user`)
* **Path Parameters:**
  * `id` (`integer`, required): ID of the user to delete.
* **Response (`200 OK`):** `StatusResonse`
```json
{
  "id": 1,
  "status": "deleted"
}
```

---

## 7. Data Schemas Reference

### `UserCreate`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `login` | `string` | Yes | Unique username/login |
| `email` | `string` (`EmailStr`) | Yes | Valid user email address |
| `password` | `string` | Yes | Plain-text password (hashed on backend) |
| `gender` | `UserGender` | Yes | User gender enum |
| `weight` | `float` | Yes | User weight in kg |
| `height` | `float` | Yes | User height in cm |
| `birth_year` | `integer` | Yes | User birth year |
| `physical_activity` | `integer` | Yes | Reference ID of `PhysicalActivity` level |

### `UserLogin`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `login` | `string` | Yes | User login |
| `password` | `string` | Yes | User password |

### `UserUpdate`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `login` | `string \| null` | No | Updated login |
| `email` | `string` (`EmailStr`) `\| null` | No | Updated email address |
| `password` | `string \| null` | No | Updated password |
| `gender` | `UserGender \| null` | No | Updated gender enum |
| `weight` | `float \| null` | No | Updated weight in kg |
| `height` | `float \| null` | No | Updated height in cm |
| `physical_activity` | `integer \| null` | No | Updated `PhysicalActivity` ID |

### `UserOut`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `integer` | Yes | Unique user ID |
| `login` | `string` | Yes | User login |
| `email` | `string` (`EmailStr`) | Yes | User email address |
| `gender` | `UserGender` | Yes | User gender enum |
| `weight` | `float` | Yes | User weight in kg |
| `height` | `float` | Yes | User height in cm |
| `birth_year` | `integer` | Yes | User birth year |
| `physical_activity` | `integer` | Yes | Reference ID of `PhysicalActivity` level |
| `role` | `UserRole` | Yes | User access role enum |

### `DiaryModel`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `user_id` | `integer` | Yes | ID of the user |
| `product_name_snapshot` | `string` | Yes | Product name at the time of logging |
| `product_id` | `integer` | Yes | Reference ID of the product |
| `weight` | `float` | Yes | Weight in grams |
| `calories_consumed` | `float` | Yes | Total calories for the logged weight |
| `proteins_consumed` | `float` | Yes | Total proteins in grams |
| `carbohydrates_consumed` | `float` | Yes | Total carbohydrates in grams |
| `fats_consumed` | `float` | Yes | Total fats in grams |
| `meal_type` | `MealType` | Yes | Meal category enum |

### `DiaryUpdate`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `product_id` | `integer \| null` | No | Updated product ID |
| `weight` | `float \| null` | No | Updated weight in grams |
| `meal_type` | `MealType \| null` | No | Updated meal category enum |

### `SaveToDiaryRequest`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `product_id` | `integer` | Yes | ID of the recognized product |
| `product_name` | `string` | Yes | Name of the product |
| `weight` | `float` | Yes | Measured weight in grams |
| `calories` | `float` | Yes | Calculated calories |
| `proteins` | `float` | Yes | Calculated proteins |
| `carbohydrates` | `float` | Yes | Calculated carbohydrates |
| `fats` | `float` | Yes | Calculated fats |
| `meal_type` | `MealType` | Yes | Meal category enum |

### `FullDiaryResponse`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `integer` | Yes | Unique diary record ID |
| `product_name_snapshot` | `string` | Yes | Stored product name |
| `product_id` | `integer \| null` | No | Product ID (nullable if product was deleted) |
| `user_id` | `integer` | Yes | Owner user ID |
| `weight` | `float` | Yes | Weight in grams |
| `calories_consumed` | `float` | Yes | Total calories consumed |
| `proteins_consumed` | `float` | Yes | Total proteins consumed |
| `carbohydrates_consumed` | `float` | Yes | Total carbohydrates consumed |
| `fats_consumed` | `float` | Yes | Total fats consumed |
| `meal_type` | `MealType` | Yes | Meal category enum |
| `timestamp` | `datetime` | Yes | Record creation timestamp |

### `ProductCreate`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | `string` | Yes | Product name |
| `calories` | `float` | Yes | Calories per 100g |
| `proteins` | `float` | Yes | Proteins per 100g |
| `carbohydrates` | `float` | Yes | Carbohydrates per 100g |
| `fats` | `float` | Yes | Fats per 100g |

### `ProductModel` *(Internal Backend Schema)*
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `user_id` | `integer` | Yes | Creator user ID (resolved from auth) |
| `name` | `string` | Yes | Product name |
| `calories` | `float` | Yes | Calories per 100g |
| `proteins` | `float` | Yes | Proteins per 100g |
| `carbohydrates` | `float` | Yes | Carbohydrates per 100g |
| `fats` | `float` | Yes | Fats per 100g |
| `photo_path` | `string \| null` | No (default: `null`) | Public S3 URL to photo |
| `photo_vector` | `Array<float> \| null` | No (default: `null`) | AI visual embedding vector |
| `is_accepted` | `boolean` | No (default: `false`) | Moderation/acceptance flag (`true` on manual create, `false` on AI scale create) |

### `ProductUpdate`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | `string \| null` | No (default: `null`) | Updated product name |
| `calories` | `float \| null` | No (default: `null`) | Updated calories per 100g |
| `proteins` | `float \| null` | No (default: `null`) | Updated proteins per 100g |
| `carbohydrates` | `float \| null` | No (default: `null`) | Updated carbohydrates per 100g |
| `fats` | `float \| null` | No (default: `null`) | Updated fats per 100g |

### `ProductUpdateModel` *(Internal Backend Schema)*
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `name` | `string \| null` | No (default: `null`) | Updated product name |
| `calories` | `float \| null` | No (default: `null`) | Updated calories per 100g |
| `proteins` | `float \| null` | No (default: `null`) | Updated proteins per 100g |
| `carbohydrates` | `float \| null` | No (default: `null`) | Updated carbohydrates per 100g |
| `fats` | `float \| null` | No (default: `null`) | Updated fats per 100g |
| `photo_path` | `string \| null` | No (default: `null`) | Updated S3 photo URL |
| `photo_vector` | `Array<float> \| null` | No (default: `null`) | Updated AI visual embedding vector |
| `is_accepted` | `boolean` | No (default: `true`) | Moderation/acceptance flag (automatically set to `true` on update) |

### `ProductNutritionResponse`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `integer` | Yes | Product ID |
| `name` | `string` | Yes | Product name |
| `calories` | `float` | Yes | Calories per 100g |
| `proteins` | `float` | Yes | Proteins per 100g |
| `carbohydrates` | `float` | Yes | Carbohydrates per 100g |
| `fats` | `float` | Yes | Fats per 100g |

### `FullProductResponse`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `integer` | Yes | Product ID |
| `name` | `string` | Yes | Product name |
| `calories` | `float` | Yes | Calories per 100g |
| `proteins` | `float` | Yes | Proteins per 100g |
| `carbohydrates` | `float` | Yes | Carbohydrates per 100g |
| `fats` | `float` | Yes | Fats per 100g |
| `user_id` | `integer` | Yes | Creator user ID |
| `photo_path` | `string` | Yes | Path/URL to product photo |
| `is_accepted` | `boolean` | Yes | Moderation/acceptance flag |

### `FullPhysicalActivityResponce`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `integer` | Yes | Activity ID |
| `name` | `string` | Yes | Activity level title |
| `description` | `string` | Yes | Detailed description |
| `activity_ratio` | `float` | Yes | Multiplier for daily calorie calculation |

### `UserWeightLogModel`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `user_id` | `integer` | Yes | User ID |
| `weight` | `float` | Yes | User's weight in kg |

### `FullUserWeightResponce`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `user_id` | `integer` | Yes | User ID |
| `weight` | `float` | Yes | User's weight in kg |
| `timestamp` | `datetime` | Yes | Timestamp when weight was recorded |

### `StatusResonse`
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `integer` | Yes | ID of the affected resource |
| `status` | `string` | No (default: `"deleted"`) | Operation status string |