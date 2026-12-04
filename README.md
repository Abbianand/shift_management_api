\# Shift Management API



\## 1. Project Overview



The Shift Management API is a backend application developed using Python and FastAPI.



It manages employee shifts, including starting and ending shifts, viewing shift history, tracking active shifts, and calculating working-hour summaries.



The application uses PostgreSQL as its database and SQLAlchemy as its ORM.



\## 2. Technologies Used



\- \*\*Python\*\* – Backend programming language.

\- \*\*FastAPI\*\* – REST API development framework.

\- \*\*PostgreSQL\*\* – Relational database.

\- \*\*SQLAlchemy\*\* – Database ORM.

\- \*\*Pydantic\*\* – Request and response validation.

\- \*\*Alembic\*\* – Database migrations.

\- \*\*Pytest\*\* – Automated testing.

\- \*\*TestClient\*\* – Testing FastAPI endpoints.

\- \*\*python-dotenv\*\* – Environment variable management.



\## 3. Project Features



\### User Management

\- Create users with name, email, and role.

\- List all users.

\- Validate email addresses.

\- Prevent duplicate email registration.



\### Shift Management

\- Start a shift for a user.

\- End an active shift.

\- Prevent users from starting multiple active shifts.

\- Display currently active shifts.

\- Maintain shift history.



\### Shift History

\- Retrieve shift history for a particular user.

\- Filter shifts by date.

\- Support pagination.



\### Shift Summary

\- Calculate total completed working hours.

\- Calculate the number of completed shifts.

\- Calculate average shift duration.

\- Exclude active shifts from completed-shift calculations.



\## 4. Business Rules



1\. A user cannot have more than one active shift.

2\. A user cannot end a shift if no active shift exists.

3\. Shifts can cross midnight.

4\. All timestamps are handled and stored in UTC.

5\. Shifts longer than 16 hours are flagged.

6\. A shift of exactly 16 hours is not flagged.



\## 5. Project Structure



```text

shift\_management/

│

├── app/

│   ├── main.py

│   ├── database.py

│   │

│   ├── models/

│   │   ├── user.py

│   │   └── shift.py

│   │

│   ├── schemas/

│   │   ├── user.py

│   │   └── shift.py

│   │

│   ├── routers/

│   │   ├── user.py

│   │   └── shifts.py

│   │

│   ├── services/

│   │   ├── user\_service.py

│   │   └── shift\_service.py

│   │

│   └── utils/

│       └── datetime\_utils.py

│

├── test/

│   ├── conftest.py

│   ├── test\_shift\_rules.py

│   ├── test\_history\_summary.py

│   └── test\_validation.py

│

├── alembic/

├── alembic.ini

├── .env

├── requirements.txt

└── README.md

```



\## 6. Installation and Setup



\### Step 1: Clone the project



```bash

git clone https://github.com/Abbianand/shift\_management\_api.git

cd shift\_management

```



\### Step 2: Create a virtual environment



```bash

python -m venv venv

```



\### Step 3: Activate the virtual environment



Windows:



```bash

venv\\Scripts\\activate

```



\### Step 4: Install dependencies



```bash

pip install -r requirements.txt

```



\### Step 5: Configure environment variables



Create a `.env` file in the project root.



Example:



```env

DATABASE\_URL=postgresql+psycopg2://postgres:YOUR\_PASSWORD@localhost:5432/shift\_management



TEST\_DATABASE\_URL=postgresql+psycopg2://postgres:YOUR\_PASSWORD@localhost:5432/shift\_management\_test

```



Replace `YOUR\_PASSWORD` with your local PostgreSQL password.



Do not commit your actual `.env` file or database credentials to Git.



\### Step 6: Run database migrations



```bash

alembic upgrade head

```



\## 7. Run the Application



Start the FastAPI development server:



```bash

uvicorn app.main:app --reload

```



The application will normally run at:



```text

http://127.0.0.1:8000

```



\### Swagger API Documentation



Open the following URL in your browser:



```text

http://127.0.0.1:8000/docs

```



\## 8. API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| POST | `/users/` | Create a user |

| GET | `/users/` | List users |

| POST | `/shifts/start` | Start a shift |

| POST | `/shifts/end` | End an active shift |

| GET | `/shifts/active` | Get active shifts |

| GET | `/users/{id}/shifts` | Get user shift history |

| GET | `/users/{id}/summary` | Get user shift summary |



\### Example: Create User



\*\*POST\*\* `/users/`



Request:



```json

{

&#x20; "name": "Ravi",

&#x20; "email": "ravi@gmail.com",

&#x20; "role": "employee"

}

```



\### Example: Start Shift



\*\*POST\*\* `/shifts/start`



Request:



```json

{

&#x20; "user\_id": 1

}

```



\### Example: End Shift



\*\*POST\*\* `/shifts/end`



Request:



```json

{

&#x20; "user\_id": 1

}

```



\### Example: Get Shift Summary



\*\*GET\*\* `/users/1/summary?from=2026-12-01\&to=2026-12-31`



The response provides the user's working-hour summary for the selected date range.



\## 9. Testing



This project uses Pytest and FastAPI TestClient for automated testing.



A separate PostgreSQL test database is configured to prevent tests from affecting development data.



\### Run all tests



```bash

pytest test/ -v

```



\### Run a particular test file



```bash

pytest test/test\_shift\_rules.py -v

```



\### Run one test function



```bash

pytest test/test\_shift\_rules.py::test\_end\_shift\_successfully -v

```



\### Test scenarios



\- Successful shift ending.

\- Exactly 16 hours is not flagged.

\- More than 16 hours is flagged.

\- Cross-midnight shift handling.

\- Shift history and date filtering.

\- Pagination.

\- Summary calculations.

\- Invalid email validation.

\- User not found.

\- Invalid date range.



\## 10. Test Results



The test suite was executed successfully during development.



\*\*Latest reported result:\*\*



```text

10 passed, 1 warning

```



The warning relates to the Starlette TestClient/httpx deprecation notice and is not a failed test.



\## 11. Future Improvements



\- Add authentication and authorization.

\- Add role-based access control.

\- Improve logging and monitoring.

\- Add more edge-case and concurrent-request tests.

\- Add API deployment configuration.



\## 12. Author



Developed as a FastAPI Shift Management backend project.

